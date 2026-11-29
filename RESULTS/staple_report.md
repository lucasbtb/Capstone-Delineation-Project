# STAPLE: reference delineations

Scans of DELINEATION_CLEAN with at least 3 raters (25 scans have fewer). Dice = agreement of a rater with the STAPLE reference of the same scan; values: median [Q1–Q3].

**Problems of fix_problems.py when this ran:** swapped_labels: fixed, 128 flagged; nuclei: fixed, 24 flagged; lr_flip: not run; stray_points: fixed, 150 flagged; incomplete: not run; far_points: not run; stopped_halfway: not run; missing_frames: not run; shifted_scan: not run.

## Overview

| | value |
|---|---|
| scans | 84 |
| masks used | 361 |
| raters per scan | 4 [3–5] |
| not converged | 2 |
| mean Dice 1–9 (per mask) | 0.790 [0.721–0.834] |
| whole-thalamus Dice | 0.882 [0.849–0.906] |
| masks with mean Dice < 0.5 | 10 |
| unanimous voxels (thalamus) | 0.378 [0.304–0.441] |
| uncertain voxels (prob < 0.9) | 0.058 [0.038–0.092] |
| reference volume (mm³) | 9254 [8600–10285] |

## Agreement per nucleus

| nucleus | Dice rater vs reference | STAPLE sensitivity | reference volume (mm³) |
|---|---|---|---|
| 1 | 0.781 [0.714–0.841] | 0.710 [0.604–0.806] | 305 [264–362] |
| 2 | 0.782 [0.730–0.829] | 0.716 [0.623–0.792] | 751 [632–865] |
| 3 | 0.848 [0.786–0.878] | 0.799 [0.703–0.866] | 2233 [2022–2420] |
| 4 | 0.895 [0.868–0.920] | 0.864 [0.815–0.915] | 3000 [2746–3277] |
| 5 | 0.786 [0.711–0.838] | 0.711 [0.614–0.809] | 230 [192–272] |
| 6 | 0.776 [0.693–0.857] | 0.703 [0.585–0.826] | 160 [138–188] |
| 7 | 0.690 [0.576–0.773] | 0.569 [0.427–0.682] | 337 [291–384] |
| 8 | 0.879 [0.827–0.905] | 0.842 [0.771–0.893] | 1560 [1443–1749] |
| 9 | 0.764 [0.685–0.822] | 0.678 [0.583–0.772] | 720 [643–805] |

## Scans with the least agreement

| scan | raters | mean Dice | min Dice (rater) | uncertain voxels |
|---|---|---|---|---|
| C_017_1 | 3 | 0.511 | 0.000 (16_2) | 0.077 |
| C_022_2 | 6 | 0.600 | 0.419 (10_5) | 0.088 |
| C_009_1 | 4 | 0.639 | 0.034 (9_1) | 0.130 |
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
| C_004_2 | 16_2 | 0.032 | 0.196 | 1 (0.000) |
| C_009_1 | 9_1 | 0.034 | 0.327 | 1 (0.000) |
| C_002_2 | 16_2 | 0.100 | 0.337 | 7 (0.000) |
| C_022_2 | 10_5 | 0.419 | 0.865 | 8 (0.000) |
| C_028_2 | 11_3 | 0.477 | 0.768 | 9 (0.000) |
| C_051_1 | 7_5 | 0.481 | 0.774 | 9 (0.000) |
| C_030_2 | 11_3 | 0.495 | 0.763 | 9 (0.000) |
| G_014_1 | 15_1 | 0.509 | 0.656 | 9 (0.000) |
| C_022_2 | 10_2 | 0.540 | 0.904 | 8 (0.001) |
| C_048_2 | 14_6 | 0.546 | 0.705 | 8 (0.042) |
| C_021_1 | 3_1 | 0.549 | 0.840 | 8 (0.000) |
| C_033_1 | 5_7 | 0.559 | 0.729 | 1 (0.283) |

Detail per mask: `staple_report_raters.csv`; per scan: `staple_report_scans.csv`.
