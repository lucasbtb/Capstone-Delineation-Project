# Analysis output

How the instructions of `analysis_instructions.md` were implemented in `ANALYSIS/`, what is still open,
and what to worry about. This file follows the sections of the instructions.

## Overview

```
DATA/DELINEATION_DATA  (raw, from the Google Drive, never modified)
        │
        └── build_clean_data.py ──► DATA/DELINEATION_CLEAN/<scan>/<scan>_<rater>.nii.gz + delineations.csv
                                  └─► RESULTS/build_clean_data_report.csv
                                          │
            fix_problems.py  ── flags / fixes IN PLACE, adds <problem>_flag / <problem>_fix to delineations.csv
                                          │  └─► DATA/DELINEATION_BEFORE_FIX (copy of each file before its 1st fix)
                                          │
            staple.py ◄───────────────────┤  ──► DATA/STAPLE              (reference delineations)
                                          │   └─► RESULTS/staple_report.md + staple_report_*.csv
                                          │
            viewer/build_viewer.py ◄──────┘  ──► RESULTS/viewer/index.html (visual comparison, clean data only:
                    ▲                             delineations.csv + problem columns + DATA/STAPLE)
                    ├──────────── DATA/STAPLE
                    └─ viewer/build_before_after.py ──► RESULTS/viewer/before_after.html (what fix_problems.py
                                 changed: DATA/DELINEATION_BEFORE_FIX vs DATA/DELINEATION_CLEAN)

delineation_explorer/   opens any .nii / .nii.gz in a local page (independent of the pipeline)
```

| File | Role |
|---|---|
| `build_clean_data.py` | Initial problems: cleans and reorganises the raw delineations (~7 s) |
| `staple.py` | STAPLE reference delineation per scan (~10 s) |
| `explore_delineations.ipynb` | Notebook summarising `delineations.csv` with charts: delineations by type and session, raters per scan (STAPLE threshold), sessions per subject, per group / rater, problems flagged, what the cleaning did. Read-only |
| `helpers.py` | Shared helpers: reading files whatever their format, reading names, Dice, reorientation |
| `fix_problems.py` | Further problems: one function per problem, flags each delineation and fixes it in place (~16 min on the whole data, ~6.5 min for a rerun) |
| `tests/test_rerun.py` | Checks on a synthetic scan (temporary folder, never `DATA/`) that a 2nd run of `fix_problems.py` changes nothing and keeps the fix history (~5 s) |
| `viewer/` | Web page comparing the raters of a scan with each other and with the STAPLE reference, showing the `fix_problems.py` flags; a **before / after page** showing what `fix_problems.py` changed in each file; a CSV reader (`docs/viewer.md`) |
| `delineation_explorer/` | Web page to open any delineation files (`delineation_explorer/delineation_explorer.md`) |
| `flag_benchmark.py` | Scores the flagging of `fix_problems.py` against the manual review (`RESULTS/error_report/`): runs `fix_problems.py` on the files as reviewed, in a temporary folder (never `DATA/`), writes `RESULTS/flag_benchmark/<run>/report.md` + `history.csv` (~40 s) |
| `flag_images.py` | Contact sheets of the reviewer's decisions (files as reviewed): the rater's nucleus over the frequency of that nucleus among the other raters, one PNG per error type and decision in `RESULTS/flag_benchmark/<run>/images/` (~2 min) |
| `flagging_report.py` | PDF report of the problems (`RESULTS/flagging_report.pdf`): for each problem, how it is flagged, how it is corrected, its numbers on the data and on the review, and before / after pictures of real cases (~10 s) |
| `docs/flagging_improvement_plan.md` | Plan (and diagnostic numbers) to improve the automatic flagging from the manual review in `RESULTS/error_report/` |

Run order:

```
pip install -r requirements.txt                 # once
python ANALYSIS/build_clean_data.py             # DATA/DELINEATION_CLEAN + delineations.csv (copy in RESULTS/CLEAN_DELINEATION), RESULTS/build_clean_data_report.csv
python ANALYSIS/fix_problems.py                 # flag + fix the further problems (--no-changes: flag only)
python ANALYSIS/staple.py                       # STAPLE references, 4 scans in parallel (--workers N, --resume)
python ANALYSIS/viewer/build_viewer.py          # then open RESULTS/viewer/index.html (also builds before_after.html)
python ANALYSIS/flag_benchmark.py --name <label> # scores of the flagging against the manual review (RESULTS/flag_benchmark/)
python ANALYSIS/flag_benchmark.py --scans all --name <label>   # same, run on every scan (flags.csv for all)
python ANALYSIS/flag_benchmark.py --review-list <run>  # <run>/to_review.csv: what to check in the viewer (plan, step 4)
python ANALYSIS/flag_benchmark.py --rescore <run>      # score again the flags of a run (new reviews), no rerun
```

Every script rebuilds its outputs from scratch: rerun the later steps after changing an earlier one.

---

## Initial problems and `build_clean_data.py`

### How each listed problem is handled

| Problem (instructions) | How `build_clean_data.py` handles it | On the current data |
|---|---|---|
| **1. Files not named correctly** | Subject (C/G + ID) and session read from the name, tolerating `SUBCO29`, `SUBC20`, `ses01`, `Session 2`…; known mistakes fixed by hand in `NAME_FIXES`: 9b `ses9` → 1, 6j every file → ses1, 5f `SUBJEC35–37` → C, 5a `Sub 32- Final` → C, ses1, 8b `SUB008` → C. File type read from the **content**, not the extension: NIfTI files with a misleading name (`.nii`, `.nii.gz.gz`, `.zip`, uncompressed `.nii.gz`) are rewritten as real `.nii.gz`; non-NIfTI files are not copied | 13 names corrected, 35 files converted, 2 non-NIfTI files not copied (`.docx`, `.DS_Store`); every file can now be placed |
| **2. Duplicate files** (same rater, same scan) | Compared by voxel content. Exact copies → one kept (the real `.nii.gz` first). Different content → the **most recently modified** file is kept (earlier ones were unfinished saves) | 13 exact copies and 2 older versions (rater 15a) not copied |
| **3. Files are scans, not delineations** | A file with non-integer values is an MRI, not a mask → not copied | 15 MRIs not copied (raters 7d, 10j, 11e, 13f, 15g) |
| **4. Not sure the axis is always correct** | The header must be RAS (axis 0 → right, 1 → anterior, 2 → superior) on a 192×224×224 grid at 1 mm. A non-RAS header is reoriented to RAS (same voxels, stored in RAS order); a grid still wrong after that → not copied | Every file is already RAS on the right grid: nothing reoriented |

