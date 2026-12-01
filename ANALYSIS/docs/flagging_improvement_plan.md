# Flagging improvement plan (from the manual review of 2026-11-23/25)

Plan to improve the automatic error flagging of `fix_problems.py` (and the viewer checks) using the manual review
exported from the viewer. Status of each step at the end (section 5).

Sources (non-STAPLE rows only; STAPLE rows are ignored everywhere in this plan):
- `RESULTS/error_report/review_viewer_2026-11-25_Delineations.csv`: 131 reviewed rater delineations.
- `RESULTS/error_report/review_viewer_2026-11-25_Errors.csv`: 278 errors (automatic ones confirmed / rejected /
  not decided, and 25 added manually).

## 0. Context that changes how the review must be read

- **The review was made before `swapped_labels` and `stray_points` existed** (review 2026-11-23 → 2026-11-25 16:16;
  `swapped_labels` committed 2026-11-25 20:22). The only `fix_problems.py` flag at review time was `nuclei`; all the
  other automatic errors came from the viewer checks (isolated fragment, gap, abnormal volume, voxels outside frame).
- `DATA/DELINEATION_CLEAN` has been rebuilt and fixed since (2026-11-30). **The reviewed state is the
  `build_clean_data.py` state**, i.e. `DATA/DELINEATION_BEFORE_FIX` for the fixed files + the unchanged files.
  Every evaluation must run on that state (fresh `build_clean_data.py`, then `fix_problems.py --no-changes`).
- 6 of the 11 manual "swapped labels" are already fixed by today's `swapped_labels` (C_029_1 4_1, C_031_1 4_1,
  C_031_2 11_1, C_033_1 5_4, C_035_2 12_3, C_037_2 12_3).
- Some manual error types do not match their comment and must be re-typed in the benchmark:
  C_001_2_7_2 "nuclei" → L3 incomplete; C_031_2_11_7 "incomplete" → right L6 missing (one side);
  C_035_1_5_5 "swapped" → remark on the L3 shape.

## 1. Diagnostic results (2026-11-30, on the reviewed state)

| Manual review | Current algorithm | Result |
|---|---|---|
| Isolated fragments (67 confirmed, 7 rejected) | `stray_points` (5 mm margin) | 59/67 confirmed caught; the 8 missed are 3–5 mm from the block; 3/7 rejected also flagged |
| Gaps between slices (29 confirmed, 22 rejected) | `missing_frames` (20-voxel minimum per side) | **3/29 confirmed caught**, 0 rejected flagged. Smaller side of confirmed gaps: 2–103 vox; of rejected: mostly 1–6 vox → size alone does not separate them |
| Abnormal volume (78 confirmed, 11 rejected) | viewer only (< 50 % or > 200 % of the median) | 47/89 on L7 or L9 = consequence of 7↔9 / 8↔9 swaps. Rejected "high" mostly rater 10_2 (draws generously) |
| Voxels outside the frame (27 confirmed, 0 rejected) | viewer only | reliable; not in `fix_problems.py` (`far_points` not implemented) |
| Swapped labels (11 manual) | `swapped_labels` | 6 fixed today; missed: C_015_2_9_4 and C_021_1_3_1 ("relabelling would merge labels"), C_017_1_3_1 (Dice 0.46), C_017_1_3_3 (not flagged: peers also wrong) |
| Incomplete L3 (10 + 1 re-typed) | none (`incomplete` not implemented) | see below |
| Shifted (C_003_2_16_2, C_017_1_16_2) | none (`shifted_scan` not implemented) | coverage of the peers' L3 ≈ 0 on both, shapes normal |
| `nuclei` deletions (4 rejected, 5 not decided) | `nuclei` deletes any non 1–9 mask | reviewer: extra labels must be checked, not deleted |

**Incomplete L3 (Pulvinar, yellow), visual finding.** Rendering the rater's L3 contour over the frequency of L3 among
the other raters (5 slices × 3 planes) shows the same pattern on C_003_2 8_3 / 8_7, C_005_2 8_7, C_009_2 9_3,
C_025_2 10_2: **the inferior part (tail) of the Pulvinar is not drawn**, even when the total volume is normal or high.
Per side (22 manual sides vs 202 others, scans with ≥ 3 raters):
- volume ratio to the median: median 0.81 (viewer threshold 0.5 catches none); bounding-box extents do not separate;
- **lowest L3 slice ≥ 3 slices above the peers' lowest slice: 6 flagged, 6 true**;
- coverage of the peers' majority L3 < 0.65: 36 flagged, 14/22 true; most false positives are other problems
  (shifted 16_2, deleted 9_4, rater without L3);
