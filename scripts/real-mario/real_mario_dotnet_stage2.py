"""Derive the final Windows-to-DOS token after authentic stage-one events.

Run inside the isolated Kali container after extracting Mario.exe there.
"""

import hashlib
import hmac
import struct

from real_mario_dotnet_stage1 import DOS_WIN, PASSWORD, PE, W_PLAIN, aes_ctr, reflected_il_hash
from render_mario_levels import map_data


def ledger(coins, level):
    state = bytes(32)
    for x, y in coins:
        state = hashlib.sha256(state + b"C" + struct.pack("<iii", x, y, level)).digest()
    return state


def main():
    auth = hashlib.sha256(f"{PASSWORD}:{DOS_WIN}".encode()).digest()
    seed = hashlib.sha256(W_PLAIN[8:24] + auth).digest()
    il_hash = reflected_il_hash()
    warp = hashlib.sha256(seed + b"WARP0" + struct.pack("<IIIII", 24, 22, 10, 0, 1) + bytes(32) + il_hash + struct.pack("<I", 0) + map_data(23)).digest()
    first_coins = [(x, y) for xs, y in [((21, 22, 23), 8), ((38, 39, 40), 7), ((54, 55, 56), 7)] for x in xs]
    digest1 = hashlib.sha256(warp + b"CLR1" + struct.pack("<IIIII", 1, 37, 255, 9, 56) + ledger(first_coins, 37) + il_hash + struct.pack("<I", 0) + map_data(36)).digest()
    envelope = PE.get_data(0xC040, 64)
    mac_key = hashlib.sha256(b"STG2_MAC:" + digest1).digest()
    assert hmac.compare_digest(hmac.new(mac_key, envelope[:48], hashlib.sha256).digest()[:16], envelope[48:])
    enc_key = hashlib.sha256(b"STG2_ENC:" + digest1).digest()
    clear = aes_ctr(enc_key, envelope[:16], envelope[16:48])
    assert clear[0] == 0x58
    seed2 = hashlib.sha256(digest1 + clear[4:20]).digest()
    second_coins = [(x, 6) for x in range(92, 99)] + [(x, 7) for x in range(111, 115)]
    split = clear[21] ^ (clear[22] << 8)
    digest2 = hashlib.sha256(seed2 + b"CLR2" + struct.pack("<IIIII", 2, clear[1], clear[2], clear[20], split) + ledger(second_coins, clear[1]) + il_hash + struct.pack("<I", 0) + map_data(clear[1] - 1)).digest()
    print("CLR1", clear.hex())
    print("stage2_ledger", ledger(second_coins, clear[1]).hex())
    print("stage2_digest", digest2.hex())
    print("DOS_TOKEN", hashlib.sha256(auth + digest2).digest()[:16].hex())


if __name__ == "__main__":
    main()