### The "Solution" section, point by point

| Instruction | Implementation |
|---|---|
| Takes the Google Drive structure in `DELINEATION_DATA` | Reads `DATA/DELINEATION_DATA/Group N/Rater Nx/…` (never modified) |
| Makes a `DELINEATION_CLEAN` folder | `DATA/DELINEATION_CLEAN/`, emptied and recreated on every run |
| One folder per scan (C/G ID + session) | e.g. `C_001_1/` = subject C 001, session 1 (110 scans) |
| Renamed `{G\|C}_<ID>_{1\|2}_<ratergroup>_<raterid>` | e.g. `C_001_1_3_2.nii.gz` = rater 2 of group 3 |
| Raters with no delineation removed, the others renumbered | Empty rater folders removed (86); within each group the remaining raters are numbered 1, 2, 3… in their original letter order (Group 3 with 3a empty, 3b, 3d → `3_1`, `3_2`) |
| Dataframe `index, filepath, scantype, delineationID, session, raterID` | `DATA/DELINEATION_CLEAN/delineations.csv` (425 rows), duplicated as `RESULTS/CLEAN_DELINEATION/delineations.csv` (versioned, since `DATA/` is git-ignored; `fix_problems.py` refreshes the copy every time it saves the table, so both stay identical). Extra column, not in the instructions: `raw_filepath`, the raw file each clean file was made from (relative to the project root, e.g. `DATA/DELINEATION_DATA/Group 1/Rater 1a/SUBC001_ses1_Rater1a_manual_seg.nii.gz`) |
| Unclear files are renamed | See problem 1 and `NAME_FIXES` |
| Duplicates are handled | See problem 2 |

Extra output, not in the instructions: `RESULTS/build_clean_data_report.csv`, the log of everything the cleaning
did. One row per raw file and issue: `original_file, issue, action, new_file`. `action` is "not copied…" or what
was done (converted, reoriented, placed with the corrected name); `new_file` is the delineation it became.
A delineation with no row was copied unchanged. The viewer no longer reads it (it only shows the clean data);
it stays readable in the viewer's CSV reader.

