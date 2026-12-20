# Real Mario (Rev — 456 pts)

## Overview

`Real Mario` ships as a multi-architecture polyglot reverse-engineering challenge combining:

1. A native x86/x64 wrapper binary (`challenge.exe`) containing a custom matrix/VM input verifier that unpacks a second executable (`Mario.exe`, 51,712 bytes).
2. A polyglot `Mario.exe` embedding **both** a runnable 16-bit DOS MZ program (loaded from file offset `0x40`, length `6,400` bytes, `e_lfanew = 0x1940`) and a .NET WinForms PE assembly.
3. Bidirectional cryptographic handshakes (`WARP` / `CLR1` HMAC envelopes) passing tokens back and forth between the 16-bit DOS stage and the .NET stages before decrypting the final 65-byte payload.

All dynamic inspection and binary unpacking were conducted strictly inside an isolated Linux/Kali Docker container.

## Stage-by-Stage Architecture

1. **Stage 0 — Native VM Unpacker (`challenge.exe`)**
   - Converts the input string into a 64-byte feature vector checked through linear matrix transforms and 16 VM blocks.
   - Inverting the target feature constraints recovers the exact 32-hex input `a9f597a8c6860148b74406034b152096`.
   - Feeding this input to the unmodified binary passes the gate, mask, and CRC checks and emits the genuine `Mario.exe` (ignoring decoy `flag0` outputs).
2. **Stage 1 — 16-bit DOS Execution (`Mario.exe` offset `0x40..0x1940`)**
   - Emulating the DOS program's state mixer to its authentic victory condition produces the 64-bit token `WIN:a9fd0a7f8b5304fc`.
3. **Stage 2 — .NET WinForms Level 37 (`WARP0` -> `CLR1`)**
   - Derives the `WARP0` envelope key from the native password and DOS `WIN` token.
   - In level 37, satisfying the gameplay constraints (collecting the mushroom, defeating 8 enemies, and picking up the 9 valid-region coins in order) passes the `CLR1` HMAC check and unlocks stage-two configuration.
4. **Stage 3 — .NET WinForms Level 11 -> Return Token**
   - In level 11, defeating 8 enemies and collecting the 11 target coins (`x=92..98, y=6` and `x=111..114, y=7`, skipping earlier decoy coins) hashes the event ledger together with the reflected assembly IL hash to produce the 32-hex return token `c0a61437ecfb8eb48f3de667b87f7fc3`.
5. **Stage 4 — DOS Final Decryption**
   - Passing the return token back into the DOS final routine decrypts the 65-byte ciphertext and verifies integrity to output the flag (`flag{p1ng_p0ng_d0s_w4rp_p1p3}`).

## Verification Scripts

Clean offline Python verification scripts (requiring `dnfile`, `dncil`, and `unicorn`, plus the challenge binary extracted inside an isolated container) are archived under [`scripts/real-mario/`](../scripts/real-mario/):

- `derive_dos_token.py` — derives the DOS Stage 1 win token from the 16-bit code slice
- `verify_mario_warp.py` — verifies the `WARP0` envelope HMAC
- `real_mario_dotnet_stage1.py` / `real_mario_dotnet_stage2.py` — verifies Level 37 and Level 11 state ledgers and derives the return token
- `real_mario_dos_final.py` — decrypts and verifies the final DOS payload
- `render_mario_levels.py` — renders level maps offline for route verification