- recurrent raters: 8_7 (4 scans), 9_3 (3 scans).

**Extra labels (> 9 nuclei), finding.** Over all 425 delineations, 20 extra labels exist (10, 11, 12, 13, 35).
18 are **real nuclei with a wrong number**: 190–2,300 voxels, usually 2 pieces (left + right), ≤ 2 mm from the other
nuclei, and the file usually lacks one of 1–9 (e.g. `missing 8; extra 10`, `35 → 9`). Only 2 are specks:
C_003_1_1_4 label 10 (11 vox), C_009_2_9_4 label 11 (5 vox).

## 2. Plan

**Method (reviewer's request, 2026-11-30): the reviewer's flags are the teacher.** First I learn the reviewer's
criteria from what they did, then I teach them to the algorithms:
1. **Learn** — look at every reviewer decision (confirmed, rejected, added by hand, and also errors the algorithm
   and the reviewer agree on), not only at the disagreements, and write down for each error type the rule the
   reviewer applied (what makes them confirm, reject or add an error), with the cases that show it.
2. **Teach** — turn each written rule into the check of the algorithm (features + thresholds), without adding
   criteria the reviewer did not use.
3. **Check** — measure the algorithm against the reviewer's decisions (step 1) and look at every remaining
   disagreement. A disagreement is either a rule that was not learnt well (→ back to 1) or a possible mistake of the
   reviewer (→ asked to the reviewer, never decided by me).
4. **Generalise** — run the checks on the delineations that were not reviewed; a sample of what they flag, and of
   what they do not flag, goes back to the reviewer (step 4). Their answers are added to what is learnt.

Every algorithm goes through this loop: the existing ones (`swapped_labels`, `nuclei` → `extra_nuclei` /
`missing_nuclei`, `stray_points`, `missing_frames`) and the new ones (`incomplete`, `shifted_scan`, `far_points`).
`lr_flip` and `stopped_halfway` have no reviewer flag to learn from: left as they are unless the reviewer flags such
cases. The fixes (relabelling, removed voxels, deletions) are also checked against the reviewer's flags on the same
spots, and by before / after images.

**Targets per check** (against the reviewer's decisions): at least 90 % of the confirmed / added errors caught,
no rejected error flagged, every fix of the checked sample correct. Kept in a table per check, with its score at
each run, the rule learnt and the cases that support it.

### Step 1 — Benchmark from the review
A script reads the two review CSVs (STAPLE excluded), re-types the 3 rows above, and normalises each error to
(delineation, error type, label, side, position, decision). It runs every check on the reviewed state and reports
precision / recall per check. "Not decided" is excluded; unreviewed delineations count as unknown.
Thresholds are kept simple and checked scan-out (small sample: 22 incomplete L3 sides).

### Step 2 — Learn the reviewer's criteria, visually
For every reviewer decision (and, after each change, every remaining FN / FP): an image of the rater's label (contour) over the frequency of that label among the other raters,
5 slices × 3 planes around the flagged position; one contact sheet per error type and decision. The rule learnt
for each error type is written in this file before the algorithm is changed.

### Step 3 — Algorithm changes

**a. `nuclei` split into two problems (requested 2026-11-30).**
- `missing_nuclei` (< 9): flagged and **deleted**, the fix text lists the missing nuclei
  (`deleted: missing 7 8`). Runs after `swapped_labels`, so renumbered nuclei are counted.
- `extra_nuclei` (> 9): each extra label is classified:
  - **outlier** (few voxels, or pieces far from the other nuclei, or not overlapping any nucleus of the peers)
    → the label is set to 0 (fix text `fixed: label 11 removed (5 vox, outlier)`), the rest of the file goes
    through the normal pipeline;
  - **real nucleus** (large, bilateral, next to the other nuclei) → not deleted: it is left to `swapped_labels`
    (renumbering, e.g. 10 → the missing nucleus); if still extra after that, flag only.
  - Order: `swapped_labels` → `extra_nuclei` → `missing_nuclei` → the rest.
- Columns `nuclei_flag/_fix` are replaced by `extra_nuclei_*` and `missing_nuclei_*` (viewer, staple report,
  before/after page and tests follow).

**b. `incomplete` (new, flag only).** Per label and side, against the majority of the other raters: coverage of the
peers' region, and how many slices each edge stops short (in priority the inferior edge of L3). Also a
**one-hemisphere** check (a label drawn on one side only, e.g. right L6 of C_031_2_11_7). With < 3 raters: a peer-free
rule (position of L3's inferior edge relative to L1/L2 in the same delineation). Per-rater summary (recurrent raters).

**c. `swapped_labels`.** One-to-one optimal matching of labels to nuclei (removes "would merge labels"); consensus
from peers not flagged shifted / swapped (C_017_1); a peer-free anatomical check (relative positions of 7, 8, 9)
for the 45 delineations of scans with < 3 raters. Recheck volumes after relabelling.

**d. `shifted_scan` (new, flag only).** Low overlap with the peers on every label while volumes and shapes are
normal; estimate the shift (centroid offset / cross-correlation). Known: 16_2.

**e. `missing_frames`.** Replace the 20-voxel minimum by a peer rule: a gap is a missing frame when the other raters
draw that label on the empty slice at that place; a speck outside the peers' region is a stray point.

**f. `stray_points`.** Same distance in the viewer and in the script (3 vs 5 mm today); keep a piece lying inside
the peers' region of that label.

**g. `far_points`.** Port the viewer's "voxels outside the frame" check (27/27 confirmed); check its overlap with
`stray_points`.

**h. Abnormal volume.** Kept as a viewer cross-check (symptom, not a problem); systematic "high" reported per rater.

### Step 4 — Loop with the reviewer
Recompute the benchmark, run the new checks on the unreviewed delineations, give a short list to review in the
viewer, add the answers to the benchmark.

### Step 5 — Integration and documentation
New checks flag only (no fix defined) unless stated; viewer shows the new flags; synthetic unit tests +
`tests/test_rerun.py` idempotence.

**Rule for every step (not only at the end): ALL the `.md` files are updated accordingly, in the same commit as the
code change.** At the end of each step, every `.md` of the repo is checked and updated wherever it describes
something the step changed (problems, columns, file names, folders, run order, STAPLE rule, numbers):
- this file: status of the step, results of the benchmark run, decisions taken;
- `ANALYSIS/docs/analysis_output.md`: file table, problem table, things to worry about, suggested instruction
  changes, decision history;
- `ANALYSIS/docs/viewer.md`: new error types / flag columns (`extra_nuclei`, `missing_nuclei`, `incomplete`,
  `shifted_scan`, `far_points`), STAPLE exclusions shown in the viewer;
- `ANALYSIS/docs/explore_delineations.md` (+ the notebook): problem columns renamed / added;
- `ANALYSIS/delineation_explorer/delineation_explorer.md`: if anything it relies on changes;
- `RESULTS/staple_report.md` (regenerated by `staple.py`): new eligibility rule, excluded delineations;
- `README.md`, `DOCUMENTATION/context.md`: new scripts, folders (`RESULTS/flag_benchmark/`) and run order;
- `DOCUMENTATION/questions.md`: open questions for the supervisors (e.g. what to do with real extra nuclei);
- `.claude/agents/cleaning.md`: if it lists files or folders that change.
`analysis_instructions.md` is edited only on the reviewer's explicit request (otherwise changes are suggested in
section 3 below and in `analysis_output.md`). `README.md` is never edited by an AI. A step is "done" in the status
table only once its `.md` updates are made.

## 3. Suggested changes to `analysis_instructions.md` (for the human to make)

**Applied on 2026-11-30 at the reviewer's request** (minimal wording, in the style of the file): problems 1, 2, 6
redefined; solutions 1), 2), 5) (former "6) TO IMPLEMENT", which describes missing frames), 6), 8) added; STAPLE
only from clean delineations; review exports named as the reference. Not applied: the conflict with the general
rule "deleted only when no fix can make it usable", and `far_points` (not a problem of the instructions).

