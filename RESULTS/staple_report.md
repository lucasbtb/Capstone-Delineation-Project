# STAPLE: reference delineations

Scans of DELINEATION_CLEAN with at least 3 raters (30 scans have fewer). Dice = agreement of a rater with the STAPLE reference of the same scan; values: median [Q1–Q3].

**Problems of fix_problems.py when this ran:** swapped_labels: fixed, 137 flagged; extra_nuclei: fixed, 4 flagged; nuclei: fixed, 19 flagged; lr_flip: not run; stray_points: fixed, 149 flagged; incomplete: not run; far_points: not run; stopped_halfway: not run; missing_frames: fixed, 25 flagged; shifted_scan: not run.

## Overview

| | value |
|---|---|
| scans | 79 |
| masks used | 339 |
| raters per scan | 4 [3–5] |
| not converged | 2 |
| mean Dice 1–9 (per mask) | 0.790 [0.722–0.833] |
| whole-thalamus Dice | 0.882 [0.846–0.906] |
| masks with mean Dice < 0.5 | 9 |
| unanimous voxels (thalamus) | 0.378 [0.308–0.429] |
| uncertain voxels (prob < 0.9) | 0.059 [0.039–0.092] |
| reference volume (mm³) | 9267 [8498–10256] |

## Agreement per nucleus

| nucleus | Dice rater vs reference | STAPLE sensitivity | reference volume (mm³) |
|---|---|---|---|
| 1 | 0.784 [0.715–0.841] | 0.716 [0.607–0.800] | 304 [264–348] |
| 2 | 0.779 [0.721–0.829] | 0.713 [0.618–0.787] | 752 [630–866] |
| 3 | 0.846 [0.781–0.878] | 0.794 [0.696–0.866] | 2244 [2006–2444] |
| 4 | 0.896 [0.868–0.919] | 0.865 [0.815–0.912] | 2995 [2672–3218] |
| 5 | 0.789 [0.706–0.838] | 0.710 [0.613–0.800] | 234 [188–279] |
| 6 | 0.771 [0.691–0.857] | 0.703 [0.585–0.822] | 160 [136–186] |
| 7 | 0.690 [0.568–0.773] | 0.569 [0.433–0.685] | 332 [286–382] |
| 8 | 0.880 [0.827–0.905] | 0.842 [0.764–0.898] | 1571 [1426–1750] |
| 9 | 0.760 [0.681–0.819] | 0.676 [0.580–0.770] | 724 [658–806] |

## Scans with the least agreement

| scan | raters | mean Dice | min Dice (rater) | uncertain voxels |
|---|---|---|---|---|
| C_017_1 | 3 | 0.511 | 0.000 (16_2) | 0.077 |
| C_009_1 | 3 | 0.587 | 0.029 (9_1) | 0.137 |
| C_022_2 | 6 | 0.600 | 0.419 (10_5) | 0.088 |
| C_001_2 | 5 | 0.640 | 0.000 (1_1) | 0.048 |
| C_003_2 | 9 | 0.644 | 0.026 (16_2) | 0.049 |
| C_002_2 | 5 | 0.659 | 0.100 (16_2) | 0.088 |
| C_004_2 | 8 | 0.667 | 0.032 (16_2) | 0.045 |
| C_041_2 | 4 | 0.671 | 0.579 (13_1) | 0.090 |
| G_014_1 | 4 | 0.685 | 0.509 (15_1) | 0.092 |
| G_010_1 | 5 | 0.688 | 0.571 (15_1) | 0.039 |

## Masks with the least agreement with the reference

| scan | rater | mean Dice 1–9 | thalamus Dice | weakest nucleus |
|---|---|---|---|---|
| C_001_2 | 1_1 | 0.000 | 0.018 | 1 (0.000) |
| C_017_1 | 16_2 | 0.000 | 0.068 | 1 (0.000) |
| C_003_2 | 16_2 | 0.026 | 0.208 | 1 (0.000) |
| C_009_1 | 9_1 | 0.029 | 0.304 | 1 (0.000) |
| C_004_2 | 16_2 | 0.032 | 0.196 | 1 (0.000) |
| C_002_2 | 16_2 | 0.100 | 0.337 | 7 (0.000) |
| C_022_2 | 10_5 | 0.419 | 0.865 | 8 (0.000) |
| C_028_2 | 11_3 | 0.477 | 0.768 | 9 (0.000) |
| C_030_2 | 11_3 | 0.495 | 0.763 | 9 (0.000) |
| G_014_1 | 15_1 | 0.509 | 0.656 | 9 (0.000) |
| C_022_2 | 10_2 | 0.540 | 0.904 | 8 (0.001) |
| C_048_2 | 14_6 | 0.546 | 0.705 | 8 (0.042) |
| C_021_1 | 3_1 | 0.549 | 0.840 | 8 (0.000) |
| C_033_1 | 5_7 | 0.559 | 0.729 | 1 (0.283) |
| C_027_2 | 11_5 | 0.564 | 0.812 | 9 (0.000) |

Detail per mask: `staple_report_raters.csv`; per scan: `staple_report_scans.csv`.
