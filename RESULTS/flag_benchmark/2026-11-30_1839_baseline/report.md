# Flagging benchmark — 2026-11-30_1839_baseline

Reviewed state of 129 delineations (34 scans) run through `fix_problems.py`; reference = the reviewer's decisions. Targets: recall >= 90 %, no rejected item flagged.

## Per error type (reviewer items)

| type | catchers | errors | caught | recall | rejected | rejected_flagged | not_decided |
|---|---|---|---|---|---|---|---|
| far | far_points, stray_points | 27 | 27 | 100 % | 0 | 0 | 1 |
| gap | missing_frames | 29 | 3 | 10 % | 22 | 0 | 1 |
| incomplete | incomplete | 11 | 0 | 0 % | 0 | 0 | 0 |
| nuclei | nuclei, extra_nuclei, missing_nuclei | 1 | 0 | 0 % | 4 | 4 | 5 |
| shifted | shifted_scan | 2 | 0 | 0 % | 0 | 0 | 0 |
| stray | stray_points, far_points | 67 | 59 | 88 % | 7 | 3 | 1 |
| swapped | swapped_labels | 10 | 9 | 90 % | 0 | 0 | 0 |
| volume | any problem naming the label | 78 | 49 | 63 % | 11 | 0 | 0 |


## Per problem (flags on reviewed delineations)

| problem | flags | on_error | on_rejected | on_not_decided | on_not_seen | on_nothing_marked | precision |
|---|---|---|---|---|---|---|---|
| missing_frames | 5 | 3 | 0 | 1 | 0 | 1 | 75 % |
| nuclei | 8 | 0 | 4 | 4 | 0 | 0 | 0 % |
| stray_points | 62 | 58 | 0 | 1 | 2 | 1 | 98 % |
| swapped_labels | 37 | 9 | 0 | 0 | 7 | 21 | 30 % |


## Errors missed (49)