- Problems 1–2: "1. More than 9 nuclei: each extra label is checked; outliers (random pixels, few voxels, far from
  the nuclei) are removed and the delineation goes on through the pipeline; extra labels that are real nuclei are
  renumbered by problem 4 when possible, otherwise flagged. 2. Fewer than 9 nuclei (after problem 4): the
  delineation is deleted, the fix text lists the missing nuclei."
- Solution "2) If less than 9 nuclei delete the delineation": add "after the swapped-labels relabelling", and decide
  whether a nucleus drawn on one side only counts as missing.
- Problem 6 (incomplete): "a nucleus is incomplete when a part that the other raters agree on is not drawn
  (e.g. inferior Pulvinar, L3): flag only".
- Problem 8 (shifted): "the delineation overlaps the other raters poorly on every nucleus while its shapes are
  normal: flag only (or exclude from STAPLE?)".
- Problem 5 / 6 (missing frame): "a gap counts when the other raters draw the nucleus on the empty slice".
- General rule "A delineation is deleted only when no fix can make it usable" conflicts with deleting a file that
  misses one nucleus (its 8 other nuclei are usable): to decide.
- Add the manual review as an input: "the viewer review exports in `RESULTS/error_report/` are the reference used
  to evaluate the flagging".

## 4. Decisions (2026-11-30, answers of the reviewer)

