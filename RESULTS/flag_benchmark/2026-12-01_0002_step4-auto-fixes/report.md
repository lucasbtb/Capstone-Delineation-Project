# Flagging benchmark — 2026-12-01_0002_step4-auto-fixes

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
| volume | any problem naming the label | 78 | 71 | 91 % | 11 | 0 | 0 |


## Per problem (flags on reviewed delineations)

| problem | flags | on_error | on_volume_error | on_rejected | on_not_decided | on_not_seen | on_nothing_marked | precision |
|---|---|---|---|---|---|---|---|---|
| extra_nuclei | 4 | 0 | 0 | 0 | 0 | 4 | 0 | – |
| far_points | 52 | 49 | 0 | 0 | 0 | 3 | 0 | 100 % |
| incomplete | 33 | 19 | 5 | 0 | 0 | 1 | 8 | 75 % |
| missing_frames | 54 | 28 | 4 | 8 | 1 | 9 | 4 | 73 % |
| missing_nuclei | 4 | 1 | 0 | 0 | 3 | 0 | 0 | 100 % |
| shifted_scan | 5 | 4 | 0 | 0 | 0 | 1 | 0 | 100 % |
| stray_points | 32 | 22 | 0 | 1 | 1 | 8 | 0 | 96 % |
| swapped_labels | 26 | 15 | 0 | 0 | 0 | 7 | 4 | 79 % |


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


## Flags on nothing the reviewer marked (16)

| delineation | problem | label | side | axis | slices | on | fix |
|---|---|---|---|---|---|---|---|
| C_001_1_1_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: too small (239 voxels, median of the 1 other: 1009) |
| C_001_1_1_3 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9, 9->7 (anatomy, both sides; only 2 usable raters, < 3) |
| C_001_2_7_2 | missing_frames | 3.0 | L | z | 138-139 | nothing marked | flag only: 4 gaps (label 1 L: z 142; label 1 R: y 102; label 3 L: z 138-139; label 3 R: z 137-138) |
| C_003_1_1_3 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9, 8->7, 9->8 (anatomy, both sides; only 1 usable rater, < 3) |
| C_003_2_8_1 | missing_frames | 2.0 | L | z | 148-150 | nothing marked | flag only: 1 gap (label 2 L: z 148-150) |
| C_011_2_9_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9, 9->7 (anatomy, both sides; only 2 usable raters, < 3) |
| C_011_2_9_3 | missing_frames | 3.0 | R | z | 135-135 | nothing marked | flag only: 5 gaps (label 3 R: z 135; label 3 R: z 137; label 8 L: z 134; label 8 R: z 134-135; label 9 L: y 93) |
| C_011_2_9_4 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9, 9->7 (anatomy, both sides; consensus agrees: 7->9 (Dice 0.38), Dice too low to relabel) |
| C_027_1_4_4 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 R: covers 64% of the others' L3, lowest slice +3 vs theirs |
| C_027_2_11_5 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 57% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice +0 vs theirs |
| C_027_2_11_5 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 57% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice +0 vs theirs |
| C_029_2_11_2 | missing_frames | 9.0 | L | x | 83-84 | nothing marked | flag only: 2 gaps (label 2 R: x 109; label 9 L: x 83-84) |
| C_031_1_4_4 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 52% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 59% of the others' L3, lowest slice +0 vs theirs |
| C_031_1_4_4 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 52% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 59% of the others' L3, lowest slice +0 vs theirs |
| C_035_1_5_7 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 62% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 62% of the others' L3, lowest slice -1 vs theirs |
| C_035_1_5_7 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 62% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 62% of the others' L3, lowest slice -1 vs theirs |


## Abnormal volumes confirmed and not explained by any flag on that label

| delineation | type | label | side | detail | decision | comment |
|---|---|---|---|---|---|---|
| C_015_1_3_1 | volume | 8.0 | L | low: 378 vox, median 912 (3 raters) | confirmed |  |
| C_015_2_9_3 | volume | 5.0 | R | low: 48 vox, median 119 (3 raters) | confirmed |  |
| C_015_2_9_3 | volume | 6.0 | R | low: 43 vox, median 88 (3 raters) | confirmed |  |
| C_017_1_3_3 | volume | 8.0 | L | high: 869 vox, median 222 (3 raters) | confirmed |  |
| C_017_1_3_3 | volume | 8.0 | R | high: 876 vox, median 270 (3 raters) | confirmed |  |
| C_025_2_10_5 | volume | 5.0 | L | low: 42 vox, median 103 (5 raters) | confirmed |  |
| C_025_2_10_5 | volume | 5.0 | R | low: 36 vox, median 82 (5 raters) | confirmed |  |
