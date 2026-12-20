"""Verify the recovered CLR1 event path inside the isolated Docker container."""

import hashlib
import hmac
import struct
import subprocess

import dnfile
from dncil.cil.body import CilMethodBody
from dncil.cil.body.reader import CilMethodBodyReaderBytes

from render_mario_levels import LENGTHS, map_data


PE = dnfile.dnPE("/tmp/solved-check/Mario.exe")
PASSWORD = "a9f597a8c6860148b74406034b152096"
DOS_WIN = "a9fd0a7f8b5304fc"
W_PLAIN = bytes.fromhex("57160a002501ff09e49d0eff219aea8f2c72090a27a20fb038000d0900000000")


def dec_salt(data):
    return bytes(b ^ 0x18 ^ ((i * 29) & 255) for i, b in enumerate(data))


def aes_ctr(key, iv, ciphertext):
    blocks = b"".join(((int.from_bytes(iv, "big") + i) & ((1 << 128) - 1)).to_bytes(16, "big") for i in range((len(ciphertext) + 15) // 16))
    out = subprocess.run(["openssl", "enc", "-aes-256-ecb", "-nopad", "-nosalt", "-K", key.hex()], input=blocks, capture_output=True, check=True).stdout
    return bytes(a ^ b for a, b in zip(ciphertext, out))


def reflected_il_hash():
    digest = hashlib.sha256()
    for number in range(6, 49):
        method = PE.net.mdtables.MethodDef.rows[number - 1]
        body = CilMethodBody(CilMethodBodyReaderBytes(PE.get_data(method.Rva, 20000)))
        code = body.raw_bytes[body.header_size : body.header_size + body.code_size]
        digest.update(struct.pack("<I", len(code)) + code)
    return digest.digest()


def main():
    auth = hashlib.sha256(f"{PASSWORD}:{DOS_WIN}".encode()).digest()
    seed = hashlib.sha256(W_PLAIN[8:24] + auth).digest()
    ledger = bytes(32)
    coins = [(x, y) for group, y in [((21, 22, 23), 8), ((38, 39, 40), 7), ((54, 55, 56), 7)] for x in group]
    for x, y in coins:
        ledger = hashlib.sha256(ledger + b"C" + struct.pack("<iii", x, y, 37)).digest()
    il_hash = reflected_il_hash()
    warp_input = seed + b"WARP0" + struct.pack("<IIIII", 24, 22, 10, 0, 1) + bytes(32) + il_hash + struct.pack("<I", 0) + map_data(23)
    warp_digest = hashlib.sha256(warp_input).digest()
    stage_input = warp_digest + b"CLR1" + struct.pack("<IIIII", 1, 37, 255, 9, 56) + ledger + il_hash + struct.pack("<I", 0) + map_data(36)
    digest = hashlib.sha256(stage_input).digest()
    blob = PE.get_data(0xC040, 64)
    enc_salt = dec_salt(PE.get_data(0xC090, 9))
    mac_salt = dec_salt(PE.get_data(0xC0A0, 9))
    enc_key = hashlib.sha256(enc_salt + digest).digest()
    mac_key = hashlib.sha256(mac_salt + digest).digest()
    valid = hmac.compare_digest(hmac.new(mac_key, blob[:48], hashlib.sha256).digest()[:16], blob[48:])
    print("il_hash", il_hash.hex())
    print("seed", seed.hex())
    print("warp_digest", warp_digest.hex())
    print("ledger", ledger.hex())
    print("map_length", len(map_data(36)))
    print("enc_salt", enc_salt, "mac_salt", mac_salt)
    print("stage_digest", digest.hex())
    print("CLR1_HMAC", valid)
    if valid:
        print("CLR1_plain", aes_ctr(enc_key, blob[:16], blob[16:48]).hex())


if __name__ == "__main__":
    main()
