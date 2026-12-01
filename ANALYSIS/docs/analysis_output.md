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
| `fix_problems.py` | Further problems: one function per problem, flags each delineation and fixes it in place (~3 min, mostly `stray_points`) |
| `tests/test_rerun.py` | Checks on a synthetic scan (temporary folder, never `DATA/`) that a 2nd run of `fix_problems.py` changes nothing and keeps the fix history (~5 s) |
| `viewer/` | Web page comparing the raters of a scan with each other and with the STAPLE reference, showing the `fix_problems.py` flags; a **before / after page** showing what `fix_problems.py` changed in each file; a CSV reader (`docs/viewer.md`) |
| `delineation_explorer/` | Web page to open any delineation files (`delineation_explorer/delineation_explorer.md`) |
| `flag_benchmark.py` | Scores the flagging of `fix_problems.py` against the manual review (`RESULTS/error_report/`): runs `fix_problems.py` on the files as reviewed, in a temporary folder (never `DATA/`), writes `RESULTS/flag_benchmark/<run>/report.md` + `history.csv` (~40 s) |
| `flag_images.py` | Contact sheets of the reviewer's decisions (files as reviewed): the rater's nucleus over the frequency of that nucleus among the other raters, one PNG per error type and decision in `RESULTS/flag_benchmark/<run>/images/` (~2 min) |
| `docs/flagging_improvement_plan.md` | Plan (and diagnostic numbers) to improve the automatic flagging from the manual review in `RESULTS/error_report/` |

Run order:

```
pip install -r requirements.txt                 # once
python ANALYSIS/build_clean_data.py             # DATA/DELINEATION_CLEAN + delineations.csv (copy in RESULTS/CLEAN_DELINEATION), RESULTS/build_clean_data_report.csv
python ANALYSIS/fix_problems.py                 # flag + fix the further problems (--no-changes: flag only)
python ANALYSIS/staple.py                       # STAPLE references, 4 scans in parallel (--workers N, --resume)
python ANALYSIS/viewer/build_viewer.py          # then open RESULTS/viewer/index.html (also builds before_after.html)
python ANALYSIS/flag_benchmark.py --name <label> # scores of the flagging against the manual review (RESULTS/flag_benchmark/)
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
| One function per problem in `fix_problems.py` | 9 functions, one per listed problem, all `problem(d, no_changes=False) -> (flag, fix)` |
| Iterates over all the delineations in `delineations.csv` | `run_problem(name, table)` calls the function on every row (skipping files already deleted by an earlier fix) |
| Adds `<problem>_flag` and `<problem>_fix` columns | e.g. `nuclei_flag` (True / False) and `nuclei_fix` (standardised text: `deleted: missing 9`, or `not fixed (no_changes): missing 9`; empty if nothing to do) |
| Unless `no_changes=True`, fixes the delineation IN PLACE | `d.save(voxels)` rewrites the file (same grid, header, type; written then renamed), `d.delete()` removes it. Not in the instructions: before the **first** change or deletion of a file, both copy it to `DATA/DELINEATION_BEFORE_FIX/<scan>/<same name>` (`keep_original`). A copy is never overwritten (a rerun or a 2nd fix keeps the state of `build_clean_data.py`); `build_clean_data.py` empties the folder. Used by the viewer's before / after page to check the fixes |
| Saving the CSV and the files at the same time | The table is saved right after every file a fix changes, and at the end of each problem |
| All problem functions are idempotent | Running a problem twice gives the same result as once, files **and** table: the functions find nothing new on fixed files, and `run_problem` keeps what earlier runs recorded (`merge_history`, see "Things to worry about" 9). Test: `python ANALYSIS/tests/test_rerun.py`. New problems must keep this property, e.g. a fix must not apply again to an already fixed file |
| Problem functions can call helpers | They use `helpers.py` (`load`, `get_labels`…); `d.peers()` gives the other raters of the same scan |
| A main function runs every other function | `main()` runs every problem; problems not implemented yet are reported and skipped |
| Every function can run on a single delineation | `--delineation C_001_1_3_2` (name or index); in Python, `run_problem(name, table, [index])` or `problem(Delineation(table, index))` |

```
python ANALYSIS/fix_problems.py                              # every implemented problem, fixing
python ANALYSIS/fix_problems.py --no-changes                 # only flag
python ANALYSIS/fix_problems.py --problem nuclei             # one problem
python ANALYSIS/fix_problems.py --delineation C_001_1_3_2    # one delineation
```

`build_clean_data.py` rebuilds `DELINEATION_CLEAN` from scratch, which restores deleted files and removes
the problem columns: rerun `fix_problems.py` after it.

### Problems

| # | Problem (instructions) | Function | Status |
|---|---|---|---|
| 1 | Do not keep files with more or fewer nuclei | `nuclei` | **Done.** Flags a mask whose labels are not exactly 1–9 (missing, extra, empty). Fix: the file is **deleted**, its row stays with the reason. On the current data: **23 delineations** (e.g. `missing 9`, `extra 10`, `missing 7; extra 12 13`); 385 remain. **Planned:** split into `extra_nuclei` (outliers removed, real nuclei left to `swapped_labels`) and `missing_nuclei` (deleted, missing nuclei listed), see `flagging_improvement_plan.md` |
| 2 | Check the left-right orientation | `lr_flip` | Not implemented. Header orientation is already handled by `build_clean_data.py`. A test that mirrored masks matching the other raters better was tried and removed: the only file it flagged (16i SUBC002_ses2) looks like a wrong scan |
| 3 | Stray points | `stray_points` | **Done.** For each label, the connected pieces (26-connectivity) are found; the **2 largest** are the main structure (each nucleus is drawn in both hemispheres, so one piece per side). Any other piece farther than **5 mm** (`STRAY_MARGIN_MM`) from them is stray. Fix: the stray voxels are **set to 0**, the file is rewritten in place. Fix text: `fixed: 231 voxels removed (label 4: 3 pieces, 231 voxels)`. On the current data (after problem 1): **143 of 383 delineations**, 2,493 voxels removed in total (median 3 per file, max 822 on `C_003_2_16_2`, a probable wrong scan). Idempotent (checked: 143 flagged, then 0). ~2 min 40 s |
| 4 | Incomplete delineation | `incomplete` | Not implemented. The viewer flags abnormal volumes (< 50 % or > 200 % of the median) |
| 5 | Swapped labels | `swapped_labels` | **Done (Pia, 2026-11-25), runs first.** Each label (also 10–13, 35…) is matched to the nucleus of the majority vote of the other raters of the scan that it overlaps most; relabelled when the Dice is > 0.5 (or, for labels that trade places, mean ≥ 0.5 and none < 0.3), otherwise flagged; scans with < 3 raters only flagged. Mix-ups concern nuclei 7, 8, 9 almost only. Known weaknesses (per-label matching → refused merges, consensus from unfixed peers, order dependence, thresholds beyond the instructions), not improved yet |
| 6 | Points placed far from the nuclei by mistake | `far_points` | Not implemented. Close to problem 3 |
| 7 | Rater stopped halfway | `stopped_halfway` | Not implemented. Close to problem 4 |
| 8 | Missing frames (instructions: problem 6) | `missing_frames` | **Done (flag only).** The delineation is read as 2D slices along each of the 3 axes (x = sagittal, y = coronal, z = axial). For each label and each side (left / right nucleus, side of a piece = side of its centre relative to the left-right centre of the delineation, as in the viewer), an empty slice with drawn slices before and after it is a missing frame, **if the parts before and after the gap both have at least 20 voxels** (`MIN_PART_VOXELS`: a nucleus cut in two by a forgotten slice, not a speck next to it); consecutive empty slices are reported as one gap. **No fix** (the instructions define none): no file is changed, whatever `no_changes`. Fix text lists the spots in voxel coordinates: `flag only: 2 gaps (label 4 R: z 87; label 7 L: y 120-121)`. On the current data, after problems 1 and 3 (simulated in memory, real data not modified): **25 of 385 delineations**, 37 gaps (1 slice: 30, 2 slices: 7; axis z: 29, y: 6, x: 2), almost all on label 3 and concentrated on a few raters (7_2: 12 gaps, 14_6: 10, 4_4: 5, 16_2: 4), consistent with a drawing habit. Without the 20-voxel minimum: 138 files, 283 gaps, half of them with ≤ 3 voxels on one side (rejected, see "Things to worry about" 12). Idempotent (flag only). ~0.2 s per file |
| 9 | Shifted delineation / wrong scan | `shifted_scan` | Not implemented. Known suspects: 16i SUBC002–004_ses2 (look like SUBG002–004_ses2), headers with a different origin (6j, 9b, 10j, 7c) |

The detection parameters of the old instructions (distance to the main block, piece size, number of pieces; centre vs median, mean Dice) are not used yet, except the distance (5 mm margin of `stray_points`).

---

## Staple and `staple.py`

| Instruction | Implementation |
|---|---|
| For each scan with three or more delineations | 83 of the 110 scans before `fix_problems.py`, 78 after it (problem 1 leaves 5 more scans with fewer than 3 raters) |
| Takes the clean delineations | Reads `DATA/DELINEATION_CLEAN/delineations.csv`, skipping rows whose file was deleted by `fix_problems.py` |
| Applies STAPLE → reference delineations | Multi-label STAPLE (Warfield et al. 2004), in numpy. Estimates at the same time the most probable delineation and each rater's reliability, so an unreliable rater weighs less than in a majority vote |
| Saves them in `DATA/STAPLE` | `DATA/STAPLE/<scan>_staple.nii.gz`, e.g. `C_001_1_staple.nii.gz` (labels 0–9, same grid as the masks) |
| Report with statistics | `RESULTS/staple_report.md` (overview, agreement per nucleus, scans and masks with the least agreement), plus `staple_report_raters.csv` (per mask: Dice per nucleus, STAPLE sensitivity, volume) and `staple_report_scans.csv` (per scan: convergence, reference volumes, unanimous / uncertain voxels, weakest rater) |
| A line on the problems run or not when `staple.py` ran | First line of the report, read from the `<problem>_flag` / `_fix` columns of `delineations.csv`: for each of the 9 problems, *not run*, *flagged only (no_changes)* or *fixed*, with the number flagged. E.g. `nuclei: fixed, 23 flagged; lr_flip: not run; …` |

How it is made fast and safe: voxels with exactly the same votes are grouped and computed once (identical
result, ~1 s for a 9-rater scan); scans run in parallel; each finished scan is saved immediately, and
`--resume` continues after an interruption.

Last run (real data, 2026-11-29, after `fix_problems.py` with swapped_labels → nuclei → stray_points, team
delineations included): 84 scans, 361 masks; median mean Dice 1–9 of a rater vs the reference 0.79 (was 0.77
before relabelling), whole-thalamus Dice 0.88; 10 masks with a mean Dice < 0.5 (was 14); 2 scans did not converge
(was 3).

---

## Things to worry about

1. **Wrong scans are in the clean data.** 16i's SUBC002–004_ses2 (now raters `16_2`) very likely delineate
   SUBG002–004_ses2. They are copied into `DELINEATION_CLEAN` and used by STAPLE (16i on C_002_2: mean Dice 0.17).
   STAPLE gives them little weight, but they should be moved or excluded once confirmed.
2. **Problem 1 deletes masks that could be saved.** Of the 23 deleted delineations, many only have nuclei 7–9
   renumbered (labels 10–13, 35): a relabelling (problem 5) would keep them. Swapped labels that still use 1–9
   are not detected at all and remain in STAPLE, where they count as disagreements.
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
10. **Stray points: pieces 2–5 mm away are kept on purpose.** A 2 mm margin was tried first: it removed real parts of
   nuclei, e.g. pieces of 50–100 voxels 3 mm below the nucleus on both sides (C_001_2 rater 7_2, G_008_1 rater 14_6),
   i.e. a nucleus cut by 1–2 empty slices. These gaps are problem 8 (missing frames). Margins and their effect:
   2 mm → 246 files / 4,688 voxels, 3 mm → 175 / 3,107, 5 mm → 152 / 2,621, 7 mm → 144 / 2,536 (before problem 1).
   Beyond 5 mm the removed pieces are 7–70 mm away and mostly 1–2 voxels. A nucleus drawn on one side only would keep
   its 2nd largest piece even if it is stray (rule "2 largest pieces", chosen over a minimum size).
12. **`missing_frames`: the 20-voxel minimum is what makes it mean "forgotten slice".** The first version flagged any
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
16. **`nuclei` deletes delineations whose extra labels are real nuclei.** 18 of the 20 extra labels are full
   bilateral nuclei with a wrong number (usually replacing a missing one); only 2 are specks. Planned split, see 15.
11. **Old files left in `RESULTS/`**: `01_inventory.csv`, `02_easy_clean.csv` (from deleted scripts, with local changes)
   and `02_new_delineations.csv`, `02_new_subjects.csv` (from the old `02_new_clean.py`). Nothing reads them; they
   could not be deleted automatically and are left for you to remove.

## Suggested changes to `analysis_instructions.md`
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
