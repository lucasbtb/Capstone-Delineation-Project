# Flagging benchmark — 2026-11-30_1921_step3-first

Reviewed state of 129 delineations (34 scans) run through `fix_problems.py`; reference = the reviewer's decisions. Targets: recall >= 90 %, no rejected item flagged.

## Per error type (reviewer items)

| type | catchers | errors | caught | recall | rejected | rejected_flagged | not_decided |
|---|---|---|---|---|---|---|---|
| far | far_points, stray_points | 27 | 27 | 100 % | 0 | 0 | 1 |
| gap | missing_frames | 29 | 27 | 93 % | 22 | 8 | 1 |
| incomplete | incomplete | 11 | 11 | 100 % | 0 | 0 | 0 |
| nuclei | missing_nuclei, extra_nuclei, nuclei | 1 | 1 | 100 % | 3 | 0 | 5 |
| shifted | shifted_scan | 4 | 4 | 100 % | 0 | 0 | 0 |
| stray | stray_points, far_points | 67 | 64 | 96 % | 7 | 4 | 1 |
| swapped | swapped_labels | 15 | 15 | 100 % | 0 | 0 | 0 |
| volume | any problem naming the label | 78 | 55 | 71 % | 11 | 0 | 0 |


## Per problem (flags on reviewed delineations)

| problem | flags | on_error | on_volume_error | on_rejected | on_not_decided | on_not_seen | on_nothing_marked | precision |
|---|---|---|---|---|---|---|---|---|
| extra_nuclei | 4 | 0 | 0 | 0 | 0 | 4 | 0 | – |
| far_points | 52 | 49 | 0 | 0 | 0 | 3 | 0 | 100 % |
| incomplete | 36 | 18 | 3 | 0 | 0 | 1 | 14 | 60 % |
| missing_frames | 54 | 28 | 4 | 8 | 1 | 9 | 4 | 73 % |
| missing_nuclei | 5 | 1 | 0 | 0 | 3 | 1 | 0 | 100 % |
| shifted_scan | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 100 % |
| stray_points | 32 | 22 | 0 | 1 | 1 | 8 | 0 | 96 % |
| swapped_labels | 25 | 15 | 0 | 0 | 0 | 6 | 4 | 79 % |


## Errors missed (5)

| delineation | type | label | side | detail | decision | comment | caught_by | flag_text |
|---|---|---|---|---|---|---|---|---|
| C_003_2_8_1 | gap | 7.0 | R | z = 136 empty | confirmed |  |  |  |
| C_003_2_8_2 | gap | 3.0 | R | y = 92 empty | confirmed |  |  |  |
| C_011_2_9_3 | stray | 3.0 | R | 1 fragment, 12 vox, up to 4.1 mm from the block | confirmed |  |  |  |
| C_017_1_16_2 | stray | 3.0 | R | 1 fragment, 7 vox, up to 3.5 mm from the block | confirmed |  |  |  |
| C_017_2_9_2 | stray | 2.0 | R | 1 fragment, 1 vox, up to 4.1 mm from the block | confirmed |  |  |  |


## Rejected items flagged anyway (12)