| delineation | type | label | side | detail | decision | comment | caught_by | flag_text |
|---|---|---|---|---|---|---|---|---|
| C_001_1_1_2 | gap | 8.0 | R | z = 139 empty | confirmed |  |  |  |
| C_001_2_1_1 | nuclei | nan |  |  | added |  |  |  |
| C_001_2_7_2 | stray | 1.0 | R | 1 fragment, 1 vox, up to 3.2 mm from the block | confirmed |  |  |  |
| C_001_2_7_2 | gap | 1.0 | L | z = 142 empty | confirmed |  |  |  |
| C_001_2_7_2 | gap | 1.0 | R | y = 102 empty | confirmed |  |  |  |
| C_001_2_7_2 | incomplete | 3.0 |  |  | added | L3 incomplete delineation |  |  |
| C_001_2_7_5 | stray | 1.0 | L | 1 fragment, 1 vox, up to 3.6 mm from the block | confirmed |  |  |  |
| C_003_2_16_2 | stray | 2.0 | L | 1 fragment, 5 vox, up to 4.4 mm from the block | confirmed |  |  |  |
| C_003_2_16_2 | shifted | nan |  |  | added | completely shifter, check for rater 16_2 |  |  |
| C_003_2_8_1 | gap | 7.0 | R | z = 136 empty | confirmed |  |  |  |
| C_003_2_8_2 | gap | 3.0 | R | y = 92 empty | confirmed |  |  |  |
| C_003_2_8_3 | incomplete | 3.0 |  |  | added | L3 incomplete |  |  |
| C_003_2_8_4 | gap | 2.0 | L | y = 109 empty | confirmed |  |  |  |
| C_003_2_8_4 | gap | 2.0 | R | y = 109, z = 139 empty | confirmed |  |  |  |
| C_003_2_8_6 | stray | 8.0 | R | 1 fragment, 1 vox, up to 4.7 mm from the block | confirmed |  |  |  |
| C_003_2_8_7 | incomplete | 3.0 |  |  | added | Half delienation of L3 |  |  |
| C_005_2_8_7 | incomplete | 3.0 |  |  | added | Incomplete delineation of the L3 |  |  |
| C_007_2_8_1 | gap | 8.0 | L | z = 137 empty | confirmed |  |  |  |
| C_007_2_8_7 | incomplete | 3.0 |  |  | added | Incomplete L3 |  |  |
| C_009_2_9_3 | incomplete | 3.0 |  |  | added | L3 à l'air incomplète |  |  |
| C_011_2_9_2 | stray | 4.0 | L | 1 fragment, 3 vox, up to 5 mm from the block | confirmed |  |  |  |
| C_011_2_9_3 | stray | 3.0 | R | 1 fragment, 12 vox, up to 4.1 mm from the block | confirmed |  |  |  |
| C_011_2_9_3 | gap | 3.0 | R | z = 137 empty | confirmed |  |  |  |
| C_011_2_9_3 | gap | 8.0 | L | z = 134 empty | confirmed |  |  |  |
| C_011_2_9_3 | gap | 8.0 | R | z = 134–135 empty | confirmed |  |  |  |
| C_011_2_9_3 | gap | 9.0 | L | y = 93 empty | confirmed |  |  |  |
| C_011_2_9_3 | incomplete | 3.0 |  |  | added | L3 a l'air incomplet |  |  |
| C_011_2_9_4 | gap | 3.0 | L | z = 131 empty | confirmed |  |  |  |
| C_011_2_9_4 | gap | 3.0 | R | z = 133 empty | confirmed |  |  |  |
| C_015_2_9_3 | gap | 1.0 | L | z = 152 empty | confirmed |  |  |  |
| C_015_2_9_3 | gap | 1.0 | R | z = 143 empty | confirmed |  |  |  |
| C_015_2_9_3 | gap | 3.0 | R | z = 152 empty | confirmed |  |  |  |
| C_017_1_16_2 | stray | 3.0 | R | 1 fragment, 7 vox, up to 3.5 mm from the block | confirmed |  |  |  |
| C_017_1_16_2 | gap | 2.0 | L | z = 138 empty | confirmed |  |  |  |
| C_017_1_16_2 | shifted | nan |  |  | added | Overall shifted |  |  |
| C_017_1_3_3 | swapped | nan |  |  | added | Label 8 and 9 might be swapped |  |  |
| C_017_2_9_2 | stray | 2.0 | R | 1 fragment, 1 vox, up to 4.1 mm from the block | confirmed |  |  |  |
| C_017_2_9_2 | gap | 3.0 | R | x = 111 empty | confirmed |  |  |  |
| C_017_2_9_3 | incomplete | 3.0 |  |  | added | Incomplete L3 |  |  |
| C_025_1_4_4 | gap | 1.0 | L | y = 114 empty | confirmed |  |  |  |
| C_025_1_4_4 | gap | 2.0 | L | z = 135 empty | confirmed |  |  |  |
| C_025_1_4_4 | gap | 3.0 | R | x = 98 empty | confirmed |  |  |  |
| C_025_1_4_4 | gap | 7.0 | L | y = 110 empty | confirmed |  |  |  |
| C_025_2_10_2 | incomplete | 3.0 |  |  | added | L3 incomplete |  |  |
| C_027_1_4_4 | gap | 1.0 | L | y = 107 empty | confirmed |  |  |  |
| C_029_1_4_4 | gap | 2.0 | L | z = 151–152 empty | confirmed |  |  |  |
| C_029_1_4_4 | gap | 3.0 | L | z = 153 empty | confirmed |  |  |  |
| C_031_2_11_7 | incomplete | 6.0 | R |  | added | Pas de L6 droit |  |  |
| C_033_1_5_7 | incomplete | 3.0 |  |  | added | L3 très petit mais pas dans le même type que d'habitude. la le noyeau est moins grod dans le sens horizontal (d'habitude cets vertical) |  |  |


## Rejected items flagged anyway (7)

