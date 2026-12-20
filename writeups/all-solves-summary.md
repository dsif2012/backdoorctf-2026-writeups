# All 25 Solved Challenges — Technical Summary

Official final scores captured from the BackdoorCTF 2026 CTFd scoreboard at competition close (`2026-12-20 12:00 UTC`). Total: **25 / 30 challenges, 9,343 points** (#56 / 1,366 registered teams, #56 / 975 scored teams).

## Pwn (4 / 4 — Full Clear, 1,284 pts)

| Challenge | Points | Global Solves | Core Mechanism / Technique |
|---|---:|---:|---|
| **sstvDecoder** | 468 | 129 | Unbounded input into fixed-size heap allocation (`0x48`), metadata corruption, allocator state manipulation (`tcache` / smallbin stashing), and stream-object control on exit. |
| **waypoint** | 445 | 169 | Negative-offset bounds bug leaking PIE, libc, and heap bases; lifecycle state corruption across reserve/calibrate/release paths. |
| **Chronicle** | 271 | 342 | Use-after-free on closed draft pointers overlapping reallocated display/log objects for PIE leak and control-flow recovery. |
| **Muscleman** | 100 | 475 | Address disclosure against musl libc followed by stream vtable redirection on `stderr` teardown. |

## Reverse Engineering (4 / 4 — Full Clear, 1,457 pts)

| Challenge | Points | Global Solves | Core Mechanism / Technique |
|---|---:|---:|---|
| **Real Mario** | 456 | 151 | Multi-stage Native VM unpacker + 16-bit DOS / .NET WinForms polyglot with bidirectional HMAC envelopes. See [detailed writeup](rev-real-mario.md). |
| **Understand The Flow** | 413 | 211 | 1,456-byte binary canvas rotation (`16x91` -> `91x16`) and density-based band segmentation. See [offline analysis](offline-analysis.md). |
| **fun-n-games** | 338 | 288 | Constraint solver over `7^4` multiset Mastermind clues and `30 x 40 x 70` three-hand domino scoring paths. See [offline analysis](offline-analysis.md). |
| **tetris** | 250 | 357 | Deterministic 10x20 heuristic evaluator (`L`, `H`, `G`, `R`) verified at 10-, 20-, and 30-piece milestones. See [offline analysis](offline-analysis.md). |

## Web (5 / 6 — 2,376 pts)

| Challenge | Points | Global Solves | Core Mechanism / Technique |
|---|---:|---:|---|
| **Cache Out!** | 493 | **63** | Varnish 7.6 ESI cacheability interaction + HTTP `Date` header cache-state side channel with positive-control batching. See [detailed writeup](web-cache-out.md). |
| **Gift Wrapper** | 484 | **91** | Reverse-proxy cache-key query mismatch + HTML attribute escaping gap + cross-origin ETag size boundary / header-limit oracle. |
| **WrapVault** | 474 | 116 | Session transition enabling hidden server-side PDF export endpoint; internal loopback resource rendering during export. |
| **SnipStash** | 473 | 119 | Prototype pollution on nested form field parsing combined with DOM clobbering of Webpack `document.currentScript` chunk loading. See [detailed writeup](web-snipstash.md). |
| **Clearloom** | 452 | 157 | URL parser discrepancy between allowlist validator and HTTP client to reach local attestation bundle, followed by FLINT LLL lattice reduction on ternary LWE (`|e| <= 16`). |

## Crypto (5 / 6 — 2,057 pts)

| Challenge | Points | Global Solves | Core Mechanism / Technique |
|---|---:|---:|---|
| **matcha, mistki & marx** | 489 | **76** | 10-round, 1,465-instance modular rational / interval lattice recovery (CPU lattice preprocessing + GPU Babai/search with exact integer checks) advancing HKDF keys for ChaCha20-Poly1305 vault decryption. |
| **Your Year in Fraud** | 467 | 132 | Missing range-check constraint in an `ezkl` zkML ReLU circuit permitting sign-bit manipulation while preserving public inputs and valid proof verification (score `21.362915 > 21.3`). |
| **Silicon Wrapped** | 452 | 157 | Statistical Ineffective Fault Analysis (SIFA) on Ascon to recover the session secret from fault-selection bias after aligning 64-bit word endianness with the remote verifier. |
| **Non-Aligned Resonance** | 410 | 215 | Multi-stage pipeline (DNA decoding, LWE, RSA/ACD, ECDSA) leading to 4-round integral cryptanalysis (37 balanced bits across 256-entry structured pairs) to recover the 128-bit master key for a 12-round uKNIT KDF. |
| **Chainvote** | 239 | 365 | Restricted RSA key-space enumeration for voter signatures combined with lattice Hidden Number Problem (6-bit nonce bias) to recover the Guardian checkpoint key. |

## Misc (6 / 7 — 1,734 pts)

| Challenge | Points | Global Solves | Core Mechanism / Technique |
|---|---:|---:|---|
| **Nameplate** | 480 | **104** | 48 kHz dual-channel stepper-motor audio correlation calibrated against 100 Hz bus position logs and cam kinematics. See [offline analysis](offline-analysis.md). |
| **NO HO HO** | 439 | 178 | RF signal demodulation of simulated keypad presses within a live session to recover the rotating 6-digit unlock PIN. |
| **Out of Scope** | 391 | 236 | JPEG APP12 `BLND` segment parsing and 1-bit monochrome bitmap dimension cross-verification (`160x340`). See [offline analysis](offline-analysis.md). |
| **Dependency Hell** | 224 | 375 | Parsing 22,691 wheel `METADATA` files under CPython 3.9.18 / Linux `x86_64` markers, identifying a mod-7 linear system (251 equations, 4 free variables) to decode 288 bits. |
| **couch potato** | 100 | 520 | RC-5 IR signal decoding + HDMI CEC timing/CRC-8 analysis + Teletext `.t42` Hamming 8/4 and Fastext page/subpage reconstruction. |
| **Welcome** | 100 | 969 | Event onboarding challenge. |

## Forensics (1 / 3 — 435 pts)

| Challenge | Points | Global Solves | Core Mechanism / Technique |
|---|---:|---:|---|
| **Up to Date** | 435 | 183 | Multi-source UTC timeline reconstruction across Edge History, NTFS MFT/USN Journal, Prefetch, and HTTP proxy logs. See [offline analysis](offline-analysis.md). |
