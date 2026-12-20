"""Emulate the 16-bit Mario DOS stub's win-token mixer and ordinary left-to-right run.

Run inside the Kali container where Mario.dos.bin and Mario.exe stay isolated.
"""

from __future__ import annotations

import hashlib
import hmac
from pathlib import Path


P = Path("/tmp/solved-check/Mario.dos.bin")
PE = Path("/tmp/solved-check/Mario.exe")
MASK = 0xFFFF


def rol(x: int, n: int) -> int:
    return ((x << n) | (x >> (16 - n))) & MASK


def word(buf: bytearray, i: int) -> int:
    return buf[i] | (buf[i + 1] << 8)


def putword(buf: bytearray, i: int, x: int) -> None:
    buf[i : i + 2] = (x & MASK).to_bytes(2, "little")


def mix(state: bytearray, ax: int, dx: int) -> None:
    putword(state, 0, word(state, 0) ^ ax)
    putword(state, 2, word(state, 2) + dx)
    for _ in range(2):
        for i in range(8):
            pos = i * 2
            acc = (word(state, pos) + word(state, (pos + 2) & 0xE)) & MASK
            acc = rol(acc, 5)
            acc ^= (word(state, (pos + 6) & 0xE) + 0x9E37) & MASK
            putword(state, pos, acc)


def stream_xor(code: bytearray, start: int, end: int, state: bytearray, ax: int, dx: int) -> None:
    scratch = bytearray(state)
    mix(scratch, ax, dx)
    for i in range(start, end):
        mix(scratch, 0x1357, 0x9E37)
        code[i] ^= scratch[0] ^ scratch[9]


def crc32(buf: bytes) -> int:
    x = 0xFFFFFFFF
    for b in buf:
        x ^= b
        for _ in range(8):
            x = (x >> 1) ^ (0xEDB88320 if x & 1 else 0)
    return x ^ 0xFFFFFFFF


def coin_trace() -> tuple[int, int]:
    left = right = 0
    for row, col in [(11, x) for x in range(40, 47)] + [(8, x) for x in range(76, 83)]:
        a = (col * 0x9E37 + row * 0x45D9 + 0x1357) & MASK
        b = ((col * 0x517C) ^ (row * 0x2B99)) ^ 0xA55A
        b &= MASK
        c = rol(a + b & MASK, 5) ^ 0xA55A
        d = (rol(b ^ c, 3) + 0x45D9) & MASK
        left ^= c
        right = (right + d) & MASK
        left = rol(left ^ right, 5)
        right = (rol(right, 3) + left + 0x45D9) & MASK
    return left, right


def enemy_trace(code: bytearray) -> tuple[int, int]:
    a = b = 0
    for i, x in enumerate(code[0x18BB : 0x18C3]):
        a ^= ((x * 0x45D9 + i * 0x9E37 + 0x2468) & MASK) ^ 0xA55A
        b = (b + (((x * 0x517C + i * 0x2B99 + 0x1357) & MASK) ^ 0x3C6E)) & MASK
    return a, b


def derive() -> str:
    code = bytearray(P.read_bytes())
    state = bytearray(code[0x175F : 0x176F])
    print("initial", state.hex(), "enemies", list(code[0x18BB : 0x18C3]))

    # Power-up block is map tile (row=16, col=14), checked at DOS 0x472.
    row, col = 16, 14
    ax = (col << 8) | row
    mix(state, ax, ax ^ 0xA55A)
    print("phase0", state.hex())
    stream_xor(code, 0x12C6, 0x1367, state, ax, ((row << 8) | col) ^ 0x3C6E)

    # All 14 mapped coins have been collected by x82.
    c = crc32(code[0x12C6 : 0x1367])
    mix(state, c & MASK, c >> 16)
    print("phase1", state.hex(), "crc", f"{c:08x}")
    stream_xor(code, 0x1367, 0x1483, state, c & MASK, c >> 16)

    # All eight mapped enemies have been defeated by x105.
    c = crc32(code[0x1367 : 0x1483])
    mix(state, c & MASK, c >> 16)
    enemy_a, enemy_b = enemy_trace(code)
    ax = 0x19FF ^ enemy_a  # seed byte 0x1756 and full 8-bit enemy mask
    dx = enemy_b ^ 0x71D3
    mix(state, ax, dx)
    print("phase2", state.hex(), "crc", f"{c:08x}", "enemy", f"{enemy_a:04x}:{enemy_b:04x}")
    stream_xor(code, 0x1483, 0x16B5, state, ax, dx)
    Path("/tmp/solved-check/Mario.dos.dec.bin").write_bytes(code)

    coin_a, coin_b = coin_trace()
    mix(state, coin_a, coin_b)
    print("coins", f"{coin_a:04x}:{coin_b:04x}")
    mix(state, 0x9DFF, 0x9DFF ^ 0xD051)  # INT 1 + INT 3 callbacks
    Path("/tmp/solved-check/Mario.dos.state.bin").write_bytes(state)
    token_state = bytearray(state)
    mix(token_state, 0x5749, 0x4E54)  # DOS 0x31f; ASCII "WINT"
    token = token_state[:8].hex()
    print("state", state.hex(), "WIN", token)
    return token


if __name__ == "__main__":
    import dnfile

    token = derive()
    pe = dnfile.dnPE(str(PE))
    blob = pe.get_data(0xC000, 64)
    digest = hashlib.sha256(("a9f597a8c6860148b74406034b152096:" + token).encode()).digest()
    mac_key = hashlib.sha256(b"WIN_MAC:" + digest).digest()
    valid = hmac.compare_digest(hmac.new(mac_key, blob[:48], hashlib.sha256).digest()[:16], blob[48:64])
    print("NET HMAC valid", valid)