| delineation | type | label | side | detail | decision | comment | caught_by | flag_text |
|---|---|---|---|---|---|---|---|---|
| C_001_2_1_1 | stray | 1.0 | R | 1 fragment, 1 vox, up to 34 mm from the block | rejected |  | stray_points | stray_points: fixed: 5 voxels removed (label 1: 1 pieces, 1 voxels; label 7: 1 pieces, 2 voxels; label 8: 2 pieces, 2 voxels) |
| C_001_2_1_1 | stray | 7.0 | R | 1 fragment, 2 vox, up to 36.1 mm from the block | rejected |  | stray_points | stray_points: fixed: 5 voxels removed (label 1: 1 pieces, 1 voxels; label 7: 1 pieces, 2 voxels; label 8: 2 pieces, 2 voxels) |
| C_009_2_9_2 | stray | 3.0 | L | 2 fragments, 8 vox, up to 5.8 mm from the block | rejected |  | stray_points | stray_points: fixed: 5 voxels removed (label 3: 1 pieces, 2 voxels; label 6: 3 pieces, 3 voxels) |
| C_015_1_3_4 | nuclei | nan |  | deleted: extra 10 | rejected | should check if really need a 10th one | nuclei | nuclei: deleted: extra 10 |
| C_017_1_3_4 | nuclei | nan |  | deleted: missing 7; extra 12 13 | rejected | Should Check | nuclei | nuclei: deleted: extra 12 |
| C_027_2_11_1 | nuclei | nan |  | deleted: missing 9; extra 10 | rejected |  | nuclei | nuclei: deleted: missing 9; extra 10 |
| C_027_2_11_3 | nuclei | nan |  | deleted: empty mask | rejected |  | nuclei | nuclei: deleted: empty mask |


## Flags on nothing the reviewer marked (23)

| delineation | problem | label | side | axis | slices | on | fix |
|---|---|---|---|---|---|---|---|
| C_001_1_1_2 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (empty consensus of the other raters): check manually in the viewer |
| C_001_1_1_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (empty consensus of the other raters): check manually in the viewer |
| C_001_2_7_2 | missing_frames | 3.0 | L | z | 138-139 | nothing marked | flag only: 2 gaps (label 3 L: z 138-139; label 3 R: z 137-138) |
| C_003_1_1_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 raters, < 3): check manually in the viewer |
| C_003_2_16_2 | stray_points | 3.0 | nan | nan |  | nothing marked | fixed: 822 voxels removed (label 3: 2 pieces, 822 voxels) |
| C_005_1_1_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 1 rater, < 3): check manually in the viewer |
| C_007_1_1_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 1 rater, < 3): check manually in the viewer |
| C_009_1_9_1 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 2->8 (Dice 0.23), 9->4 (Dice 0.24) |
| C_011_1_2_1 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 raters, < 3): check manually in the viewer |
| C_011_1_2_2 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 raters, < 3): check manually in the viewer |
| C_011_2_9_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 9->7 (Dice 0.40) |
| C_013_1_2_1 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 raters, < 3): check manually in the viewer |
| C_013_1_2_2 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 raters, < 3): check manually in the viewer |
| C_017_2_9_4 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.58), 9->7 (Dice 0.48) |
| C_021_1_3_4 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (relabelling would merge labels): 9->7 (Dice 0.66) |
| C_023_2_10_2 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 7->9 (Dice 0.40) |
| C_025_2_10_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->8 (Dice 0.72), 8->9 (Dice 0.51), 9->7 (Dice 0.52) |
| C_027_1_4_1 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.73), 9->7 (Dice 0.67) |
| C_027_2_11_5 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 7->9 (Dice 0.34) |
| C_037_1_5_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 raters, < 3): check manually in the viewer |
| C_037_1_5_5 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 raters, < 3): check manually in the viewer |
| C_039_1_5_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 raters, < 3): check manually in the viewer |
| C_039_1_5_5 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 raters, < 3): check manually in the viewer |


