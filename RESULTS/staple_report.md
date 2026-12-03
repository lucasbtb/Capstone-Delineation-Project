# STAPLE: reference delineations

Scans of DELINEATION_CLEAN with at least 3 clean delineations (57 scans have fewer). 134 delineations are not clean (a problem still flagged) and are left out (list at the end). Dice = agreement of a rater with the STAPLE reference of the same scan; values: median [Q1–Q3].

**Problems of fix_problems.py when this ran:** shifted_scan: run, 8 flagged (8 still flagged); swapped_labels: run, 96 flagged (11 still flagged); extra_nuclei: run, 8 flagged (6 still flagged); missing_nuclei: run, 17 flagged (2 still flagged); far_points: run, 119 flagged; stray_points: run, 93 flagged; missing_frames: run, 96 flagged (96 still flagged); incomplete: run, 74 flagged (74 still flagged); lr_flip: not run; stopped_halfway: not run.

## Overview

| | value |
|---|---|
| scans | 53 |
| masks used | 191 |
| raters per scan | 3 [3–4] |
| not converged | 0 |
| mean Dice 1–9 (per mask) | 0.837 [0.798–0.883] |
| whole-thalamus Dice | 0.903 [0.883–0.925] |
| masks with mean Dice < 0.5 | 0 |
| unanimous voxels (thalamus) | 0.484 [0.453–0.551] |
| uncertain voxels (prob < 0.9) | 0.052 [0.034–0.098] |
| reference volume (mm³) | 9241 [8285–9778] |

## Agreement per nucleus

| nucleus | Dice rater vs reference | STAPLE sensitivity | reference volume (mm³) |
|---|---|---|---|
| 1 | 0.830 [0.775–0.884] | 0.789 [0.696–0.891] | 278 [238–318] |
| 2 | 0.825 [0.770–0.865] | 0.777 [0.708–0.843] | 697 [614–810] |
| 3 | 0.879 [0.844–0.907] | 0.859 [0.804–0.895] | 2233 [2029–2327] |
| 4 | 0.913 [0.890–0.939] | 0.904 [0.853–0.938] | 2940 [2767–3180] |
| 5 | 0.835 [0.772–0.876] | 0.800 [0.705–0.885] | 221 [185–255] |
| 6 | 0.845 [0.773–0.887] | 0.802 [0.691–0.897] | 160 [142–176] |
| 7 | 0.758 [0.672–0.831] | 0.679 [0.568–0.776] | 304 [273–345] |
| 8 | 0.898 [0.858–0.927] | 0.878 [0.824–0.924] | 1510 [1423–1745] |
| 9 | 0.812 [0.753–0.864] | 0.760 [0.680–0.835] | 706 [629–776] |

## Scans with the least agreement

| scan | raters | mean Dice | min Dice (rater) | uncertain voxels |
|---|---|---|---|---|
| C_023_2 | 5 | 0.748 | 0.674 (10_2) | 0.037 |
| C_032_1 | 5 | 0.776 | 0.680 (5_7) | 0.047 |
| C_022_2 | 5 | 0.781 | 0.710 (10_2) | 0.032 |
| C_027_2 | 5 | 0.781 | 0.750 (11_1) | 0.034 |
| C_030_1 | 4 | 0.785 | 0.666 (99_2) | 0.050 |
| C_051_1 | 4 | 0.790 | 0.670 (7_5) | 0.072 |
| C_015_1 | 4 | 0.792 | 0.691 (3_1) | 0.062 |
| C_049_2 | 4 | 0.794 | 0.751 (14_2) | 0.059 |
| G_003_1 | 4 | 0.798 | 0.613 (10_5) | 0.046 |
| C_026_2 | 4 | 0.799 | 0.616 (10_5) | 0.031 |

## Masks with the least agreement with the reference