| delineation | type | label | side | detail | decision | comment | caught_by | flag_text |
|---|---|---|---|---|---|---|---|---|
| C_001_1_1_2 | gap | 4.0 | L | y = 86 empty | rejected |  | missing_frames | missing_frames: flag only: 3 gaps (label 4 L: y 86; label 4 R: y 84; label 8 R: z 139) |
| C_001_1_1_2 | gap | 4.0 | R | y = 84 empty | rejected |  | missing_frames | missing_frames: flag only: 3 gaps (label 4 L: y 86; label 4 R: y 84; label 8 R: z 139) |
| C_001_2_1_1 | stray | 1.0 | R | 1 fragment, 1 vox, up to 34 mm from the block | rejected |  | far_points | far_points: fixed: 5 voxels removed (label 1 R: 1 piece, 1 voxels, up to 24 mm; label 7 R: 1 piece, 2 voxels, up to 27 mm; label 8 R: 2 pieces, 2 voxels, up to 33 mm) |
| C_001_2_1_1 | stray | 7.0 | R | 1 fragment, 2 vox, up to 36.1 mm from the block | rejected |  | far_points | far_points: fixed: 5 voxels removed (label 1 R: 1 piece, 1 voxels, up to 24 mm; label 7 R: 1 piece, 2 voxels, up to 27 mm; label 8 R: 2 pieces, 2 voxels, up to 33 mm) |
| C_009_2_9_2 | stray | 3.0 | L | 2 fragments, 8 vox, up to 5.8 mm from the block | rejected |  | stray_points | stray_points: fixed: 8 voxels removed (label 3 L: 2 pieces, 8 voxels) |
| C_025_1_4_4 | stray | 8.0 | R | 1 fragment, 2 vox, up to 3.6 mm from the block | rejected |  | stray_points | stray_points: fixed: 2 voxels removed (label 8 R: 1 piece, 2 voxels) |
| C_025_1_4_4 | gap | 8.0 | R | x = 108 empty | rejected |  | missing_frames | missing_frames: flag only: 5 gaps (label 1 L: y 114; label 2 L: z 135; label 3 R: x 98; label 7 L: y 110; label 8 R: x 108) |
| C_027_1_4_4 | gap | 2.0 | R | z = 149 empty | rejected |  | missing_frames | missing_frames: flag only: 2 gaps (label 1 L: y 107; label 2 R: z 149) |
| C_029_2_11_2 | gap | 2.0 | R | x = 109 empty | rejected |  | missing_frames | missing_frames: flag only: 2 gaps (label 2 R: x 109; label 9 L: x 83-84) |
| C_031_2_11_7 | gap | 8.0 | L | z = 143 empty | rejected |  | missing_frames | missing_frames: flag only: 1 gap (label 8 L: z 143) |
| C_033_1_5_7 | gap | 1.0 | L | y = 91 empty | rejected |  | missing_frames | missing_frames: flag only: 1 gap (label 1 L: y 91) |
| C_035_2_12_2 | gap | 3.0 | R | x = 102 empty | rejected |  | missing_frames | missing_frames: flag only: 1 gap (label 3 R: x 102) |


## Flags on nothing the reviewer marked (22)

| delineation | problem | label | side | axis | slices | on | fix |
|---|---|---|---|---|---|---|---|
| C_001_1_1_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->9, 9->7 (both sides) |
| C_001_2_7_2 | missing_frames | 3.0 | L | z | 138-139 | nothing marked | flag only: 4 gaps (label 1 L: z 142; label 1 R: y 102; label 3 L: z 138-139; label 3 R: z 137-138) |
| C_003_1_1_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 1 usable rater, < 3): anatomy suggests 7->9, 8->7, 9->8 (both sides) |
| C_003_2_8_1 | missing_frames | 2.0 | L | z | 148-150 | nothing marked | flag only: 1 gap (label 2 L: z 148-150) |
| C_005_2_8_4 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 70% of the others' L3, lowest slice +0 vs theirs |
| C_011_2_9_2 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->9, 9->7 (both sides) |
| C_011_2_9_3 | missing_frames | 3.0 | R | z | 135-135 | nothing marked | flag only: 5 gaps (label 3 R: z 135; label 3 R: z 137; label 8 L: z 134; label 8 R: z 134-135; label 9 L: y 93) |
| C_011_2_9_4 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->9, 9->7 (both sides) |
| C_023_2_10_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 69% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 67% of the others' L3, lowest slice +3 vs theirs |
| C_023_2_10_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 69% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 67% of the others' L3, lowest slice +3 vs theirs |
| C_027_1_4_4 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 68% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice +3 vs theirs |
| C_027_1_4_4 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 68% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice +3 vs theirs |
| C_027_2_11_5 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 57% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice +0 vs theirs |
| C_027_2_11_5 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 57% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice +0 vs theirs |
| C_029_2_11_2 | missing_frames | 9.0 | L | x | 83-84 | nothing marked | flag only: 2 gaps (label 2 R: x 109; label 9 L: x 83-84) |
| C_029_2_11_6 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 70% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 67% of the others' L3, lowest slice +0 vs theirs |
| C_029_2_11_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 70% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 67% of the others' L3, lowest slice +0 vs theirs |
| C_031_1_4_4 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 52% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 59% of the others' L3, lowest slice +0 vs theirs |
| C_031_1_4_4 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 52% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 59% of the others' L3, lowest slice +0 vs theirs |
| C_035_1_5_7 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 62% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 62% of the others' L3, lowest slice -1 vs theirs |
| C_035_1_5_7 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 62% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 62% of the others' L3, lowest slice -1 vs theirs |
| C_035_2_12_3 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 R: covers 68% of the others' L3, lowest slice +1 vs theirs |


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
