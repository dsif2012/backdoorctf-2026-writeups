# BackdoorCTF 2026 — Writeups & Solve Summary (`dsif2012`)

Technical notes and post-competition writeups for **[BackdoorCTF 2026](https://ctftime.org/event/3472/)** (organized by InfoSecIITR, December 19–20, 2026).

> Published after the official competition close (`2026-12-20 12:00 UTC`) in full compliance with the [BackdoorCTF 2026 Rules](https://backdoor.infoseciitr.in/rules). All challenges were solved in the official **Open (LLM-Assisted)** division.

## Final Standing

| Metric | Result |
|---|---|
| **Team / Handle** | `dsif2012` (Solo, AI-Assisted) |
| **Overall Rank (CTFtime All Scoreboard)** | **#56 / 1,366 registered teams** (**#56 / 975 scored teams**, top ~4.1% registered / ~5.7% scored) |
| **Division** | **Open (LLM-Assisted)** — **#56 / 816 scored teams** |
| **Challenges Solved** | **25 / 30** (**9,343 pts**) |
| **CTFtime Weight** | **77.38** ([Event #3472](https://ctftime.org/event/3472/)) |

### Breakdown by Category

| Category | Solved | Points | Highlights (with Global Solves / 1,366 teams) |
|---|---:|---:|---|
| **Pwn** | **4 / 4 (100%)** | 1,284 | Full clear: `sstvDecoder` (129 solves), `waypoint` (169), `Chronicle` (342), `Muscleman` (475) |
| **Rev** | **4 / 4 (100%)** | 1,457 | Full clear: `Real Mario` (151 solves), `Understand The Flow` (211), `fun-n-games` (288), `tetris` (357) |
| **Web** | **5 / 6** | 2,376 | `Cache Out!` (**63 solves**), `Gift Wrapper` (**91**), `WrapVault` (116), `SnipStash` (119), `Clearloom` (157) |
| **Crypto** | **5 / 6** | 2,057 | `matcha, mistki & marx` (**76 solves**), `Your Year in Fraud` (132), `Silicon Wrapped` (157), `Non-Aligned Resonance` (215), `Chainvote` (365) |
| **Misc** | **6 / 7** | 1,734 | `Nameplate` (**104 solves**), `NO HO HO` (178), `Out of Scope` (236), `Dependency Hell` (375), `couch potato` (520), `Welcome` (969) |
| **Forensics** | **1 / 3** | 435 | `Up to Date` (183 solves) |
| **Total** | **25 / 30** | **9,343** | Unsolved at close: `Drinks` (111), `unWrapped` (59), `Formforge` (227), `Dead Ringer 1` (68), `Dead Ringer 2` (31) |

## Detailed Writeups

- **Web**
  - [Cache Out! (493 pts)](writeups/web-cache-out.md) — Varnish ESI cache-state timing/header oracle and positive-control verification
  - [SnipStash (473 pts)](writeups/web-snipstash.md) — Prototype pollution + DOM clobbering on Webpack dynamic chunk path resolution
- **Reverse Engineering**
  - [Real Mario (456 pts)](writeups/rev-real-mario.md) — Multi-stage Native VM, 16-bit DOS, and .NET WinForms hybrid binary analysis (includes offline verification scripts)
- **Offline Signal, Binary & Forensics Analysis**
  - [Nameplate, Understand The Flow, Out of Scope, tetris, fun-n-games, Up to Date](writeups/offline-analysis.md) — Stepper-motor audio reconstruction, binary canvas transposition, JPEG APP12 bitmap verification, deterministic game-state search, and NTFS/USN/Edge timeline correlation
- **Full 25-Challenge Technical Index**
  - [All 25 Solved Challenges — Mechanisms & Key Ideas](writeups/all-solves-summary.md)

## Workflow Notes (Open / LLM-Assisted Division)

The Open division explicitly permits LLMs, AI assistants, and autonomous agents. Key engineering practices that worked well over the 24-hour window:

1. **Isolated execution sandbox**: All untrusted binaries and reverse-engineering handouts were analyzed strictly inside a containerized Linux/Kali environment.
2. **Independent verification before submission**: Offline solvers (lattice reductions, integral cryptanalysis, binary emulators, signal demodulators) were validated against known test vectors or positive controls before interacting with remote services.
3. **Parallel category specialization**: Dividing Web, Pwn, Crypto, Rev, and Misc into independent workstreams with shared structured notes prevented context drift across 30 challenges.

## License

MIT License — for educational and defensive security research use only.