**Team delineations (group 99).** `build_clean_data.py` also reads `DATA/completed_personal_delineation/`
(the team's own delineations, flat folder, never modified, ignored by git: each member gets it separately).
Files are named `SUBC013_ses1_<firstname>_manual_seg.nii.gz`; they go through the same checks (type, MRI,
grid, duplicates) and become raters of **group 99** with fixed numbers (`TEAM` in the code: eliott `99_1`,
hector `99_2`, lucas `99_3`, pia `99_4`), so adding a file never renumbers anyone. They are treated like
every other rater by `fix_problems.py`, `staple.py` and the viewer. A file without a known first name is not
copied (reported); a missing folder means no team delineations. In the report, their `original_file` starts
with `completed_personal_delineation/` (Drive files keep their path relative to `DELINEATION_DATA`).

Current result: **425 delineations = 408 from 440 raw Drive files + 17 team files, 110 scans, 67 subjects,
81 Drive raters + 4 team raters.** (The 408 Drive delineations are unchanged by the team addition: checked.)
Of the 17 team files, 3 will be caught by `nuclei` / `swapped_labels`: `C_009_1_99_4` (labels 1–7, 9, 10:
8 is probably drawn as 10), `C_016_1_99_1` (only labels 1–4: unfinished), `C_028_1_99_2` (8 missing).

---

## Further problems and `fix_problems.py`

Works on `DATA/DELINEATION_CLEAN` and its `delineations.csv`.

### Architecture, point by point

| Instruction | Implementation |
|---|---|
| One function per problem in `fix_problems.py` | 10 functions (problems 1 and 2 are separate: `extra_nuclei`, `missing_nuclei`), all `problem(d, no_changes=False) -> (flag, fix)` |
| Iterates over all the delineations in `delineations.csv` | `run_problem(name, table)` calls the function on every row (skipping files already deleted by an earlier fix) |
| Adds `<problem>_flag` and `<problem>_fix` columns | e.g. `missing_nuclei_flag` (True / False) and `missing_nuclei_fix` (standardised text: `deleted: missing 9 (8 nuclei)`, or `not fixed (no_changes): missing 9 (8 nuclei)`; empty if nothing to do) |
| Unless `no_changes=True`, fixes the delineation IN PLACE | `d.save(voxels)` rewrites the file (same grid, header, type; written then renamed), `d.delete()` removes it. Not in the instructions: before the **first** change or deletion of a file, both copy it to `DATA/DELINEATION_BEFORE_FIX/<scan>/<same name>` (`keep_original`). A copy is never overwritten (a rerun or a 2nd fix keeps the state of `build_clean_data.py`); `build_clean_data.py` empties the folder. Used by the viewer's before / after page to check the fixes |
| Saving the CSV and the files at the same time | The table is saved right after every file a fix changes, and at the end of each problem |
| All problem functions are idempotent | Running a problem twice gives the same result as once, files **and** table: the functions find nothing new on fixed files, and `run_problem` keeps what earlier runs recorded (`merge_history`, see "Things to worry about" 9). Test: `python ANALYSIS/tests/test_rerun.py`. New problems must keep this property, e.g. a fix must not apply again to an already fixed file |
| Problem functions can call helpers | They use `helpers.py` (`load`, `get_labels`…); `d.peers()` gives the other raters of the same scan, `d.usable_peers()` the same without those flagged shifted |
| A main function runs every other function | `main()` runs every problem; problems not implemented yet are reported and skipped |
| Every function can run on a single delineation | `--delineation C_001_1_3_2` (name or index); in Python, `run_problem(name, table, [index])` or `problem(Delineation(table, index))` |

```
python ANALYSIS/fix_problems.py                              # every implemented problem, fixing
python ANALYSIS/fix_problems.py --no-changes                 # only flag
python ANALYSIS/fix_problems.py --problem stray_points       # one problem
python ANALYSIS/fix_problems.py --delineation C_001_1_3_2    # one delineation
```

`build_clean_data.py` rebuilds `DELINEATION_CLEAN` from scratch, which restores deleted files and removes
the problem columns: rerun `fix_problems.py` after it.

### Problems

The rules were rewritten on 2026-11-30 to reproduce the manual review made in the viewer
(`flagging_improvement_plan.md`: rules learnt in section 7, reviewer's decisions in section 4). Run order =
`PROBLEMS`: `shifted_scan`, `swapped_labels`, `extra_nuclei`, `missing_nuclei`, `far_points`, `stray_points`,
`missing_frames`, `incomplete` (then `lr_flip`, `stopped_halfway`, not implemented). "The others" = the other raters
of the scan, without those flagged shifted and those `missing_nuclei` will delete (fewer than 9 nuclei in total).
Scores against the review: `RESULTS/flag_benchmark/` (section 6 of the plan; `python ANALYSIS/flag_benchmark.py`).

**Several passes.** The problems use the other raters of the scan, which a later problem of the same pass may fix
or delete (e.g. a peer relabelled after the delineation was compared with it). `main()` therefore runs every
problem again on the scans where a file changed, until nothing changes (at most 3 passes), so that a second run of
`fix_problems.py` changes neither the files nor the table (instructions: idempotent). Checked on the reviewed scans
and on all 408 delineations (2 runs, table, files and log identical) and by `tests/test_rerun.py`. Duration on the
whole data: ~16 min for a first run (pass 2 on 372 delineations: most scans have a far / stray voxel removed),
~6.5 min for a rerun.

| # | Problem (instructions) | Function | Rule and fix |
|---|---|---|---|
| 1 | More than 9 nuclei | `extra_nuclei` | Labels outside 1–9 still there after `swapped_labels`. **Outlier** (< 50 voxels, or every piece > 5 mm from the nuclei 1–9) → the label is set to 0 and the delineation goes on. **Real nucleus** → never removed; **renumbered** when its position is unambiguous (same nucleus on both sides, missing from the file; reviewer, step 4): `fixed: renumbered label 13 (302 vox) -> 7 (anatomy, both sides; 7 was missing)`; otherwise flag only with the suggested nucleus: `not fixed (real nucleus, check by hand): label 12 (1695 vox) suggested 8 (both sides)` |
| 2 | Fewer than 9 nuclei | `missing_nuclei` | Counted **in total**: nuclei 1–9 drawn + real extra labels. < 9 → the file is **deleted**: `deleted: missing 7 8 (7 nuclei)`, `deleted: empty mask`. ≥ 9 with some of 1–9 numbered differently → flag only (see `extra_nuclei`) |
| – (old list) | Left-right orientation | `lr_flip` | Not implemented (no case in the review). A mirrored-mask test was tried and removed: its only flag was a wrong scan |
| 3 | Stray points | `stray_points` | For each label and side (side of a piece = side of its centre), the largest piece is the block; another piece **> 3 mm** from it (viewer's "isolated") is stray, **unless** at least half of it lies where more than half of the others draw a nucleus (inside the thalamus: the reviewer rejected those) or it has ≥ 50 voxels within 5 mm (a nucleus cut by a gap). Fix: set to 0. `fixed: 12 voxels removed (label 3 L: 1 piece, 12 voxels)` |
| 6 | Incomplete delineation | `incomplete` | Flag only. (a) A nucleus drawn on **one side only** (< 10 voxels on a side). (b) **L3 drawn partially** (reviewer: its inferior part missing): with ≥ 2 others, per side, L3 covers < 65 % (and ≥ 20 %) of the others' majority L3, or its lowest slice is ≥ 3 slices above theirs; without, its lowest slice is ≥ 2 slices above those of L2 and L8 of the same delineation. (c) **L3 much too small**: a side smaller than half of the median of the others on that side (≥ 1 other), or of the typical L3 side (990 voxels) without others: works even when there are not enough raters (reviewer, step 4: C_001_1_1_2, 239 voxels). Only L3 is checked for partial drawing (reviewer's decision) |
| 4 | Swapped labels | `swapped_labels` | Consensus = majority of the others, also without those whose labels the **anatomy** puts in each other's place. With ≥ 2 such others: labels (also 10–13, 35…) assigned **one-to-one** to the consensus nuclei (best total Dice); a label assigned elsewhere with Dice ≥ 0.2 and better than its own has moved; relabelled when Dice > 0.5 (labels trading places together: mean ≥ 0.5, none < 0.3), otherwise flagged. With fewer: flagged when the anatomy says so. The anatomy **relabels by itself when it is clear** (same relabelling on both sides; reviewer, step 4): with fewer usable raters, or when the consensus points the same way but its Dice is too low / would merge labels (never against it); otherwise flag only with the suggested relabelling. A shifted delineation is not checked. Anatomy = typical position of each label relative to the centre of its side (`ANATOMY`, learnt from the 425 delineations; recompute with `flag_benchmark.py --anatomy`) |
| – (old list; reviewer) | Points far from the nuclei | `far_points` | The main structure grows from the largest piece of the whole mask on each side, taking every piece within 10 mm, again and again; the pieces left (> 10 mm from everything, the viewer's "outside the frame") are set to 0. Runs before `stray_points` |
| 7 | Rater stopped halfway | `stopped_halfway` | Not implemented (no case in the review; close to problem 4) |
| 5 | Missing frames | `missing_frames` | Flag only. Per label and side, an empty slice between drawn slices along x, y or z, both parts having **≥ 3 voxels** (reviewer: every gap with a 1-voxel part rejected; ≥ 3 voxels on any axis catches 27/29 confirmed gaps, 10/22 rejected also flagged). `flag only: 2 gaps (label 4 R: z 87; label 7 L: y 120-121)` |
| 8 | Shifted delineation / wrong scan | `shifted_scan` | Flag only, runs first. Whole mask vs the region where at least half of the others draw a nucleus: Dice < 0.3 (reviewer's shifted ones 0.01–0.29, the others ≥ 0.6). With a single other rater, both are flagged (which one is shifted cannot be told: subjects differ by up to 27 mm in the grid) |

**Blocking problems** (`BLOCKING`, read by `staple.py` through `still_flagged(row)`): `shifted_scan`, `swapped_labels`
(not fixed), `extra_nuclei` (real nucleus), `missing_nuclei` (numbered outside 1–9), `missing_frames`, `incomplete`.
A delineation with one of them still flagged (a current status in the `_fix` text, not only an earlier action) is
not clean and is left out of STAPLE.

---

## Staple and `staple.py`

| Instruction | Implementation |
|---|---|
| For each scan with three or more **clean** delineations | Only clean delineations count (instructions, 2026-11-30): a delineation on which a blocking problem is still flagged (`fix_problems.still_flagged`: shifted, swapped labels not fixed, real extra nuclei, missing frames, incomplete) is left out, and listed at the end of the report. With the new rules (whole data, temporary run `2026-11-30_2039_step3-final-all-scans`): 148 of the 395 delineations kept are not clean, **43 of the 110 scans** have ≥ 3 clean delineations (79 have ≥ 3 delineations; 54 if missing frames did not block, 65 if neither missing frames nor incomplete did). See "Things to worry about" 17 |
| Takes the clean delineations | Reads `DATA/DELINEATION_CLEAN/delineations.csv`, skipping rows whose file was deleted by `fix_problems.py` and the delineations that are not clean (above) |
| Applies STAPLE → reference delineations | Multi-label STAPLE (Warfield et al. 2004), in numpy. Estimates at the same time the most probable delineation and each rater's reliability, so an unreliable rater weighs less than in a majority vote |
| Saves them in `DATA/STAPLE` | `DATA/STAPLE/<scan>_staple.nii.gz`, e.g. `C_001_1_staple.nii.gz` (labels 0–9, same grid as the masks) |
| Report with statistics | `RESULTS/staple_report.md` (overview, agreement per nucleus, scans and masks with the least agreement), plus `staple_report_raters.csv` (per mask: Dice per nucleus, STAPLE sensitivity, volume) and `staple_report_scans.csv` (per scan: convergence, reference volumes, unanimous / uncertain voxels, weakest rater) |
| A line on the problems run or not when `staple.py` ran | First line of the report, read from the `<problem>_flag` / `_fix` columns of `delineations.csv`: for each problem, *not run* or *run* (*with no_changes*), the number flagged and how many are still flagged. E.g. `missing_frames: run, 94 flagged (94 still flagged); lr_flip: not run; …` |

How it is made fast and safe: voxels with exactly the same votes are grouped and computed once (identical
result, ~1 s for a 9-rater scan); scans run in parallel; each finished scan is saved immediately, and
`--resume` continues after an interruption.

Last run (real data, 2026-11-30, after the new `fix_problems.py`, clean delineations only): **43 scans, 157 masks**
(148 delineations left out, problems still flagged; 67 scans with fewer than 3 clean delineations); median mean
Dice 1–9 of a rater vs the reference **0.836** [0.799–0.878], whole-thalamus Dice 0.904; **0** masks with a mean
Dice < 0.5; every scan converged. Previous run (2026-11-29, every delineation kept): 84 scans, 361 masks, median
mean Dice 0.79, whole-thalamus 0.88, 10 masks < 0.5, 2 scans not converged.

---

## Things to worry about

1. **Wrong scans are in the clean data.** 16i's SUBC002–004_ses2 (now raters `16_2`) very likely delineate
   SUBG002–004_ses2. Since 2026-11-30 `shifted_scan` flags them (with C_001_2_1_1 and C_009_1_9_1, confirmed by the
   reviewer) and STAPLE leaves them out, but the files stay in `DELINEATION_CLEAN`: to move once confirmed.
2. **Solved (2026-11-30): deleting masks that could be saved.** `nuclei` is split: an extra label that is a real
   nucleus is flagged (with the nucleus its position suggests), not deleted; a file is deleted only when it has fewer
   than 9 nuclei **in total** (13 on the whole data). The real extra nuclei (6) wait for a correction by hand.
3. **3 scans did not converge in STAPLE** within 1000 iterations (C_009_1, C_017_1, C_025_2; mean Dice 0.51–0.71).
   Their reference is less reliable; see `converged` in `staple_report_scans.csv`. (A minimum of 2 raters was
   tried and dropped: with 2 raters STAPLE cannot tell which one is more reliable and never converges.)
4. **The label ↔ nucleus mapping is not confirmed.** Everything works by label number; the nucleus names
   (label 1 = LGN… 9 = CM, from `colors.md`) are an assumption, contradicted at least once (SUBC049, rater 7a).
5. **Manual corrections rely on what the team said.** `NAME_FIXES` (e.g. every 6j file is ses1) cannot be
   checked without the assignment spreadsheet, which is not on every machine.
6. **The duplicate rule relies on file dates.** "Keep the most recently modified" assumes the modification dates
   survived the Drive download; it gives the right answer on the two current cases (the newer file is complete).
   It already gives different results on different machines: on one local copy (2026-11-23) rater 15a's
   SUBG009_ses1 `.nii` / `.nii.gz` pair was not treated as a duplicate the same way, and `nuclei` then flagged
   **25** delineations instead of 23. Everyone should work from the same download, or the rule should not depend on dates.
7. **Solved (2026-11-29): deleted delineations and fixes can now be checked by eye.** `fix_problems.py` keeps a copy
   of each file before its first fix (`DATA/DELINEATION_BEFORE_FIX`) and `delineations.csv` has a `raw_filepath`
   column. The main viewer still only lists deleted files; the **before / after page**
   (`RESULTS/viewer/before_after.html`) draws them, and every other fixed file, before and after. Limits:
   - it shows the result of **all** the fixes of a file together, not each fix on its own (a file fixed by
     `swapped_labels` then `stray_points` shows both changes at once; the fix texts say which did what);
   - the copy is the state of `build_clean_data.py`, not the raw file (`raw_filepath` is there for traceability only);
   - `DATA/DELINEATION_BEFORE_FIX` holds ~200 extra files (one per fixed file) and is emptied by `build_clean_data.py`:
     a later `fix_problems.py` without `build_clean_data.py` keeps the older copies, which is what is wanted.
8. **Generated data must be rebuilt after a code change**, in order: `build_clean_data.py`, `fix_problems.py`,
   `staple.py`, `build_viewer.py`. Rerunning `build_clean_data.py` alone brings back the deleted files. The viewer's
   STAPLE layer is only as recent as the last `staple.py` run.
9. **Fixed (2026-11-28): rerunning a fixing problem used to erase the record of what it fixed** (a second run of
   `stray_points` / `swapped_labels` found nothing left and rewrote `False` / empty). Now `merge_history` keeps every
   earlier action in the `_fix` cell (`fixed: …`, `deleted: …`, joined by ` | `), followed by the current status if
   the problem remains (`not fixed (…): …`, replaced on each run). Consequence: `_flag` now means "the problem was
   found, and fixed or still there", not "still there". Every action is also appended to
   `RESULTS/fix_problems_log.csv` (time, problem, index, delineation, fix), reset by `build_clean_data.py`.
   Checked by `python ANALYSIS/tests/test_rerun.py` (synthetic scan: 2nd run leaves the CSV, the files and the log
   byte-identical) and on a full copy of the real data (see decision history).
10. **Stray points (history; rule changed on 2026-11-30, see the problem table: 3 mm, unless inside the thalamus
   drawn by the others or a large piece within 5 mm).** Before: pieces 2–5 mm away kept on purpose. A 2 mm margin was tried first: it removed real parts of
   nuclei, e.g. pieces of 50–100 voxels 3 mm below the nucleus on both sides (C_001_2 rater 7_2, G_008_1 rater 14_6),
   i.e. a nucleus cut by 1–2 empty slices. These gaps are problem 8 (missing frames). Margins and their effect:
   2 mm → 246 files / 4,688 voxels, 3 mm → 175 / 3,107, 5 mm → 152 / 2,621, 7 mm → 144 / 2,536 (before problem 1).
   Beyond 5 mm the removed pieces are 7–70 mm away and mostly 1–2 voxels. A nucleus drawn on one side only would keep
   its 2nd largest piece even if it is stray (rule "2 largest pieces", chosen over a minimum size).
12. **`missing_frames` (history; since 2026-11-30 the minimum is 3 voxels, the reviewer's choice: every gap with a
   1-voxel part was rejected, ≥ 3 voxels catches 27/29 confirmed gaps but also flags 10/22 rejected ones).** Before:
   the 20-voxel minimum made it mean "forgotten slice". The first version flagged any
   empty slice between drawn parts: 138 of 385 files. Most were specks of 1–3 voxels lying 1–2 slices beyond the edge
   of a nucleus (inside the 5 mm margin of `stray_points`, so not removed by it). Smaller part around the gap ≥ 1 voxel:
   138 files, ≥ 5: 70, ≥ 10: 42, **≥ 20: 25** (chosen), ≥ 50: 19, ≥ 100: 6. A forgotten slice at the very tip of a
   nucleus (fewer than 20 voxels beyond it) is not flagged; those specks are neither flagged here nor removed by
   problem 3.
13. **`missing_frames` depends a little on `stray_points` having run first.** Run on data where problem 3 was not fixed
   (alone, or with `--no-changes`), it flags 43 files instead of 25 (stray blocks of ≥ 20 voxels count as a part). In
   `main()` `stray_points` runs first. It only flags: the gaps stay in the data and in STAPLE (no fix in the instructions).
14. **A gap is counted per label and side, along an axis.** A slice is "empty" only if the whole nucleus (one side) has
   no voxel in it, so a hole inside a slice or a nucleus partly missing from one slice is not detected. A piece whose
   centre is on the wrong side of the left-right centre (very asymmetric masks) would be compared with the other
   nucleus and could hide or create a gap along x.
15. **The manual review (2026-11-23/25) was made on the pre-fix data**, before `swapped_labels` and `stray_points`
   existed. Its flags must be compared with the `build_clean_data.py` state (`DATA/DELINEATION_BEFORE_FIX` + unchanged
   files), not with the current `DELINEATION_CLEAN`. Compared with it, today's algorithms miss most confirmed gaps
   (`missing_frames` 3/29), every incomplete L3 (inferior Pulvinar not drawn), the shifted 16_2 and 5 of 11 swaps.
   Numbers and plan: `ANALYSIS/docs/flagging_improvement_plan.md`.
16. **Solved (2026-11-30): `nuclei` deleted delineations whose extra labels are real nuclei** (18 of the 20 extra
   labels). See 2.
17. **STAPLE now covers far fewer scans.** With the reviewer's rule (STAPLE only from ≥ 3 clean delineations), only
   43 of the 110 scans keep a reference (79 before): 94 delineations are left out for missing frames (flag only, the
   rule flags 10/22 gaps the reviewer rejected), 70 for incomplete, 40 for swapped labels not fixed. They come back
   once corrected by hand and `fix_problems.py` rerun. Without missing frames as a blocking problem: 54 scans;
   without missing frames and incomplete: 65. Asked to the reviewer.
18. **The rules are learnt from 120 delineations seen by one reviewer** (34 scans, C only). On the other scans they
   flag: 70 incomplete (L3 partial or one side; the coverage threshold is close to normal variation), 22 swaps from anatomy alone (scans
   with < 3 usable raters), 94 delineations with gaps. Step 4 of the plan (a sample reviewed in the viewer) checks
   them. `ANATOMY` (typical positions) is learnt from the data itself: if a group systematically swaps 7 and 9, the
   template still follows the majority, but it should be relearnt (`flag_benchmark.py --anatomy`) after big changes.
19. **L3 is "yellow" in the viewer, not necessarily the Pulvinar.** The positions learnt for `ANATOMY` (label 4 is
   the largest and most posterior) suggest that the label ↔ nucleus names of `colors.md` may not match (see 4). The
   rules only use label numbers.
11. **Old files left in `RESULTS/`**: `01_inventory.csv`, `02_easy_clean.csv` (from deleted scripts, with local changes)
   and `02_new_delineations.csv`, `02_new_subjects.csv` (from the old `02_new_clean.py`). Nothing reads them; they
   could not be deleted automatically and are left for you to remove.

## Suggested changes to `analysis_instructions.md`
- (2026-12-01, reviewer's decisions) 4) Swapped labels: "Scans with fewer than 3 raters are only flagged" → "When
  the positions of the labels (anatomy) give the same relabelling on both sides, the delineation is relabelled, with
  fewer than 3 usable raters or when the consensus agrees but is too weak; otherwise only flagged."
- (2026-12-01) 1) More than 9 nuclei: "If it is a real nucleus, it is only flagged" → "If it is a real nucleus whose
  position gives the same missing nucleus on both sides, it is renumbered; otherwise flagged with a suggestion."
- (2026-12-01) Missing frames, incomplete and shifted delineations stay flag only (reviewer): no automatic fill or
  shift, nothing is drawn that the rater did not draw.
- (2026-11-30) 5) Missing frame: "A gap counts only if the other raters draw that nucleus on the empty slice" →
  "A gap counts when both parts around it have at least 3 voxels, along any axis (flag only)" (the peer rule did not
  match the reviewer's decisions).
- (2026-11-30) 8) Shifted: "overlaps the other raters poorly on every nucleus" → "the whole mask overlaps the region
  drawn by at least half of the other raters with a Dice below 0.3 (with only 2 raters, both are flagged)".
- (2026-11-30) Add `far_points` (pieces > 10 mm from the thalamus, removed) to the problems list, or merge it with 3).
- The "Problems" list of "Further problems" and the "Definition précise des problèmes" section are still in French.
- Decide what to do with known wrong scans (16i SUBC002–004_ses2).
- Problems 3 / 6 and 4 / 7 overlap (stray points vs points far from the nuclei; incomplete vs stopped halfway):
  they could be merged, or their difference made explicit.
- Problem 5 (swapped labels) should probably run before problem 1, so that relabelled masks are not deleted.
- The numbering of the problems differs between the instructions (4 swapped labels, 5 colours, 6 missing frame, then
  unnumbered items) and `fix_problems.py` (8 functions in the old order: `missing_frames` is 8, `swapped_labels` 5,
  `lr_flip` 2, `incomplete` 4…). The code was not renumbered (not requested); the instructions could number every
  problem and the code follow them.
- Problem 6 text: define whether gaps should be fixed (filled from the neighbouring slices?) or only flagged, and
  whether a longer run of empty slices counts (implemented: any length, reported with its length), and the minimum
  size of the parts around a gap (implemented: 20 voxels, `MIN_PART_VOXELS`).
- Make the before / after copies an instruction (they are an addition for now), e.g. in "Further problems":
  "Before a fix changes or deletes a delineation, its file is copied to `DATA/DELINEATION_BEFORE_FIX`, so that every
  fix can be checked before / after in the viewer." Same for the `raw_filepath` column of the dataframe.

- `nuclei` split (2026-11-30 request): "more than 9" and "fewer than 9" become two problems; > 9: outlier labels are
  removed and the delineation stays in the pipeline; < 9 (after relabelling): deleted with the missing nuclei listed.
  Full proposed wording: `flagging_improvement_plan.md`, section 3 (also incomplete, shifted, missing frame rules).

## Decision history

- 2026-11-15 — The left-right flip test (mirroring a mask that matches the other raters better mirrored) was
  removed: the only file it flagged was a probable wrong scan.
- 2026-11-15 — `subjects.csv` (one row per C|G ID) was removed: nothing used it and it can be derived from
  `delineations.csv`.
- 2026-11-15 — `build_clean_data.py` made 15× faster (~105 s → ~7 s): MRI test only on float files, duplicate
  fingerprint only for files that have a duplicate, raw files read in parallel. Output identical.
- 2026-11-15 — `fix_problems.py` created (architecture of "Further problems"): 9 problem functions, problem 1
  (`nuclei`) implemented from the former `checks.test_labels`; `checks.py` deleted. Fix for problem 1: the file
  is deleted and its row kept; `staple.py` and the viewer skip deleted files.
- 2026-11-15 — `report.csv` renamed `build_clean_data_report.csv`, so its name says which script wrote it.
- 2026-11-15 — `03_staple.py` renamed `staple.py` and updated to the new instructions: scans with 2 or more
  raters (was 3), and a report line on the `fix_problems.py` problems run or not.
- 2026-11-15 — STAPLE back to 3 raters minimum (instructions updated). Every report is named after the script that
  writes it + `_report` and saved in `RESULTS/`: `build_clean_data_report.csv` (moved from `DATA/DELINEATION_CLEAN`),
  `staple_report.md`, `staple_report_raters.csv`, `staple_report_scans.csv` (were `03_staple_*`).
- 2026-11-15 — `explore_delineations.ipynb` added (data summary charts); `matplotlib==3.11.2` added to `requirements.txt`.
- 2026-11-23 — Viewer (branch `dataviz2`) based only on the clean data: one page per scan (no subject / session
  selectors, no Clean / Excluded filter); raw files and `build_clean_data_report.csv` no longer read; each delineation
  shows its `<problem>_flag` / `_fix` columns (problems without columns = *not run*, list taken from
  `fix_problems.PROBLEMS`); files deleted by `fix_problems.py` listed in red with the reason (not drawable); STAPLE
  reference added as an extra layer when `DATA/STAPLE/<scan>_staple.nii.gz` exists. Notes are now keyed by the clean
  file path and exported as `scan, group, rater, file, problems_flagged, note, date`.
- 2026-11-23 — Viewer: manual review. For each delineation, the automatic errors (`fix_problems.py` flags + viewer checks,
  grouped per type / label / side) can be confirmed or rejected with a comment, errors can be added by hand (type from
  the problems of `analysis_instructions.md`, label, side, cursor position, comment) and the delineation ticked
  *reviewed*. Export as `review_viewer_<date>.xlsx` (sheets `Delineations` and `Errors`), replacing the notes CSV.
  Stored in the browser only. The manual flags are not read back by the pipeline yet: they are meant to decide which
  problem functions to implement and to check them.
- 2026-11-25 — Problem 3 `stray_points` implemented (instruction: a voxel not adjacent, with some margin, to the main
  structure is deleted). Main structure = the 2 largest connected pieces of each label (the largest alone would
  delete a hemisphere: 2,868 label masks have exactly 2 pieces, left and right). Margin 5 mm instead of 2 mm (see
  "Things to worry about" 10). Work done in the box around the delineation (~0.4 s per file instead of ~2 s).
- 2026-11-25 — `run_problem` fix: with pandas 3, a `_flag` column read back from the CSV with empty cells (rows of
  deleted files) is typed `str` and refused booleans, so a second run of any problem after `nuclei` crashed. The
  columns are now converted to `object` before writing.
- 2026-11-28 — Team delineations added: `build_clean_data.py` reads `DATA/completed_personal_delineation/` as
  raters of group 99 (fixed numbers per first name), treated like the other raters. Not in the instructions yet
  (text proposed to the user). `DATA/DELINEATION_CLEAN` must be rebuilt for them to appear (not done:
  the rebuild resets the `fix_problems.py` columns).
- 2026-11-28 — Fix history kept on reruns (`merge_history` + `RESULTS/fix_problems_log.csv`, `tests/test_rerun.py`).
  Checked on a full copy of the real data (425 delineations incl. team, current order nuclei → stray → swapped):
  1st run 28 deleted, 146 stray fixes, 38 relabelled (212 log rows); 2nd run: every action kept, no new log row,
  no file rewritten. One status cell still changed: `C_048_2_14_1` swapped_labels went from
  `not fixed (Dice too low…): 7->8 (0.43)` to empty, because a peer of that scan was relabelled after it in the
  1st run. This is the order dependence of `swapped_labels` (consensus built from peers fixed earlier in the
  same pass), not a history loss; to fix with the swapped_labels improvements (consensus from a snapshot).
- 2026-11-29 — Run order: `swapped_labels` now runs FIRST (before `nuclei`), as the instructions say ("runs before
  problems 1–2"): a file whose nuclei are only numbered differently (e.g. `C_032_1_5_4`, 9 drawn as 35) is relabelled
  instead of deleted. Side effect to keep in mind: the consensus of the other raters now also includes the files
  `nuclei` deletes afterwards (empty or very incomplete masks); they vote "background" and can only weaken it.
  Effect on a full copy (425 delineations, rebuilt from raw): 46 relabelled, **24 deleted instead of 28**; saved:
  `C_009_1_99_4` (10 → 8), `C_029_2_11_1`, `C_032_1_5_4` (35 → 9), `C_047_2_14_2`.
- 2026-11-29 — `staple.py --resume` no longer keeps stale references: a scan is kept only if its reference exists,
  was computed from the same raters as now and is newer than each of their files; every other file of `DATA/STAPLE`
  is removed (old names like `SUBC001_ses02_staple.nii.gz`, scans no longer eligible, outdated references, interrupted
  writes). Checked on a full copy: planted old-name + `.part` files and a touched delineation of C_001_2 → 3 files
  removed, only C_001_2 recomputed; a 2nd `--resume` computes nothing. A normal run (without `--resume`) already
  emptied `DATA/STAPLE`: the 36 old-name files in the real `DATA/STAPLE` only mean that `staple.py` was not rerun
  on the real data since the renaming.
- 2026-11-29 — Before / after checks of the fixes (branch `before-after-viewer`): `fix_problems.py` copies each file
  to `DATA/DELINEATION_BEFORE_FIX` before its first change or deletion (never overwritten, emptied by
  `build_clean_data.py`); `build_clean_data.py` adds a `raw_filepath` column; new page
  `RESULTS/viewer/before_after.html` (`viewer/build_before_after.py`, also run by `build_viewer.py`, ~1 min 30 on
  Windows). Viewing only for now (no verdict / export). `tests/test_rerun.py` also checks the copies (3 made,
  identical to the originals, not rewritten by a 2nd run). Real data rebuilt (`build_clean_data.py` then
  `fix_problems.py`, ~10 min on Windows): **196 fixed files = 196 copies**, exactly the delineations of
  `RESULTS/fix_problems_log.csv`; 24 of them deleted (one of them, `C_027_2_11_3`, an empty mask).
- 2026-11-29 — Before / after page: the views showed the whole box around before + after, so one stray voxel far
  from the thalamus (e.g. `C_001_1_1_2`, y = 212) made the drawing tiny. Each view now shows a window of 120 / zoom
  voxels around the cursor (ITK-SNAP-like), fitted to the panel width and recentred when the cursor leaves it;
  **Centre (C)** button: cursor on the left thalamus (as in `index.html`).
- 2026-11-30 — `delineations.csv` also copied to `RESULTS/CLEAN_DELINEATION/` (by `build_clean_data.py` and every
  table save of `fix_problems.py`), so the table is versioned (`DATA/` is git-ignored).
- 2026-11-30 — Manual review analysed against the algorithms (non-STAPLE delineations only); plan written in
  `ANALYSIS/docs/flagging_improvement_plan.md` (no code changed yet).
- 2026-11-30 — `analysis_instructions.md` edited at the user's request (normally never edited by an AI): `nuclei`
  split (> 9: outliers removed, real extra nuclei flagged with a suggestion; < 9 counted in total: deleted with the
  missing nuclei listed), incomplete and shifted defined (flag only), missing frames need the other raters to draw
  the nucleus on the empty slice, STAPLE only from ≥ 3 clean delineations. The former "6) TO IMPLEMENT" (missing
  frames) is now numbered 5), as in the problem list. Code not changed yet (`flagging_improvement_plan.md`).
- 2026-11-30 — Step 1 of the flagging plan: `ANALYSIS/flag_benchmark.py`. Checked first that the reviewed state can be
  rebuilt: the 120 delineations visible at review time are identical (voxel count and labels) to the viewer data of
  2026-11-23 when read from `DATA/DELINEATION_BEFORE_FIX` (copy) or `DATA/DELINEATION_CLEAN`; the other 9 were already
  deleted by `nuclei` (reviewer's decisions on them made without seeing the file: counted as "not seen"). The 34
  reviewed scans were reviewed completely (129 delineations). Baseline run (`RESULTS/flag_benchmark/*_baseline`):
  far 27/27, swapped 9/10, stray 59/67 (3 rejected flagged), gap 3/29, incomplete 0/11, shifted 0/2, nuclei: the
  4 rejected deletions are deleted.
- 2026-11-30 — Step 2 of the flagging plan (learn the reviewer's criteria): `ANALYSIS/flag_images.py` draws every
  decision; rules learnt and the reviewer's answers to the disagreements in `flagging_improvement_plan.md` (sections
  4 and 7). Main findings: incomplete L3 = inferior part not drawn; swaps recognised by the position of the labels
  (anatomy) even without other raters; shifted = whole mask overlapping the others with Dice < 0.3; rejected
  fragments lie inside the thalamus; gaps: no measure separates the decisions, rule chosen by the reviewer
  (≥ 3 voxels, any axis). The benchmark now also reads the reviewer's answers (re-typed and implied items).
- 2026-11-30 — Step 3 of the flagging plan: the problems of `fix_problems.py` rewritten from the learnt rules
  (problem table above): `shifted_scan`, `extra_nuclei` / `missing_nuclei` (split of `nuclei`), `far_points`,
  `incomplete` new; `swapped_labels` (one-to-one matching, anatomy, consensus without shifted / swapped / deleted
  raters), `stray_points` (3 mm + inside-the-thalamus rule), `missing_frames` (3 voxels) changed; `main()` runs
  extra passes on the scans where a file changed (idempotence, found by a review agent: 3 rows changed on a 2nd run
  of the whole data before). `staple.py` uses only clean delineations (`still_flagged`). Benchmark on the reviewed
  scans: far 27/27, gap 27/29 (8/22 rejected flagged), incomplete 11/11, shifted 4/4, stray 64/67 (4/7 rejected
  flagged), swapped 15/15, deletions: only the empty mask; 71/78 confirmed abnormal volumes explained by a flag.
- 2026-11-30 — Real data rebuilt with the new rules (`build_clean_data.py` → `fix_problems.py` (14 min, 2 passes) →
  `staple.py` → `build_viewer.py`), for step 4 of the plan (review of the new flags in the viewer). The table of
  `DATA/DELINEATION_CLEAN` is identical, cell by cell, to the temporary run `2026-11-30_2039_step3-final-all-scans`
  (13 deletions, 201 copies in `DATA/DELINEATION_BEFORE_FIX`); the benchmark still rebuilds the reviewed state
  (run `2026-11-30_2158_after-data-run`: same scores). STAPLE: 43 references (was 84), see above.
- 2026-11-30 — Step 4, first feedback of the reviewer: C_001_1_1_2 has an L3 far too small (left 239 voxels vs ~1,000)
  but was not flagged (only 1 other rater, and the rule without others only looked at the lowest slice). `incomplete`
  now also flags an L3 side smaller than half of the others' median (or of the typical 990 voxels without others),
  and a coverage below 20 % is skipped only when the delineation is flagged shifted. Benchmark unchanged on the
  review (run `step4-l3-size`), whole data 70 → 74 delineations flagged incomplete.
- 2026-12-01 — Automatic fixes for the flags that need no manual step (reviewer's decisions): `swapped_labels`
  relabels from a clear anatomy (same on both sides), with fewer usable raters or when the consensus agrees but is too
  weak; `extra_nuclei` renumbers a real extra nucleus when its position is unambiguous. Missing frames, incomplete
  and shifted stay flag only. Benchmark unchanged on the review (`step4-auto-fixes`); newly fixed among the reviewed
  delineations: the reviewer's swaps C_015_2_9_4, C_017_1_3_1, C_021_1_3_1, C_023_2_10_2, C_027_2_11_5, and the
  anatomy swaps C_001_1_1_3, C_003_1_1_3, C_011_2_9_4.
  Real data rebuilt with these fixes (2026-12-01; 2nd run of `fix_problems.py`: table identical): swaps relabelled
  86 (55 by the consensus, 31 by a clear anatomy, 17 of them with the consensus agreeing), 8 still flag only; real
  extra nuclei renumbered 3, 6 still flagged; 13 deleted. STAPLE: **45** references (was 43), 132 delineations left
  out (was 148).
- 2026-12-01 — `ANALYSIS/flagging_report.py` → `RESULTS/flagging_report.pdf` (11 pages): how each problem is flagged and
  corrected, with numbers and before / after pictures of real cases, for the team that checks the final delineations.
- 2026-12-03 — Team delineations back in the data (17 files in `DATA/Completed Delineations`, read through a link
  `DATA/completed_personal_delineation` → that folder): pipeline rerun on the whole data, 425 delineations (110 scans,
  83 raters), 15 deleted, 276 clean; STAPLE **53** references (191 masks, median Dice 0.837, none below 0.5, all
  converged). Benchmark on the review unchanged (run `with-team-delineations`).