| Topic | Decision |
|---|---|
| Extra labels, outliers | "Small or far" (< 50 voxels in total, or every piece > 5 mm from nuclei 1–9) → the label is removed (fix), the delineation goes on through the pipeline |
| Extra labels, real nuclei | **Never removed nor renumbered automatically**: flagged as extra, with a **suggested** nucleus by anatomy (position rule learnt from well-labelled delineations) written in the fix text; checked by hand later, a correction step will be defined then |
| Missing nuclei | "< 9" = **cardinality**: number of nuclei (1–9 + real extra labels) < 9 → deleted, missing nuclei listed. A file with missing 1–9 numbers but real extra labels making 9 nuclei (e.g. G_001_2_16_3, C_027_2_11_1) is **kept** and flagged |
| Nucleus on one side only | `incomplete`, flag only (file kept) |
| Incomplete, shifted | Flagged, file kept, **excluded from STAPLE** |
| New STAPLE rule | A scan gets a reference only from **≥ 3 clean delineations**. Not clean = still flagged for: incomplete, shifted, swapped labels not fixed, real extra nuclei, missing frames. Not blocking: stray points (fixed), far points (fixed) |
| Manual resolution | Later. For now everything is only flagged; files will be corrected by hand afterwards and the pipeline rerun on them to check the corrections |
| `far_points` | Fix: far voxels set to 0 (copy kept in `DELINEATION_BEFORE_FIX`) |
| Benchmark data | Reads `DATA/DELINEATION_BEFORE_FIX` when a copy exists, else `DATA/DELINEATION_CLEAN` (= the files as reviewed); flags computed in memory, nothing in `DATA/` changed |
| Results kept | `RESULTS/flag_benchmark/` (CSV + short markdown report per run + diagnostic images), versioned |
| Git | Branch `flagging-improvements` from `main`, one commit per step, no push without asking |

**Answers of the reviewer to the step 2 disagreements (2026-11-30):**

| Topic | Decision |
|---|---|
| Missing frames | Rule on **any axis** ("we want generalisation"), best threshold: smaller part **≥ 3 voxels** (27/29 confirmed caught, 10/22 rejected flagged; the only any-axis threshold reaching the 90 % target). Flag only |
| Swaps seen as abnormal volumes | The 6 volume-pair cases are swaps (C_017_2_9_4, C_021_1_3_4, C_023_2_10_2, C_025_2_10_2, C_027_1_4_1, C_027_2_11_5) |
| Scans with < 3 raters (and others shifted / swapped) | The **anatomy check decides the flag** (positions of the labels); flag only with the suggested relabelling, never a relabelling from anatomy alone; no more blanket "check manually" flag |
| Shifted | C_001_2_1_1 and C_009_1_9_1 are shifted (as the two 16_2) |
| C_017_1_3_3 | Not swapped (item left out) |
| Incomplete | Partial drawing checked on **L3 only**; every nucleus checked for "drawn on one side only" |
| C_027_2_11_3 (empty) | Deleted |
| `far_points` | Separate problem, **before** `stray_points`: pieces far from the delineation's main structure (> 10 mm, the viewer's "outside the frame"), set to 0; `stray_points` handles the closer pieces |