| scan | rater | mean Dice 1–9 | thalamus Dice | weakest nucleus |
|---|---|---|---|---|
| C_048_2 | 14_4 | 0.603 | 0.767 | 1 (0.499) |
| C_024_2 | 10_5 | 0.608 | 0.851 | 5 (0.072) |
| G_003_1 | 10_5 | 0.613 | 0.890 | 5 (0.000) |
| C_026_2 | 10_5 | 0.616 | 0.881 | 5 (0.088) |
| C_025_2 | 10_5 | 0.639 | 0.874 | 5 (0.000) |
| C_030_1 | 99_2 | 0.666 | 0.886 | 7 (0.288) |
| C_051_1 | 7_5 | 0.670 | 0.788 | 9 (0.351) |
| C_023_2 | 10_2 | 0.674 | 0.891 | 7 (0.261) |
| C_032_1 | 5_7 | 0.680 | 0.803 | 7 (0.284) |
| G_009_2 | 14_2 | 0.686 | 0.800 | 6 (0.477) |
| C_015_1 | 3_1 | 0.691 | 0.872 | 7 (0.118) |
| C_021_1 | 3_1 | 0.694 | 0.841 | 9 (0.528) |
| C_012_1 | 99_4 | 0.698 | 0.827 | 1 (0.572) |
| C_020_2 | 10_1 | 0.705 | 0.901 | 7 (0.401) |
| C_022_2 | 10_2 | 0.710 | 0.872 | 6 (0.615) |

Detail per mask: `staple_report_raters.csv`; per scan: `staple_report_scans.csv`.

## Delineations left out (problems still flagged)

Not clean: they are left out until the problem is corrected by hand and fix_problems.py rerun.

