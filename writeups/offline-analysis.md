# Offline Signal, Binary, Game-State & Forensics Writeups

Detailed technical notes for six BackdoorCTF 2026 challenges solved via deterministic offline analysis.

---

## 1. Nameplate (Misc — 480 pts)

### Problem Overview
Reconstruct engraved lettering from dual-channel stepper-motor audio captured by a hull camera, given mechanical cam specifications and a partial bus position log covering segments 1–3 (out of 6 total segments).

### Method
1. **Calibration from logged segments**: The audio is sampled at 48 kHz. In the single-axis calibration clip running at 1,500 steps/s, each step spans exactly `48,000 / 1,500 = 32` samples.
2. **Axis separation & direction templates**: Subtract the shared 47 Hz and 94.3 Hz common-mode components across the two channels to isolate axes A and B. Construct forward/reverse step templates `q` for each axis, score each pulse window `x` via normalized projection `(x · q) / (q · q)`, and accumulate signed step counts.
3. **Stroke segmentation**: Gaps exceeding 20 ms delineate tool-up travel vs. pen-down engraving strokes. Only pen-down trajectories are plotted to avoid connecting unrelated glyphs.
4. **Kinematics mapping**: Using the periodic outer radius profiles `r` (720 points/rev) of cams #14 and #17, convert signed steps `s` with steps-per-revolution `P` (Axis A: 4,800 for segments 1–3 and 5,200 for segments 4–6; Axis B: 4,000 throughout) into link angles `theta = [r(-720*s/P) - r(0)] / 20`, then project to 2D coordinates via:
   `z = exp(i * (A + 47.5 * pi / 180)) * (110 + 90i * exp(i * B))`.
5. **Verification**: All 142 strokes across segments 1–3 matched the 100 Hz bus position log (`31,649` rows) at both start and end coordinates before applying the calibrated pipeline to segments 4–6 (281 strokes).

---

## 2. Understand The Flow (Rev — 413 pts)

### Problem Overview
Analyze a 1,456-byte binary canvas extracted from a multi-stage reverse-engineering artifact to recover rendered ASCII glyphs.

### Method
1. **Dimension & orientation check**: Reading `stage2.bin` (1,456 bytes, 12 distinct printable byte values) as `16 x 91` (`index = 16*y + x`) and rotating 90 degrees clockwise to `91 columns x 16 rows` maps `(i, j)` to `16 * (90 - j) + i`.
2. **Row-density segmentation**: Counting dark glyph characters (`@BMW$&`) per row yields 497 dark cells. Splitting strictly on empty rows (`D(y) = 0`) cleanly partitions the 91 rows into 12 non-empty bands of heights `6, 5, 5, 6, 13, 6, 5, 5, 5, 5, 5, 13` (`79 non-empty + 12 empty = 91`), avoiding the glyph clipping caused by naive fixed 5-row slicing.

---

## 3. Out of Scope (Misc — 391 pts)

### Problem Overview
Cross-verify image crop coordinates and an embedded monochrome bitmap stored inside a custom JPEG APP12 segment (`evidence.jpg`).

### Method
1. **Coordinate verification**: A 400 x 300 thumbnail cropped over `[30, 370) x [70, 230)` produces a 340 x 160 region; a 90-degree clockwise rotation yields `160 x 340`.
2. **APP12 binary layout**: The APP12 segment length field reads `6,810` bytes. Subtracting the 2-byte length field, 4-byte `BLND` marker, and two 2-byte big-endian dimension fields leaves exactly `6,800` payload bytes.
3. **Bit-packing check**: At 1 bit per pixel padded per row, `ceil(160 / 8) * 340 = 20 * 340 = 6,800` bytes — exact match, confirming width/height ordering prior to decoding the embedded layer.

---

## 4. tetris (Rev — 250 pts)

### Problem Overview
Reproduce a deterministic 10 x 20 Tetris placement heuristic over 30 fixed pieces and verify intermediate board milestones.

### Method
For each piece, enumerate all valid rotations and horizontal columns, hard-drop to rest, clear completed lines, and select the placement maximizing:

```text
S = 760666 * L - 510066 * H - 356630 * G - 184483 * R
```

where `L` is lines cleared on the current step, `H` is aggregate column height, `G = H - occupied_cells` (holes), and `R = sum(|h_i - h_{i+1}|)` (bumpiness). Ties break by smallest rotation index, then leftmost column. Scoring adds `{0, 100, 300, 500, 800}` for 0–4 lines plus `50 * prev_combo` before incrementing `combo`.

| Pieces Placed | Score | Lines Cleared | Combo | Occupied Cells | Milestone Match |
|---:|---:|---:|---:|---:|---|
| 10 | 350 | 3 | 2 | 10 | Verified |
| 20 | 550 | 5 | 0 | 30 | Verified |
| 30 | 850 | 8 | 0 | 40 | Verified |

Invariant check: `occupied_cells = 4 * pieces_placed - 10 * lines_cleared`.

---

## 5. fun-n-games (Rev — 338 pts)

### Problem Overview
Two deterministic constraint-satisfaction puzzles embedded in a game binary: a Mastermind-style symbol code and a three-hand domino scoring search.

### Method
1. **Stage 1 (7-symbol, 4-slot code with repetition)**: Over all `7^4 = 2,401` candidates, compute exact matches `E` and multiset overlap `C = sum(min(count_cand[s], count_clue[s]))`, yielding feedback `(E, C - E)`. Applying all 10 clues leaves a single unique solution.
2. **Stage 2 (Three-hand domino chain)**: Each hand starts from a seed tile sum `T` and appends 6 remaining tiles on either matching end. Whenever the cumulative pip sum `T` is divisible by 5, the move scores `T / 5`. Enumerating all valid play orders across the three hands gives `30 x 40 x 70 = 84,000` combinations, of which exactly one achieves 9 positive-scoring moves totaling 29 points across 18 steps.

---

## 6. Up to Date (Forensics — 435 pts)

### Problem Overview
Correlate multi-source Windows forensic artifacts (Edge History, NTFS MFT & USN Journal, Prefetch, and HTTP proxy logs) into a single UTC event timeline.

### Key Methodology
- Normalize every timestamp to UTC while preserving original source and event type (download, file creation, copy, rename, execution, installation).
- Cross-check NTFS MFT record numbers and USN rename sequences against Edge download timestamps (18:52–18:55 UTC), file system activity (20:31–22:25 UTC), and Prefetch / proxy correlation window (22:31:20–22:31:47 UTC).
- Separate proven chronological adjacency from causal claims when reconstructing the installer execution chain.
