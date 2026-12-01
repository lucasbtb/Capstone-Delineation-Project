# STAPLE: reference delineations

Scans of DELINEATION_CLEAN with at least 3 clean delineations (67 scans have fewer). 148 delineations are not clean (a problem still flagged) and are left out (list at the end). Dice = agreement of a rater with the STAPLE reference of the same scan; values: median [Q1–Q3].

**Problems of fix_problems.py when this ran:** shifted_scan: run, 8 flagged (8 still flagged); swapped_labels: run, 93 flagged (42 still flagged); extra_nuclei: run, 8 flagged (7 still flagged); missing_nuclei: run, 17 flagged (4 still flagged); far_points: run, 115 flagged; stray_points: run, 90 flagged; missing_frames: run, 94 flagged (94 still flagged); incomplete: run, 74 flagged (74 still flagged); lr_flip: not run; stopped_halfway: not run.

## Overview

| | value |
|---|---|
| scans | 43 |
| masks used | 157 |
| raters per scan | 4 [3–4] |
| not converged | 0 |
| mean Dice 1–9 (per mask) | 0.836 [0.799–0.878] |
| whole-thalamus Dice | 0.904 [0.883–0.925] |
| masks with mean Dice < 0.5 | 0 |
| unanimous voxels (thalamus) | 0.482 [0.460–0.557] |
| uncertain voxels (prob < 0.9) | 0.047 [0.032–0.102] |
| reference volume (mm³) | 9252 [8283–9900] |

## Agreement per nucleus

| nucleus | Dice rater vs reference | STAPLE sensitivity | reference volume (mm³) |
|---|---|---|---|
| 1 | 0.834 [0.779–0.882] | 0.790 [0.697–0.888] | 278 [237–324] |
| 2 | 0.821 [0.777–0.862] | 0.776 [0.707–0.841] | 699 [618–804] |
| 3 | 0.882 [0.848–0.905] | 0.859 [0.805–0.895] | 2259 [2003–2356] |
| 4 | 0.915 [0.891–0.939] | 0.906 [0.853–0.941] | 2940 [2752–3181] |
| 5 | 0.838 [0.777–0.875] | 0.794 [0.701–0.882] | 218 [187–266] |
| 6 | 0.845 [0.767–0.888] | 0.798 [0.691–0.897] | 156 [142–175] |
| 7 | 0.750 [0.685–0.826] | 0.676 [0.569–0.771] | 312 [275–354] |
| 8 | 0.898 [0.860–0.927] | 0.879 [0.827–0.925] | 1540 [1448–1760] |
| 9 | 0.811 [0.753–0.862] | 0.757 [0.690–0.832] | 745 [628–792] |

## Scans with the least agreement

| scan | raters | mean Dice | min Dice (rater) | uncertain voxels |
|---|---|---|---|---|
| C_032_1 | 5 | 0.776 | 0.680 (5_7) | 0.047 |
| C_022_2 | 5 | 0.781 | 0.710 (10_2) | 0.032 |
| C_027_2 | 5 | 0.781 | 0.750 (11_1) | 0.034 |
| C_015_1 | 3 | 0.784 | 0.714 (3_1) | 0.148 |
| C_049_2 | 4 | 0.794 | 0.751 (14_2) | 0.059 |
| G_003_1 | 4 | 0.798 | 0.613 (10_5) | 0.046 |
| C_026_2 | 4 | 0.799 | 0.616 (10_5) | 0.031 |
| G_010_1 | 3 | 0.802 | 0.770 (15_5) | 0.165 |
| C_020_2 | 4 | 0.802 | 0.705 (10_1) | 0.049 |
| G_007_1 | 3 | 0.804 | 0.718 (13_3) | 0.144 |

## Masks with the least agreement with the reference

| scan | rater | mean Dice 1–9 | thalamus Dice | weakest nucleus |
|---|---|---|---|---|
| C_048_2 | 14_4 | 0.603 | 0.767 | 1 (0.499) |
| C_024_2 | 10_5 | 0.608 | 0.851 | 5 (0.072) |
| G_003_1 | 10_5 | 0.613 | 0.890 | 5 (0.000) |
| C_026_2 | 10_5 | 0.616 | 0.881 | 5 (0.088) |
| C_025_2 | 10_5 | 0.639 | 0.874 | 5 (0.000) |
| C_032_1 | 5_7 | 0.680 | 0.803 | 7 (0.284) |
| G_009_2 | 14_2 | 0.686 | 0.800 | 6 (0.477) |
| C_020_2 | 10_1 | 0.705 | 0.901 | 7 (0.401) |
| C_022_2 | 10_2 | 0.710 | 0.872 | 6 (0.615) |
| C_015_1 | 3_1 | 0.714 | 0.881 | 7 (0.083) |
| C_022_2 | 10_5 | 0.717 | 0.903 | 5 (0.141) |
| G_007_1 | 13_3 | 0.718 | 0.833 | 6 (0.570) |
| G_004_1 | 11_7 | 0.735 | 0.872 | 9 (0.403) |
| C_027_2 | 11_1 | 0.750 | 0.892 | 7 (0.605) |
| C_049_2 | 14_2 | 0.751 | 0.840 | 7 (0.669) |