These decisions replace the corresponding options of section 2 (3a: real extras are flagged with a suggestion,
never passed to an automatic renumbering beyond today's `swapped_labels`).

Additional suggestion for `analysis_instructions.md` (STAPLE section): "STAPLE is computed only for scans with at
least 3 clean delineations: delineations still flagged for incomplete, shifted, unfixed swapped labels, real extra
nuclei or missing frames are left out (stray and far points do not count, they are fixed)."

## 5. Status

| Step | Status |
|---|---|
| 0–1 diagnostics (numbers above) | done 2026-11-30, by throw-away scripts (not in the repo) |
| 1 benchmark script | **done** 2026-11-30: `ANALYSIS/flag_benchmark.py`, baseline in `RESULTS/flag_benchmark/2026-11-30_1839_baseline/` (see 'Benchmark runs') |
| 2 learn the reviewer's criteria | **done** 2026-11-30: `ANALYSIS/flag_images.py` (contact sheets of every decision, `RESULTS/flag_benchmark/2026-11-30_1839_baseline/images/`), rules in section 7, disagreements answered (section 4) |
| 3 algorithm changes | **done** 2026-11-30 (commit "Step 3"): every rule of section 7 in `fix_problems.py`; reviewed by an independent agent (4 bugs found and fixed: idempotence of `swapped_labels` with peers fixed / deleted later → extra passes in `main()` and peers with < 9 nuclei left out; partial swap fix text; `far_points` seed); `staple.py` clean-only; tests updated. Two changes after learning: L3 coverage threshold 0.65 instead of 0.70 (same 10 reviewer cases, 66 instead of 80 flags on the whole data); `far_points` main structure grown from the largest piece(s) |
| 4 loop with the reviewer | list ready: `RESULTS/flag_benchmark/2026-11-30_2039_step3-final-all-scans/to_review.csv` (53 delineations, section 8); real data rebuilt with the new rules on 2026-11-30 (identical to the temporary run): **waiting for the reviewer** (viewer `RESULTS/viewer/index.html`) |
| 5 integration and docs | done with step 3 (viewer error names, `staple.py`, tests, `analysis_output.md`, `viewer.md`, `questions.md`, `context.md`); to finish after step 4 |

## 6. Benchmark runs

`python ANALYSIS/flag_benchmark.py --name <label>`: every run is kept in `RESULTS/flag_benchmark/<date>_<label>/`
(`report.md`, `items.csv`, `flags.csv`) and its scores appended to `RESULTS/flag_benchmark/history.csv`.

How the reviewer's decisions are read:
- reference data = the files as reviewed (checked identical to the viewer data of 2026-11-23); the 9 delineations
  already deleted at review time were never seen: flags on them are counted as "not seen", not as false alarms;
- an item 'confirmed' / 'added' is an error, 'rejected' is not, 'not decided' is left out; a reviewed delineation
  where the reviewer marked nothing of a type is a "no error" for that type;
- matching at the level of the label / side / slices named by the fix texts; `swapped_labels`, `nuclei`,
  `shifted_scan`: whole delineation; `nuclei` items are about the deletion (error = must be deleted, rejected = must
  be kept); abnormal volumes are only reported as "explained" by a flag on the same label (symptom, not a problem).

| Run | far | gap | incomplete | nuclei (rejected deleted) | shifted | stray (rejected flagged) | swapped | volume explained |
|---|---|---|---|---|---|---|---|---|
| 2026-11-30 baseline | 27/27 | 3/29 | 0/11 | 4/4 deleted | 0/2 | 59/67 (3/7) | 9/10 | 49/78 |
| 2026-11-30 step2-reference (reviewer's answers read: 15 swaps, 4 shifted, the empty mask to delete) | 27/27 | 3/29 | 0/11 | 1/1 deleted, 3/3 rejected deleted | 0/4 | 59/67 (3/7) | 15/15 | 49/78 |
| 2026-11-30 **step3-final** | 27/27 | **27/29 (8/22)** | **11/11** | 1/1 deleted, **0/3** rejected deleted | **4/4** | **64/67 (4/7)** | **15/15** | **71/78** |

Flags of step3-final on reviewed delineations where the reviewer marked nothing: `incomplete` 7, `swapped_labels`
4 (anatomy: C_001_1_1_3, C_003_1_1_3, C_011_2_9_2, C_011_2_9_4), `missing_frames` 4; precision (flags on an error
/ flags on decided items): far 100 %, shifted 100 %, missing_nuclei 100 %, stray 96 %, swapped 79 %, incomplete 75 %,
missing_frames 73 %. Whole data (408 delineations, temporary run `step3-all-scans`, before the 0.65 threshold):
shifted 8, swapped 93 (51 relabelled, 22 anatomy only, 14 Dice too low, 6 would merge), extra_nuclei 8 (6 real),
missing_nuclei 17 (13 deleted), far 115, stray 90, missing_frames 94, incomplete 88 (66 with 0.65).
Whole data with the final code (`2026-11-30_2039_step3-final-all-scans`, 2 passes): shifted 8, swapped 93,
extra_nuclei 8, missing_nuclei 17, far 115, stray 90, missing_frames 94, incomplete 70. STAPLE: 148 of the 395
delineations kept are not clean, 43 of the 110 scans keep ≥ 3 clean delineations (79 with ≥ 3 delineations).

Baseline flags on nothing the reviewer marked: 21 `swapped_labels` (12 "only 1–2 raters / empty consensus: check
manually", 9 others including 3 relabellings 7↔9 the reviewer did not flag: C_017_2_9_4, C_025_2_10_2, C_027_1_4_1),
1 `stray_points` (C_003_2_16_2, the shifted rater), 1 `missing_frames` (C_001_2_7_2, label 3 L z 138–139).

## 7. Rules learnt from the reviewer (step 2, 2026-11-30)

Learnt from the contact sheets (`python ANALYSIS/flag_images.py`, in `RESULTS/flag_benchmark/<run>/images/`:
the rater's nucleus as a gold contour over the frequency of that nucleus among the other raters) and from
measurements on the files as reviewed. "Others" = the other raters of the scan the reviewer could see;
"majority" = strict majority of them (with 2 others, both). Numbers = reviewer's decisions matched / total.

| Error type | What the reviewer did (rule learnt) | Evidence | Disagreements to ask |
|---|---|---|---|
| **Incomplete L3** | Flags L3 when the **inferior part** that the others draw is not drawn (9/11 cases), or when L3 is too narrow left-right (C_033_1_5_7). Also a nucleus missing on one side (right L6 of C_031_2_11_7). Only L3 was checked for partial drawing | With ≥ 2 others: L3 side covers < 70 % (and ≥ 20 %) of the others' majority L3, **or** its lowest slice is ≥ 3 slices above theirs → 9/9 reviewer delineations, 9 others flagged. Without others: L3 bottom ≥ 2 slices above the bottoms of L2 and L8 of the same delineation (normally level, median 0) → 8/10, 4 others | Unmarked but flagged by both rules: C_023_2_10_2, C_027_1_4_4, C_031_1_4_4 |
| **Swapped labels** | Adds a swap when the labels 7/8/9 are drawn in each other's place; early in the review the same swaps were only confirmed as **abnormal volumes on both labels** (L7 too big + L9 too small, L8 too small + L9 too big), as the reviewer's own comments say for C_035_2 / C_037_2 | Anatomy (position of each label relative to the centre of its side, learnt from all 425 delineations: spread 1–2.6 mm, 7/8/9 are 6–11 mm apart; best one-to-one assignment ≠ the rater's labels): all 10 explicit swaps but C_017_1_3_3, and the 6 volume-pair swaps (C_017_2_9_4, C_021_1_3_4, C_023_2_10_2, C_025_2_10_2, C_027_1_4_1, C_027_2_11_5). Others' consensus fails when the others are themselves swapped or shifted (C_017_1, C_011_2) and refuses swaps it would have to "merge" (C_015_2_9_4, C_021_1_3_1, C_021_1_3_4) | C_017_1_3_3 (anatomy: labels correct); swaps found by anatomy and not marked: C_001_1_1_3, C_003_1_1_3 (seen without enough others to compare), C_011_2_9_2, C_011_2_9_4 |
| **Shifted** | Whole delineation in another place than the others' | Overlap (Dice) of the whole mask with the others' majority < 0.3: 16_2 in C_003_2 (0.20) and C_017_1 (0.06); also C_001_2_1_1 (0.01, 22 voxels lower, typed "more or fewer nuclei" by the reviewer) and C_009_1_9_1 (0.29, 9 voxels posterior, not marked) | C_001_2_1_1, C_009_1_9_1 |
| **Stray points (isolated fragments)** | Confirms pieces > 3 mm from the block of their nucleus lying **outside** the thalamus; rejects pieces lying inside the region where the others draw nuclei (C_003_2_8_1, C_029_2_11_2) or large pieces just below the nucleus (C_001_2_7_2, 101 voxels, a nucleus cut by a gap) | Distance > 3 mm (viewer), outside the others' majority of any nucleus (< 50 % of the piece inside), not a ≥ 50-voxel piece within 5 mm → 64/67 confirmed, 4/7 rejected flagged (today, 5 mm: 59/67, 3/7) | Rejected: C_001_2_1_1 (single voxels 34–36 mm away), C_009_2_9_2 (only 1 other), C_025_1_4_4 (same pattern as the confirmed C_001_2_7_5) |
| **Voxels far away (outside the frame)** | Always confirmed (27/27) | All already removed by `stray_points` (and by the new rule) | Is a separate `far_points` needed? |
| **Missing frames (gaps)** | Confirms most gaps whose smaller part has ≥ 3 voxels; rejects every gap with a 1-voxel part (9/9); gaps along x are mostly rejected (8/11) | Smaller part ≥ 3 voxels and gap along y or z: 26/29 confirmed, 6/22 rejected flagged; ≥ 3 voxels on any axis: 27/29, 10/22. The others drawing on the empty slice, or the alignment of the parts, do **not** separate them (planned rule 3e rejected) | Which criterion? |
| **Abnormal volume** | Confirms when the nucleus is **in the wrong place** (swap, shift) or really missing; rejects when it is in the right place but drawn more generously or tightly (raters 10_2, 11_4) | 49/78 confirmed volumes already explained by a flag on the same label; the rest are the swaps / shifts / incomplete L3 above | — |
| **Nuclei (> 9 / < 9)** | Rejected or left undecided every deletion, **without seeing the files** (already deleted at review time); comments: "check by hand", "maybe just mislabelled" | 18 of the 20 extra labels are real nuclei placed where the missing one should be (images: C_017_1_3_4, C_027_2_11_1); 2 are specks (C_003_1_1_4: 11 vox, C_009_2_9_4: 5 vox). C_027_2_11_3 is really empty | C_027_2_11_3 (empty: delete?) |

## 8. Step 4 — what goes back to the reviewer

`python ANALYSIS/flag_benchmark.py --review-list <run>` (run made with `--scans all`) writes `<run>/to_review.csv`:
1. the **reviewed** delineations where a new flag lands on nothing the reviewer marked (possible misses of the
   review, or rules learnt too broadly): incomplete L3 (7), swaps found by the anatomy (4: C_001_1_1_3,
   C_003_1_1_3, C_011_2_9_2, C_011_2_9_4), missing frames (4);
2. a **sample of the delineations never reviewed**, per kind of flag (one per scan): shifted, swap from anatomy only,
   swap not fixed, swap fixed (is the relabelling right?), real extra nucleus (is the suggested nucleus right?),
   deleted (< 9 nuclei), incomplete L3, nucleus on one side only, missing frames, far / stray points removed (before /
   after page);
3. a few delineations **not flagged at all**, to look for misses.

How to answer: review them in the viewer as before (confirm / reject the automatic errors, add the missing ones)
and export the review as CSV into `RESULTS/error_report/` (`review_viewer_<date>_Delineations.csv` and
`_Errors.csv`). The benchmark reads every export (the newest review of a delineation counts), so the answers are
added to what is learnt; then the rules are adjusted and `flag_benchmark.py` rerun. The viewer must show the new
flags: the pipeline has to be rerun on `DATA/` first (`build_clean_data.py`, `fix_problems.py`, `staple.py`,
`viewer/build_viewer.py`).

**Step 4 answers so far:** C_001_1_1_2, L3 left too small (239 voxels vs ~1,000), not flagged → rule (c) added to
`incomplete` (L3 smaller than half of the others' median, or of the typical L3 side without others). Benchmark
unchanged on the review; 74 delineations flagged incomplete on the whole data (70 before).

**Automatic fixes (reviewer, 2026-12-01: "fix what can be fixed without manual intervention"):**

| Flag | Decision |
|---|---|
| Missing frames | Flag only (no automatic fill) |
| Real extra nucleus | Renumbered when unambiguous: same nucleus on both sides, missing from the file |
| Swaps not fixed | Relabelled when the anatomy is clear (same relabelling on both sides): with < 3 usable raters, or when the consensus agrees but is too weak; never against the consensus |
| Shifted, incomplete | Flag only (nothing is drawn or moved for the rater) |