| scan | rater | problems still flagged |
|---|---|---|
| C_001_1 | 1_2 | missing_frames, incomplete |
| C_001_2 | 1_1 | shifted_scan |
| C_001_2 | 7_2 | missing_frames, incomplete |
| C_002_2 | 7_2 | missing_frames, incomplete |
| C_002_2 | 7_5 | missing_frames |
| C_002_2 | 16_2 | incomplete |
| C_003_2 | 8_1 | missing_frames |
| C_003_2 | 8_3 | incomplete |
| C_003_2 | 8_4 | missing_frames |
| C_003_2 | 8_7 | incomplete |
| C_003_2 | 16_2 | shifted_scan |
| C_004_2 | 8_3 | missing_frames |
| C_004_2 | 8_7 | incomplete |
| C_004_2 | 16_2 | shifted_scan, missing_frames |
| C_005_2 | 8_7 | incomplete |
| C_006_2 | 8_7 | incomplete |
| C_007_2 | 8_1 | missing_frames |
| C_007_2 | 8_7 | incomplete |
| C_008_2 | 8_7 | incomplete |
| C_009_1 | 9_1 | shifted_scan |
| C_009_2 | 9_3 | incomplete |
| C_009_2 | 9_4 | swapped_labels, extra_nuclei, missing_frames |
| C_011_1 | 99_4 | missing_frames |
| C_011_2 | 9_2 | missing_frames |
| C_011_2 | 9_3 | missing_frames, incomplete |
| C_011_2 | 9_4 | missing_frames |
| C_012_2 | 9_3 | missing_frames, incomplete |
| C_015_1 | 3_4 | swapped_labels, extra_nuclei, missing_frames |
| C_015_2 | 9_3 | missing_frames, incomplete |
| C_016_2 | 9_3 | missing_frames |
| C_017_1 | 3_4 | swapped_labels, extra_nuclei, missing_frames, incomplete |
| C_017_1 | 16_2 | shifted_scan, missing_frames, incomplete |
| C_017_2 | 9_2 | missing_frames |
| C_017_2 | 9_3 | incomplete |
| C_017_2 | 9_4 | missing_frames |
| C_020_2 | 10_2 | swapped_labels, extra_nuclei, missing_nuclei, incomplete |
| C_020_2 | 10_5 | missing_frames |
| C_022_1 | 3_4 | incomplete |
| C_022_2 | 10_1 | incomplete |
| C_024_1 | 3_1 | missing_frames |
| C_024_2 | 10_2 | missing_frames |
| C_025_1 | 4_4 | missing_frames |
| C_025_2 | 10_2 | incomplete |
| C_026_1 | 4_3 | missing_frames |
| C_026_1 | 4_4 | missing_frames |
| C_026_2 | 10_2 | incomplete |
| C_027_1 | 4_4 | missing_frames |
| C_027_1 | 99_2 | incomplete |
| C_027_2 | 11_5 | incomplete |
| C_028_1 | 4_4 | missing_frames |
| C_028_2 | 11_2 | missing_frames |
| C_028_2 | 11_3 | incomplete |
| C_029_1 | 4_4 | missing_frames |
| C_029_1 | 99_2 | missing_frames, incomplete |
| C_029_2 | 11_2 | missing_frames |
| C_030_1 | 4_4 | missing_frames, incomplete |
| C_030_2 | 11_2 | missing_frames |
| C_030_2 | 11_3 | missing_frames, incomplete |
| C_031_1 | 4_1 | missing_frames |
| C_031_1 | 4_4 | missing_frames, incomplete |
| C_031_2 | 11_7 | missing_frames, incomplete |
| C_032_1 | 5_1 | missing_frames |
| C_032_1 | 5_2 | incomplete |
| C_032_1 | 5_6 | missing_frames, incomplete |
| C_032_2 | 11_7 | incomplete |
| C_033_1 | 5_4 | missing_frames |
| C_033_1 | 5_7 | missing_frames, incomplete |
| C_035_1 | 5_7 | incomplete |
| C_035_2 | 12_2 | missing_frames |
| C_036_1 | 5_7 | missing_frames |
| C_040_1 | 6_2 | missing_frames, incomplete |
| C_041_1 | 6_2 | incomplete |
| C_041_2 | 13_1 | missing_frames |
| C_041_2 | 13_5 | missing_frames, incomplete |
| C_041_2 | 13_6 | incomplete |
| C_042_1 | 6_2 | incomplete |
| C_042_2 | 13_1 | incomplete |
| C_042_2 | 13_5 | incomplete |
| C_043_1 | 6_3 | missing_frames |
| C_045_1 | 6_2 | missing_frames |
| C_045_2 | 13_1 | missing_frames, incomplete |
| C_045_2 | 13_6 | missing_frames, incomplete |
| C_047_2 | 14_1 | missing_frames |
| C_047_2 | 14_2 | missing_frames |
| C_047_2 | 14_5 | missing_frames |
| C_047_2 | 14_6 | missing_frames, incomplete |
| C_048_1 | 6_3 | missing_frames |
| C_048_2 | 14_5 | incomplete |
| C_048_2 | 14_6 | swapped_labels, missing_frames |
| C_049_1 | 7_2 | missing_frames, incomplete |
| C_049_1 | 7_3 | missing_frames |
| C_049_1 | 7_4 | missing_frames |
| C_049_1 | 7_5 | missing_frames, incomplete |
| C_049_2 | 14_6 | missing_frames, incomplete |
| C_050_1 | 7_2 | missing_frames, incomplete |
| C_050_1 | 7_5 | missing_frames, incomplete |
| C_051_1 | 7_2 | missing_frames, incomplete |
| C_052_1 | 7_1 | missing_frames |
| C_052_1 | 7_2 | missing_frames, incomplete |
| C_052_1 | 7_6 | missing_frames |
| C_053_2 | 14_1 | missing_frames |
| C_053_2 | 14_2 | swapped_labels, extra_nuclei, missing_frames, incomplete |
| C_054_1 | 7_2 | missing_frames, incomplete |
| C_054_1 | 7_5 | missing_frames, incomplete |
| C_054_1 | 7_6 | missing_frames |
| C_055_2 | 14_1 | incomplete |
| C_055_2 | 14_6 | missing_frames, incomplete |
| G_001_2 | 16_3 | swapped_labels, extra_nuclei, missing_nuclei, missing_frames |
| G_002_1 | 9_3 | missing_frames |
| G_003_1 | 10_1 | missing_frames, incomplete |
| G_003_1 | 10_2 | incomplete |
| G_006_1 | 12_2 | missing_frames |
| G_007_1 | 13_6 | missing_frames, incomplete |
| G_008_1 | 14_1 | missing_frames |
| G_008_1 | 14_2 | missing_frames |
| G_008_1 | 14_3 | incomplete |
| G_008_1 | 14_6 | missing_frames, incomplete |
| G_008_2 | 13_6 | incomplete |
| G_009_2 | 14_3 | missing_frames, incomplete |
| G_009_2 | 14_6 | missing_frames, incomplete |
| G_010_1 | 15_1 | missing_frames, incomplete |
| G_010_1 | 15_4 | missing_frames |
| G_012_1 | 15_1 | missing_frames, incomplete |
| G_013_1 | 15_3 | missing_frames |
| G_014_1 | 15_1 | incomplete |
| G_014_1 | 15_3 | missing_frames |
| G_015_1 | 15_1 | swapped_labels, incomplete |
| G_015_1 | 15_3 | missing_frames |
| G_016_1 | 15_1 | swapped_labels, incomplete |
| G_016_1 | 15_5 | missing_frames |
| G_017_1 | 16_1 | missing_frames |
| G_018_1 | 16_2 | missing_frames, incomplete |
| G_019_1 | 16_2 | swapped_labels, missing_frames |
| G_019_1 | 16_3 | incomplete |