Detail per mask: `staple_report_raters.csv`; per scan: `staple_report_scans.csv`.

## Delineations left out (problems still flagged)

Not clean: they are left out until the problem is corrected by hand and fix_problems.py rerun.

| scan | rater | problems still flagged |
|---|---|---|
| C_001_1 | 1_2 | missing_frames, incomplete |
| C_001_1 | 1_3 | swapped_labels |
| C_001_2 | 1_1 | shifted_scan |
| C_001_2 | 7_2 | missing_frames, incomplete |
| C_002_1 | 1_3 | swapped_labels |
| C_002_2 | 7_2 | missing_frames, incomplete |
| C_002_2 | 7_5 | missing_frames |
| C_002_2 | 16_2 | incomplete |
| C_003_1 | 1_3 | swapped_labels |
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
| C_009_2 | 9_4 | swapped_labels, extra_nuclei, missing_frames, incomplete |
| C_011_2 | 9_2 | swapped_labels, missing_frames |
| C_011_2 | 9_3 | missing_frames, incomplete |
| C_011_2 | 9_4 | swapped_labels, missing_frames |
| C_012_2 | 9_3 | missing_frames, incomplete |
| C_012_2 | 9_4 | swapped_labels |
| C_015_1 | 3_4 | swapped_labels, extra_nuclei, missing_frames |
| C_015_2 | 9_3 | missing_frames, incomplete |
| C_015_2 | 9_4 | swapped_labels |
| C_016_1 | 3_4 | swapped_labels |
| C_016_2 | 9_3 | missing_frames |
| C_017_1 | 3_1 | swapped_labels |
| C_017_1 | 3_4 | extra_nuclei, missing_nuclei, missing_frames, incomplete |
| C_017_1 | 16_2 | shifted_scan, missing_frames, incomplete |
| C_017_2 | 9_2 | missing_frames |
| C_017_2 | 9_3 | incomplete |
| C_017_2 | 9_4 | missing_frames |
| C_020_1 | 3_1 | swapped_labels |
| C_020_1 | 3_4 | swapped_labels |
| C_020_2 | 10_2 | swapped_labels, extra_nuclei, missing_nuclei, incomplete |
| C_020_2 | 10_5 | missing_frames |
| C_021_1 | 3_1 | swapped_labels |
| C_021_1 | 3_4 | swapped_labels |
| C_022_1 | 3_4 | swapped_labels, extra_nuclei, missing_nuclei |
| C_022_2 | 10_1 | incomplete |
| C_023_2 | 10_2 | swapped_labels |
| C_024_1 | 3_1 | swapped_labels, missing_frames |
| C_024_1 | 3_4 | swapped_labels |
| C_024_2 | 10_2 | missing_frames |
| C_025_1 | 4_4 | missing_frames |
| C_025_2 | 10_2 | incomplete |
| C_026_1 | 4_3 | missing_frames |
| C_026_1 | 4_4 | missing_frames |
| C_026_2 | 10_2 | swapped_labels, incomplete |
| C_027_1 | 4_4 | missing_frames, incomplete |
| C_027_2 | 11_5 | swapped_labels, incomplete |
| C_028_1 | 4_4 | missing_frames |
| C_028_2 | 11_2 | missing_frames |
| C_028_2 | 11_3 | swapped_labels, incomplete |
| C_029_1 | 4_4 | missing_frames |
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
| C_041_2 | 13_1 | swapped_labels, missing_frames |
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
| C_050_1 | 7_5 | swapped_labels, missing_frames, incomplete |
| C_050_2 | 7_4 | swapped_labels |
| C_051_1 | 7_2 | missing_frames, incomplete |
| C_051_1 | 7_5 | incomplete |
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
| G_002_1 | 9_4 | swapped_labels |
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
| G_013_1 | 15_3 | swapped_labels, missing_frames |
| G_014_1 | 15_1 | swapped_labels, incomplete |
| G_014_1 | 15_3 | swapped_labels, missing_frames |
| G_015_1 | 15_1 | swapped_labels, incomplete |
| G_015_1 | 15_3 | swapped_labels, missing_frames |
| G_016_1 | 15_1 | swapped_labels, incomplete |
| G_016_1 | 15_3 | swapped_labels |
| G_016_1 | 15_5 | swapped_labels, missing_frames |
| G_017_1 | 16_1 | missing_frames |
| G_018_1 | 16_2 | swapped_labels, missing_frames, incomplete |
| G_019_1 | 16_2 | swapped_labels, missing_frames |
| G_019_1 | 16_3 | incomplete |
