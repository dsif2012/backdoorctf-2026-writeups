"""Run the decrypted DOS stage with an authentic game state and a Win token.

Run only inside the isolated real-mario-ctf Docker container.
"""

from __future__ import annotations

import struct
import sys
from pathlib import Path

from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE
from unicorn.x86_const import (
    UC_X86_REG_CS,
    UC_X86_REG_DS,
    UC_X86_REG_ES,
    UC_X86_REG_SS,
    UC_X86_REG_IP,
    UC_X86_REG_SP,
)


def main(token: str) -> None:
    token_bytes = bytes.fromhex(token)
    if len(token_bytes) != 16:
        raise ValueError("Expected 32 hex characters")

    root = Path("/tmp/solved-check")
    image = (root / "Mario.dos.dec.bin").read_bytes()
    state = (root / "Mario.dos.state.bin").read_bytes()
    assert len(state) == 16

    base = 0x10000
    uc = Uc(UC_ARCH_X86, UC_MODE_16)
    uc.mem_map(0, 0x200000)
    uc.mem_write(base, image)
    for reg in (UC_X86_REG_CS, UC_X86_REG_DS, UC_X86_REG_ES, UC_X86_REG_SS):
        uc.reg_write(reg, base >> 4)

    def read(offset: int, size: int) -> bytes:
        return bytes(uc.mem_read(base + offset, size))

    def write(offset: int, data: bytes) -> None:
        uc.mem_write(base + offset, data)

    # In an unmodified run, the code uses INT 1 and INT 3 callbacks to set this.
    write(0x301, bytes.fromhex("c7067e26ff9dc3"))
    write(0x266e, state)
    write(0x265e, token_bytes)
    write(0x2701, b"\x03")
    write(0x18ea, b"\x01")
    write(0x18da, b"\x01")
    write(0x2709, b"\x00\x00")
    write(0x18db, b"\x07")
    write(0x2707, b"\x00")

    seen = set()

    def hook(emu: Uc, address: int, size: int, _user_data: object) -> None:
        off = address - base
        if off == 0x773 and off not in seen:
            seen.add(off)
            print("decrypted_65", read(0x26b8, 65).hex(), flush=True)
        elif off == 0x16a8:
            seen.add(off)
            print("verified", read(0x2957, 48).split(b"\0", 1)[0], flush=True)
        elif off == 0x16aa:
            seen.add(off)
            print("integrity_check_failed", flush=True)
        elif off == 0x77b:
            seen.add(off)
            print("precondition_failed", flush=True)

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.reg_write(UC_X86_REG_IP, 0x683)
    uc.reg_write(UC_X86_REG_SP, 0xFFFC)
    write(0xFFFC, struct.pack("<H", 0x7F00))
    uc.emu_start(base + 0x683, base + 0x7F00, count=50000000)
    print("return", hex(uc.reg_read(UC_X86_REG_IP)), flush=True)
    print("output", read(0x2957, 48).split(b"\0", 1)[0], flush=True)
    print("seen", sorted(seen), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
