"""Verify and decrypt the Mario.exe warp payload for a stage key and DOS token.

Runs inside the isolated Kali container. The Mario.exe itself is read locally and
never copied to the host. Requires OpenSSL only for two AES-ECB counter blocks.
"""

import hashlib
import hmac
import subprocess
import sys

import dnfile


def decode_salt(encoded):
    return bytes(value ^ 0x18 ^ ((i * 29) & 0xFF) for i, value in enumerate(encoded))


def aes_ctr(key, iv, ciphertext):
    blocks = b"".join(((int.from_bytes(iv, "big") + i) & ((1 << 128) - 1)).to_bytes(16, "big")
                      for i in range((len(ciphertext) + 15) // 16))
    run = subprocess.run(
        ["openssl", "enc", "-aes-256-ecb", "-nopad", "-nosalt", "-K", key.hex()],
        input=blocks, capture_output=True, check=True,
    )
    return bytes(a ^ b for a, b in zip(ciphertext, run.stdout))


def main():
    if len(sys.argv) not in (3, 4):
        raise SystemExit("usage: verify_mario_warp.py <stage_key> <dos_win_token> [Mario.exe]")
    stage_key, token = sys.argv[1:3]
    path = sys.argv[3] if len(sys.argv) == 4 else "/tmp/solved-check/Mario.exe"
    pe = dnfile.dnPE(path)
    blob = pe.get_data(0xC000, 64)
    salt_enc = decode_salt(pe.get_data(0xC080, 8))
    salt_mac = decode_salt(pe.get_data(0xC088, 8))
    digest = hashlib.sha256((stage_key.strip() + ":" + token.strip().lower()).encode("utf-8")).digest()
    enc_key = hashlib.sha256(salt_enc + digest).digest()
    mac_key = hashlib.sha256(salt_mac + digest).digest()
    iv, ciphertext, expected = blob[:16], blob[16:48], blob[48:64]
    actual = hmac.new(mac_key, iv + ciphertext, hashlib.sha256).digest()[:16]
    valid = hmac.compare_digest(actual, expected)
    print("stage_key", stage_key)
    print("dos_win_token", token)
    print("sha_input", repr(stage_key.strip() + ":" + token.strip().lower()))
    print("hmac_valid", valid)
    if valid:
        plaintext = aes_ctr(enc_key, iv, ciphertext)
        print("plaintext_hex", plaintext.hex())
        print("plaintext_magic", plaintext[:1])
        print("warp_unlocked", plaintext[0] == 0x57)


if __name__ == "__main__":
    main()