## Abnormal volumes confirmed and not explained by any flag on that label

| delineation | type | label | side | detail | decision | comment |
|---|---|---|---|---|---|---|
| C_003_2_16_2 | volume | 1.0 | L | high: 593 vox, median 117 (9 raters) | confirmed |  |
| C_003_2_16_2 | volume | 1.0 | R | high: 670 vox, median 123 (9 raters) | confirmed |  |
| C_003_2_16_2 | volume | 4.0 | L | low: 679 vox, median 1407 (9 raters) | confirmed |  |
| C_003_2_16_2 | volume | 8.0 | L | low: 339 vox, median 800 (9 raters) | confirmed |  |
| C_003_2_16_2 | volume | 8.0 | R | low: 301 vox, median 838 (9 raters) | confirmed |  |
| C_003_2_16_2 | volume | 9.0 | L | low: 150 vox, median 373 (9 raters) | confirmed |  |
| C_009_1_9_1 | volume | 1.0 | L | low: 51 vox, median 117 (3 raters) | confirmed |  |
| C_009_1_9_1 | volume | 1.0 | R | low: 57 vox, median 122 (3 raters) | confirmed |  |
| C_015_1_3_1 | volume | 8.0 | L | low: 378 vox, median 912 (3 raters) | confirmed |  |
| C_015_2_9_3 | volume | 5.0 | R | low: 48 vox, median 119 (3 raters) | confirmed |  |
| C_015_2_9_3 | volume | 6.0 | R | low: 43 vox, median 88 (3 raters) | confirmed |  |
| C_017_1_16_2 | volume | 1.0 | L | high: 440 vox, median 142 (3 raters) | confirmed |  |
| C_017_1_16_2 | volume | 1.0 | R | high: 347 vox, median 139 (3 raters) | confirmed |  |
| C_017_1_16_2 | volume | 2.0 | L | low: 198 vox, median 410 (3 raters) | confirmed |  |
| C_017_1_16_2 | volume | 2.0 | R | low: 197 vox, median 396 (3 raters) | confirmed |  |
| C_017_1_16_2 | volume | 3.0 | L | low: 517 vox, median 1266 (3 raters) | confirmed |  |
| C_017_1_16_2 | volume | 3.0 | R | low: 370 vox, median 1183 (3 raters) | confirmed |  |
| C_017_1_16_2 | volume | 4.0 | L | low: 661 vox, median 1660 (3 raters) | confirmed |  |
| C_017_1_16_2 | volume | 4.0 | R | low: 376 vox, median 1635 (3 raters) | confirmed |  |
| C_017_1_16_2 | volume | 7.0 | L | low: 60 vox, median 140 (3 raters) | confirmed |  |
| C_017_1_16_2 | volume | 7.0 | R | low: 48 vox, median 131 (3 raters) | confirmed |  |
| C_017_1_16_2 | volume | 9.0 | L | low: 178 vox, median 406 (3 raters) | confirmed |  |
| C_017_1_16_2 | volume | 9.0 | R | low: 112 vox, median 420 (3 raters) | confirmed |  |
| C_017_1_3_3 | volume | 8.0 | L | high: 869 vox, median 222 (3 raters) | confirmed |  |
| C_017_1_3_3 | volume | 8.0 | R | high: 876 vox, median 270 (3 raters) | confirmed |  |
| C_025_2_10_5 | volume | 5.0 | L | low: 42 vox, median 103 (5 raters) | confirmed |  |
| C_025_2_10_5 | volume | 5.0 | R | low: 36 vox, median 82 (5 raters) | confirmed |  |
| C_031_2_11_7 | volume | 6.0 | R | missing: 0 vox, median 74 (5 raters) | confirmed | A oublié de faire le L6 droit |
| C_033_1_5_7 | volume | 6.0 | R | missing: 0 vox, median 72 (5 raters) | confirmed | A oublié le L6 droit aussi (vrifier si c'ets le même rater qu'avant) |
