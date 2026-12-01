# Flagging benchmark — 2026-11-30_1938_step3-all-scans

Reviewed state of 408 delineations (110 scans) run through `fix_problems.py`; reference = the reviewer's decisions. Targets: recall >= 90 %, no rejected item flagged.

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


## Flags on nothing the reviewer marked (565)

| delineation | problem | label | side | axis | slices | on | fix |
|---|---|---|---|---|---|---|---|
| C_001_1_1_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->9, 9->7 (both sides) |
| C_001_2_7_2 | missing_frames | 3.0 | L | z | 138-139 | nothing marked | flag only: 4 gaps (label 1 L: z 142; label 1 R: y 102; label 3 L: z 138-139; label 3 R: z 137-138) |
| C_002_1_1_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->9, 8->7, 9->8 (both sides) |
| C_002_1_1_4 | far_points | 6.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 6 R: 1 piece, 1 voxels, up to 34 mm) |
| C_002_2_7_2 | missing_frames | 3.0 | R | z | 140-140 | nothing marked | flag only: 1 gap (label 3 R: z 140) |
| C_002_2_7_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 63% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 51% of the others' L3, lowest slice +1 vs theirs |
| C_002_2_7_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 63% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 51% of the others' L3, lowest slice +1 vs theirs |
| C_002_2_7_5 | missing_frames | 4.0 | L | y | 92-92 | nothing marked | flag only: 1 gap (label 4 L: y 92) |
| C_002_2_16_2 | stray_points | 2.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 2 R: 1 piece, 2 voxels) |
| C_002_2_16_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 R: covers 40% of the others' L3, lowest slice +1 vs theirs |
| C_003_1_1_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 1 usable rater, < 3): anatomy suggests 7->9, 8->7, 9->8 (both sides) |
| C_003_2_8_1 | missing_frames | 2.0 | L | z | 148-150 | nothing marked | flag only: 1 gap (label 2 L: z 148-150) |
| C_004_2_8_2 | stray_points | 9.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 9 L: 1 piece, 1 voxels) |
| C_004_2_8_3 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.69), 8->7 (Dice 0.50), 9->8 (Dice 0.79) |
| C_004_2_8_3 | missing_frames | 2.0 | R | z | 150-150 | nothing marked | flag only: 2 gaps (label 2 R: z 150; label 7 R: z 133) |
| C_004_2_8_3 | missing_frames | 7.0 | R | z | 133-133 | nothing marked | flag only: 2 gaps (label 2 R: z 150; label 7 R: z 133) |
| C_004_2_8_5 | missing_nuclei | nan | nan | nan |  | nothing marked | deleted: missing 7 8 (7 nuclei) |
| C_004_2_8_7 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 67% of the others' L3, lowest slice +5 vs theirs; label 3 R: covers 70% of the others' L3, lowest slice +3 vs theirs |
| C_004_2_8_7 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 67% of the others' L3, lowest slice +5 vs theirs; label 3 R: covers 70% of the others' L3, lowest slice +3 vs theirs |
| C_004_2_16_2 | shifted_scan | nan | nan | nan |  | nothing marked | flag only: Dice 0.19 with the others' region, centre x +10, y -3, z -5 voxels |
| C_004_2_16_2 | far_points | 8.0 | L | nan |  | nothing marked | fixed: 14 voxels removed (label 8 L: 1 piece, 14 voxels, up to 12 mm) |
| C_004_2_16_2 | missing_frames | 3.0 | R | y | 101-101 | nothing marked | flag only: 1 gap (label 3 R: y 101) |
| C_005_2_8_4 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 70% of the others' L3, lowest slice +0 vs theirs |
| C_006_1_1_3 | stray_points | 6.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 6 R: 1 piece, 1 voxels) |
| C_006_2_8_2 | far_points | 8.0 | R | nan |  | nothing marked | fixed: 10 voxels removed (label 8 R: 2 pieces, 10 voxels, up to 39 mm) |
| C_006_2_8_7 | far_points | 4.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 4 L: 1 piece, 1 voxels, up to 27 mm) |
| C_006_2_8_7 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 53% of the others' L3, lowest slice +4 vs theirs; label 3 R: covers 51% of the others' L3, lowest slice +5 vs theirs |
| C_006_2_8_7 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 53% of the others' L3, lowest slice +4 vs theirs; label 3 R: covers 51% of the others' L3, lowest slice +5 vs theirs |
| C_008_1_2_2 | far_points | 8.0 | L | nan |  | nothing marked | fixed: 3 voxels removed (label 8 L: 1 piece, 1 voxels, up to 40 mm; label 9 L: 1 piece, 1 voxels, up to 25 mm; label 9 R: 1 piece, 1 voxels, up to 30 mm) |
| C_008_1_2_2 | far_points | 9.0 | L | nan |  | nothing marked | fixed: 3 voxels removed (label 8 L: 1 piece, 1 voxels, up to 40 mm; label 9 L: 1 piece, 1 voxels, up to 25 mm; label 9 R: 1 piece, 1 voxels, up to 30 mm) |
| C_008_1_2_2 | far_points | 9.0 | R | nan |  | nothing marked | fixed: 3 voxels removed (label 8 L: 1 piece, 1 voxels, up to 40 mm; label 9 L: 1 piece, 1 voxels, up to 25 mm; label 9 R: 1 piece, 1 voxels, up to 30 mm) |
| C_008_1_2_2 | stray_points | 2.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 2 L: 1 piece, 1 voxels) |
| C_008_2_8_6 | stray_points | 9.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 9 R: 1 piece, 1 voxels) |
| C_008_2_8_7 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 55% of the others' L3, lowest slice +5 vs theirs; label 3 R: covers 54% of the others' L3, lowest slice +4 vs theirs |
| C_008_2_8_7 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 55% of the others' L3, lowest slice +5 vs theirs; label 3 R: covers 54% of the others' L3, lowest slice +4 vs theirs |
| C_010_1_2_1 | far_points | 7.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 7 L: 1 piece, 1 voxels, up to 75 mm) |
| C_011_2_9_2 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->9, 9->7 (both sides) |
| C_011_2_9_3 | missing_frames | 3.0 | R | z | 135-135 | nothing marked | flag only: 5 gaps (label 3 R: z 135; label 3 R: z 137; label 8 L: z 134; label 8 R: z 134-135; label 9 L: y 93) |
| C_011_2_9_4 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->9, 9->7 (both sides) |
| C_012_2_9_2 | far_points | 9.0 | R | nan |  | nothing marked | fixed: 14 voxels removed (label 9 R: 1 piece, 14 voxels, up to 31 mm) |
| C_012_2_9_2 | stray_points | 2.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 2 R: 1 piece, 1 voxels) |
| C_012_2_9_3 | far_points | 8.0 | R | nan |  | nothing marked | fixed: 96 voxels removed (label 8 R: 1 piece, 96 voxels, up to 63 mm) |
| C_012_2_9_3 | stray_points | 5.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 5 R: 1 piece, 2 voxels) |
| C_012_2_9_3 | missing_frames | 2.0 | L | z | 133-133 | nothing marked | flag only: 3 gaps (label 2 L: z 133; label 6 L: y 94; label 8 L: z 133) |
| C_012_2_9_3 | missing_frames | 6.0 | L | y | 94-94 | nothing marked | flag only: 3 gaps (label 2 L: z 133; label 6 L: y 94; label 8 L: z 133) |
| C_012_2_9_3 | missing_frames | 8.0 | L | z | 133-133 | nothing marked | flag only: 3 gaps (label 2 L: z 133; label 6 L: y 94; label 8 L: z 133) |
| C_012_2_9_3 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 66% of the others' L3, lowest slice +3 vs theirs; label 3 R: covers 58% of the others' L3, lowest slice +6 vs theirs |
| C_012_2_9_3 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 66% of the others' L3, lowest slice +3 vs theirs; label 3 R: covers 58% of the others' L3, lowest slice +6 vs theirs |
| C_012_2_9_4 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 7->9 (Dice 0.39), 9->7 (Dice 0.34) |
| C_012_2_9_4 | far_points | 4.0 | R | nan |  | nothing marked | fixed: 27 voxels removed (label 4 R: 1 piece, 27 voxels, up to 21 mm) |
| C_012_2_9_4 | stray_points | 2.0 | R | nan |  | nothing marked | fixed: 4 voxels removed (label 2 R: 1 piece, 4 voxels) |
| C_016_1_3_1 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 8->9, 9->7 (both sides) |
| C_016_1_3_1 | missing_nuclei | nan | nan | nan |  | nothing marked | deleted: missing 7 (8 nuclei) |
| C_016_1_3_3 | far_points | 8.0 | R | nan |  | nothing marked | fixed: 15 voxels removed (label 8 R: 1 piece, 15 voxels, up to 22 mm) |
| C_016_1_3_4 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->9, 9->7 (both sides) |
| C_016_1_3_4 | far_points | 4.0 | R | nan |  | nothing marked | fixed: 71 voxels removed (label 4 R: 1 piece, 69 voxels, up to 62 mm; label 7 L: 1 piece, 1 voxels, up to 31 mm; label 7 R: 1 piece, 1 voxels, up to 36 mm) |
| C_016_1_3_4 | far_points | 7.0 | L | nan |  | nothing marked | fixed: 71 voxels removed (label 4 R: 1 piece, 69 voxels, up to 62 mm; label 7 L: 1 piece, 1 voxels, up to 31 mm; label 7 R: 1 piece, 1 voxels, up to 36 mm) |
| C_016_1_3_4 | far_points | 7.0 | R | nan |  | nothing marked | fixed: 71 voxels removed (label 4 R: 1 piece, 69 voxels, up to 62 mm; label 7 L: 1 piece, 1 voxels, up to 31 mm; label 7 R: 1 piece, 1 voxels, up to 36 mm) |
| C_016_1_3_4 | stray_points | 8.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 8 L: 1 piece, 1 voxels) |
| C_016_2_9_3 | missing_frames | 3.0 | R | x | 112-112 | nothing marked | flag only: 1 gap (label 3 R: x 112) |
| C_016_2_9_3 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 67% of the others' L3, lowest slice +1 vs theirs |
| C_016_2_9_4 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.57), 9->7 (Dice 0.53) |
| C_020_1_3_1 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 8->9, 9->8 (both sides) |
| C_020_1_3_4 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->9, 9->7 (both sides) |
| C_020_2_10_1 | far_points | 3.0 | L | nan |  | nothing marked | fixed: 11 voxels removed (label 3 L: 1 piece, 11 voxels, up to 32 mm) |
| C_020_2_10_1 | stray_points | 8.0 | L | nan |  | nothing marked | fixed: 3 voxels removed (label 8 L: 1 piece, 3 voxels) |
| C_020_2_10_2 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 9->1 (Dice 0.50), 10->9 (Dice 0.24), 11->7 (Dice 0.26) |
| C_020_2_10_2 | extra_nuclei | nan | nan | nan |  | nothing marked | not fixed (real nucleus, check by hand): label 10 (1538 vox) suggested 7 (missing) (left); 9 (right); label 11 (305 vox) suggested 9 (left); 7 (missing) (right) |
| C_020_2_10_2 | missing_nuclei | nan | nan | nan |  | nothing marked | not fixed (9 nuclei, some numbered outside 1-9: see extra_nuclei): missing 1 7; extra 10 11 (9 nuclei) |
| C_020_2_10_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 R: covers 64% of the others' L3, lowest slice +3 vs theirs |
| C_020_2_10_3 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 68% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 69% of the others' L3, lowest slice +0 vs theirs |
| C_020_2_10_3 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 68% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 69% of the others' L3, lowest slice +0 vs theirs |
| C_020_2_10_4 | far_points | 3.0 | L | nan |  | nothing marked | fixed: 8 voxels removed (label 3 L: 1 piece, 4 voxels, up to 68 mm; label 9 R: 1 piece, 4 voxels, up to 58 mm) |
| C_020_2_10_4 | far_points | 9.0 | R | nan |  | nothing marked | fixed: 8 voxels removed (label 3 L: 1 piece, 4 voxels, up to 68 mm; label 9 R: 1 piece, 4 voxels, up to 58 mm) |
| C_020_2_10_5 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.65), 9->7 (Dice 0.65) |
| C_020_2_10_5 | missing_frames | 1.0 | R | x | 99-99 | nothing marked | flag only: 1 gap (label 1 R: x 99) |
| C_022_1_3_4 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->5, 9->8 (both sides) |
| C_022_1_3_4 | extra_nuclei | nan | nan | nan |  | nothing marked | not fixed (real nucleus, check by hand): label 10 (191 vox) suggested 7 (both sides); label 11 (390 vox) suggested 9 (both sides) |
| C_022_1_3_4 | missing_nuclei | nan | nan | nan |  | nothing marked | not fixed (9 nuclei, some numbered outside 1-9: see extra_nuclei): missing 5 8; extra 10 11 (9 nuclei) |
| C_022_2_10_1 | stray_points | 4.0 | L | nan |  | nothing marked | fixed: 3 voxels removed (label 4 L: 2 pieces, 3 voxels) |
| C_022_2_10_1 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 61% of the others' L3, lowest slice -3 vs theirs; label 3 R: covers 69% of the others' L3, lowest slice -3 vs theirs |
| C_022_2_10_1 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 61% of the others' L3, lowest slice -3 vs theirs; label 3 R: covers 69% of the others' L3, lowest slice -3 vs theirs |
| C_022_2_10_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->8 (Dice 0.69), 8->9 (Dice 0.49), 9->7 (Dice 0.50) |
| C_022_2_10_4 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.73), 9->7 (Dice 0.67) |
| C_022_2_10_5 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.71), 8->7 (Dice 0.65), 9->8 (Dice 0.80) |
| C_023_2_10_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 69% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 67% of the others' L3, lowest slice +3 vs theirs |
| C_023_2_10_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 69% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 67% of the others' L3, lowest slice +3 vs theirs |
| C_024_1_3_1 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 8->9, 9->8 (both sides) |
| C_024_1_3_1 | missing_frames | 1.0 | R | y | 90-90 | nothing marked | flag only: 1 gap (label 1 R: y 90) |
| C_024_1_3_4 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->9, 9->7 (both sides) |
| C_024_2_10_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.52), 9->7 (Dice 0.55) |
| C_024_2_10_2 | missing_frames | 3.0 | L | y | 88-88 | nothing marked | flag only: 1 gap (label 3 L: y 88) |
| C_024_2_10_7 | far_points | 3.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 3 L: 1 piece, 1 voxels, up to 21 mm) |
| C_026_1_4_1 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->8 (Dice 0.84), 8->9 (Dice 0.70), 9->7 (Dice 0.64) |
| C_026_1_4_1 | far_points | 4.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 4 R: 1 piece, 1 voxels, up to 45 mm) |
| C_026_1_4_2 | stray_points | 9.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 9 L: 1 piece, 1 voxels) |
| C_026_1_4_3 | missing_frames | 2.0 | L | z | 129-129 | nothing marked | flag only: 1 gap (label 2 L: z 129) |
| C_026_1_4_4 | stray_points | 1.0 | L | nan |  | nothing marked | fixed: 24 voxels removed (label 1 L: 1 piece, 1 voxels; label 2 L: 2 pieces, 7 voxels; label 3 R: 2 pieces, 9 voxels; label 4 R: 1 piece, 1 voxels; label 7 R: 2 pieces, 6 voxels) |
| C_026_1_4_4 | stray_points | 2.0 | L | nan |  | nothing marked | fixed: 24 voxels removed (label 1 L: 1 piece, 1 voxels; label 2 L: 2 pieces, 7 voxels; label 3 R: 2 pieces, 9 voxels; label 4 R: 1 piece, 1 voxels; label 7 R: 2 pieces, 6 voxels) |
| C_026_1_4_4 | stray_points | 3.0 | R | nan |  | nothing marked | fixed: 24 voxels removed (label 1 L: 1 piece, 1 voxels; label 2 L: 2 pieces, 7 voxels; label 3 R: 2 pieces, 9 voxels; label 4 R: 1 piece, 1 voxels; label 7 R: 2 pieces, 6 voxels) |
| C_026_1_4_4 | stray_points | 4.0 | R | nan |  | nothing marked | fixed: 24 voxels removed (label 1 L: 1 piece, 1 voxels; label 2 L: 2 pieces, 7 voxels; label 3 R: 2 pieces, 9 voxels; label 4 R: 1 piece, 1 voxels; label 7 R: 2 pieces, 6 voxels) |
| C_026_1_4_4 | stray_points | 7.0 | R | nan |  | nothing marked | fixed: 24 voxels removed (label 1 L: 1 piece, 1 voxels; label 2 L: 2 pieces, 7 voxels; label 3 R: 2 pieces, 9 voxels; label 4 R: 1 piece, 1 voxels; label 7 R: 2 pieces, 6 voxels) |
| C_026_1_4_4 | missing_frames | 1.0 | L | y | 91-91 | nothing marked | flag only: 4 gaps (label 1 L: y 91; label 2 L: z 137; label 3 R: x 113; label 7 L: y 83) |
| C_026_1_4_4 | missing_frames | 2.0 | L | z | 137-137 | nothing marked | flag only: 4 gaps (label 1 L: y 91; label 2 L: z 137; label 3 R: x 113; label 7 L: y 83) |
| C_026_1_4_4 | missing_frames | 3.0 | R | x | 113-113 | nothing marked | flag only: 4 gaps (label 1 L: y 91; label 2 L: z 137; label 3 R: x 113; label 7 L: y 83) |
| C_026_1_4_4 | missing_frames | 7.0 | L | y | 83-83 | nothing marked | flag only: 4 gaps (label 1 L: y 91; label 2 L: z 137; label 3 R: x 113; label 7 L: y 83) |
| C_026_2_10_2 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 7->9 (Dice 0.51), 9->7 (Dice 0.48) |
| C_026_2_10_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 70% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 57% of the others' L3, lowest slice +4 vs theirs |
| C_026_2_10_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 70% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 57% of the others' L3, lowest slice +4 vs theirs |
| C_026_2_10_7 | stray_points | 5.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 5 R: 1 piece, 1 voxels) |
| C_027_1_4_4 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 68% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice +3 vs theirs |
| C_027_1_4_4 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 68% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice +3 vs theirs |
| C_027_2_11_5 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 57% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice +0 vs theirs |
| C_027_2_11_5 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 57% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice +0 vs theirs |
| C_028_1_4_1 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 8->9 (Dice 0.68), 9->8 (Dice 0.86) |
| C_028_1_4_3 | far_points | 5.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 5 R: 1 piece, 1 voxels, up to 104 mm) |
| C_028_1_4_4 | missing_frames | 2.0 | L | z | 142-142 | nothing marked | flag only: 5 gaps (label 2 L: z 142; label 2 R: z 142; label 3 L: y 96; label 7 L: y 95; label 7 L: y 97) |
| C_028_1_4_4 | missing_frames | 2.0 | R | z | 142-142 | nothing marked | flag only: 5 gaps (label 2 L: z 142; label 2 R: z 142; label 3 L: y 96; label 7 L: y 95; label 7 L: y 97) |
| C_028_1_4_4 | missing_frames | 3.0 | L | y | 96-96 | nothing marked | flag only: 5 gaps (label 2 L: z 142; label 2 R: z 142; label 3 L: y 96; label 7 L: y 95; label 7 L: y 97) |
| C_028_1_4_4 | missing_frames | 7.0 | L | y | 95-95 | nothing marked | flag only: 5 gaps (label 2 L: z 142; label 2 R: z 142; label 3 L: y 96; label 7 L: y 95; label 7 L: y 97) |
| C_028_1_4_4 | missing_frames | 7.0 | L | y | 97-97 | nothing marked | flag only: 5 gaps (label 2 L: z 142; label 2 R: z 142; label 3 L: y 96; label 7 L: y 95; label 7 L: y 97) |
| C_028_2_11_1 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.64), 9->7 (Dice 0.68) |
| C_028_2_11_2 | far_points | 3.0 | R | nan |  | nothing marked | fixed: 4 voxels removed (label 3 R: 1 piece, 4 voxels, up to 30 mm) |
| C_028_2_11_2 | missing_frames | 5.0 | L | y | 104-104 | nothing marked | flag only: 1 gap (label 5 L: y 104) |
| C_028_2_11_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 7->9 (Dice 0.44) |
| C_028_2_11_3 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 36% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 34% of the others' L3, lowest slice -1 vs theirs |
| C_028_2_11_3 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 36% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 34% of the others' L3, lowest slice -1 vs theirs |
| C_028_2_11_6 | far_points | 4.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 4 L: 1 piece, 1 voxels, up to 18 mm) |
| C_029_2_11_2 | missing_frames | 9.0 | L | x | 83-84 | nothing marked | flag only: 2 gaps (label 2 R: x 109; label 9 L: x 83-84) |
| C_029_2_11_6 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 70% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 67% of the others' L3, lowest slice +0 vs theirs |
| C_029_2_11_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 70% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 67% of the others' L3, lowest slice +0 vs theirs |
| C_030_1_4_1 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 8->9 (Dice 0.60), 9->8 (Dice 0.83) |
| C_030_1_4_4 | stray_points | 4.0 | L | nan |  | nothing marked | fixed: 6 voxels removed (label 4 L: 1 piece, 6 voxels) |
| C_030_1_4_4 | missing_frames | 3.0 | R | z | 128-128 | nothing marked | flag only: 1 gap (label 3 R: z 128) |
| C_030_1_4_4 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 55% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 51% of the others' L3, lowest slice -1 vs theirs |
| C_030_1_4_4 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 55% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 51% of the others' L3, lowest slice -1 vs theirs |
| C_030_2_11_1 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.60), 9->7 (Dice 0.61) |
| C_030_2_11_2 | far_points | 1.0 | L | nan |  | nothing marked | fixed: 9 voxels removed (label 1 L: 1 piece, 1 voxels, up to 62 mm; label 4 L: 2 pieces, 8 voxels, up to 27 mm) |
| C_030_2_11_2 | far_points | 4.0 | L | nan |  | nothing marked | fixed: 9 voxels removed (label 1 L: 1 piece, 1 voxels, up to 62 mm; label 4 L: 2 pieces, 8 voxels, up to 27 mm) |
| C_030_2_11_2 | missing_frames | 2.0 | L | y | 107-107 | nothing marked | flag only: 1 gap (label 2 L: y 107) |
| C_030_2_11_3 | missing_frames | 7.0 | R | z | 135-135 | nothing marked | flag only: 1 gap (label 7 R: z 135) |
| C_030_2_11_3 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 58% of the others' L3, lowest slice -2 vs theirs; label 3 R: covers 63% of the others' L3, lowest slice -2 vs theirs |
| C_030_2_11_3 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 58% of the others' L3, lowest slice -2 vs theirs; label 3 R: covers 63% of the others' L3, lowest slice -2 vs theirs |
| C_030_2_11_4 | far_points | 3.0 | L | nan |  | nothing marked | fixed: 8 voxels removed (label 3 L: 1 piece, 8 voxels, up to 32 mm) |
| C_030_2_11_7 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 8->9 (Dice 0.71), 9->8 (Dice 0.88) |
| C_030_2_11_7 | stray_points | 4.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 4 L: 1 piece, 1 voxels; label 4 R: 1 piece, 1 voxels) |
| C_030_2_11_7 | stray_points | 4.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 4 L: 1 piece, 1 voxels; label 4 R: 1 piece, 1 voxels) |
| C_031_1_4_4 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 52% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 59% of the others' L3, lowest slice +0 vs theirs |
| C_031_1_4_4 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 52% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 59% of the others' L3, lowest slice +0 vs theirs |
| C_032_1_5_1 | stray_points | 8.0 | L | nan |  | nothing marked | fixed: 27 voxels removed (label 8 L: 1 piece, 25 voxels; label 9 L: 1 piece, 2 voxels) |
| C_032_1_5_1 | stray_points | 9.0 | L | nan |  | nothing marked | fixed: 27 voxels removed (label 8 L: 1 piece, 25 voxels; label 9 L: 1 piece, 2 voxels) |
| C_032_1_5_1 | missing_frames | 3.0 | R | z | 145-145 | nothing marked | flag only: 1 gap (label 3 R: z 145) |
| C_032_1_5_1 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 R: covers 70% of the others' L3, lowest slice -1 vs theirs |
| C_032_1_5_2 | far_points | 2.0 | L | nan |  | nothing marked | fixed: 9 voxels removed (label 2 L: 1 piece, 1 voxels, up to 39 mm; label 3 L: 1 piece, 1 voxels, up to 22 mm; label 5 R: 3 pieces, 3 voxels, up to 25 mm; label 6 L: 1 piece, 1 voxels, up to 39 mm; label 9 L: 1 piece, 1 voxels, up to 17 mm; label 9 R: 2 pieces, 2 voxels, up to 20 mm) |
| C_032_1_5_2 | far_points | 3.0 | L | nan |  | nothing marked | fixed: 9 voxels removed (label 2 L: 1 piece, 1 voxels, up to 39 mm; label 3 L: 1 piece, 1 voxels, up to 22 mm; label 5 R: 3 pieces, 3 voxels, up to 25 mm; label 6 L: 1 piece, 1 voxels, up to 39 mm; label 9 L: 1 piece, 1 voxels, up to 17 mm; label 9 R: 2 pieces, 2 voxels, up to 20 mm) |
| C_032_1_5_2 | far_points | 5.0 | R | nan |  | nothing marked | fixed: 9 voxels removed (label 2 L: 1 piece, 1 voxels, up to 39 mm; label 3 L: 1 piece, 1 voxels, up to 22 mm; label 5 R: 3 pieces, 3 voxels, up to 25 mm; label 6 L: 1 piece, 1 voxels, up to 39 mm; label 9 L: 1 piece, 1 voxels, up to 17 mm; label 9 R: 2 pieces, 2 voxels, up to 20 mm) |
| C_032_1_5_2 | far_points | 6.0 | L | nan |  | nothing marked | fixed: 9 voxels removed (label 2 L: 1 piece, 1 voxels, up to 39 mm; label 3 L: 1 piece, 1 voxels, up to 22 mm; label 5 R: 3 pieces, 3 voxels, up to 25 mm; label 6 L: 1 piece, 1 voxels, up to 39 mm; label 9 L: 1 piece, 1 voxels, up to 17 mm; label 9 R: 2 pieces, 2 voxels, up to 20 mm) |
| C_032_1_5_2 | far_points | 9.0 | L | nan |  | nothing marked | fixed: 9 voxels removed (label 2 L: 1 piece, 1 voxels, up to 39 mm; label 3 L: 1 piece, 1 voxels, up to 22 mm; label 5 R: 3 pieces, 3 voxels, up to 25 mm; label 6 L: 1 piece, 1 voxels, up to 39 mm; label 9 L: 1 piece, 1 voxels, up to 17 mm; label 9 R: 2 pieces, 2 voxels, up to 20 mm) |
| C_032_1_5_2 | far_points | 9.0 | R | nan |  | nothing marked | fixed: 9 voxels removed (label 2 L: 1 piece, 1 voxels, up to 39 mm; label 3 L: 1 piece, 1 voxels, up to 22 mm; label 5 R: 3 pieces, 3 voxels, up to 25 mm; label 6 L: 1 piece, 1 voxels, up to 39 mm; label 9 L: 1 piece, 1 voxels, up to 17 mm; label 9 R: 2 pieces, 2 voxels, up to 20 mm) |
| C_032_1_5_2 | stray_points | 1.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 1 R: 1 piece, 1 voxels; label 9 R: 1 piece, 1 voxels) |
| C_032_1_5_2 | stray_points | 9.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 1 R: 1 piece, 1 voxels; label 9 R: 1 piece, 1 voxels) |
| C_032_1_5_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 55% of the others' L3, lowest slice +2 vs theirs; label 3 R: covers 42% of the others' L3, lowest slice +0 vs theirs |
| C_032_1_5_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 55% of the others' L3, lowest slice +2 vs theirs; label 3 R: covers 42% of the others' L3, lowest slice +0 vs theirs |
| C_032_1_5_4 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 35->9 (Dice 0.63) |
| C_032_1_5_4 | far_points | 2.0 | R | nan |  | nothing marked | fixed: 15 voxels removed (label 2 R: 1 piece, 15 voxels, up to 60 mm) |
| C_032_1_5_5 | far_points | 3.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 3 L: 1 piece, 1 voxels, up to 16 mm; label 5 R: 1 piece, 1 voxels, up to 44 mm) |
| C_032_1_5_5 | far_points | 5.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 3 L: 1 piece, 1 voxels, up to 16 mm; label 5 R: 1 piece, 1 voxels, up to 44 mm) |
| C_032_1_5_5 | stray_points | 9.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 9 L: 1 piece, 1 voxels) |
| C_032_1_5_6 | far_points | 4.0 | L | nan |  | nothing marked | fixed: 15 voxels removed (label 4 L: 3 pieces, 4 voxels, up to 30 mm; label 4 R: 1 piece, 1 voxels, up to 19 mm; label 5 L: 4 pieces, 8 voxels, up to 93 mm; label 5 R: 1 piece, 2 voxels, up to 50 mm) |
| C_032_1_5_6 | far_points | 4.0 | R | nan |  | nothing marked | fixed: 15 voxels removed (label 4 L: 3 pieces, 4 voxels, up to 30 mm; label 4 R: 1 piece, 1 voxels, up to 19 mm; label 5 L: 4 pieces, 8 voxels, up to 93 mm; label 5 R: 1 piece, 2 voxels, up to 50 mm) |
| C_032_1_5_6 | far_points | 5.0 | L | nan |  | nothing marked | fixed: 15 voxels removed (label 4 L: 3 pieces, 4 voxels, up to 30 mm; label 4 R: 1 piece, 1 voxels, up to 19 mm; label 5 L: 4 pieces, 8 voxels, up to 93 mm; label 5 R: 1 piece, 2 voxels, up to 50 mm) |
| C_032_1_5_6 | far_points | 5.0 | R | nan |  | nothing marked | fixed: 15 voxels removed (label 4 L: 3 pieces, 4 voxels, up to 30 mm; label 4 R: 1 piece, 1 voxels, up to 19 mm; label 5 L: 4 pieces, 8 voxels, up to 93 mm; label 5 R: 1 piece, 2 voxels, up to 50 mm) |
| C_032_1_5_6 | stray_points | 2.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 2 R: 1 piece, 2 voxels) |
| C_032_1_5_6 | missing_frames | 3.0 | R | z | 136-137 | nothing marked | flag only: 1 gap (label 3 R: z 136-137) |
| C_032_1_5_6 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 61% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 52% of the others' L3, lowest slice +1 vs theirs |
| C_032_1_5_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 61% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 52% of the others' L3, lowest slice +1 vs theirs |
| C_032_1_5_8 | far_points | 2.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 2 L: 1 piece, 1 voxels, up to 50 mm) |
| C_032_2_11_1 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.70), 9->7 (Dice 0.65) |
| C_032_2_11_7 | stray_points | 4.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 4 L: 1 piece, 1 voxels) |
| C_032_2_11_7 | incomplete | 1.0 | L | nan |  | nothing marked | flag only: label 1 L: not drawn (0 voxels, 127 on the other side); label 5 R: not drawn (0 voxels, 110 on the other side); label 7 L: not drawn (8 voxels, 122 on the other side); label 8 L: not drawn (0 voxels, 680 on the other side); label 9 R: not drawn (4 voxels, 301 on the other side) |
| C_032_2_11_7 | incomplete | 5.0 | R | nan |  | nothing marked | flag only: label 1 L: not drawn (0 voxels, 127 on the other side); label 5 R: not drawn (0 voxels, 110 on the other side); label 7 L: not drawn (8 voxels, 122 on the other side); label 8 L: not drawn (0 voxels, 680 on the other side); label 9 R: not drawn (4 voxels, 301 on the other side) |
| C_032_2_11_7 | incomplete | 7.0 | L | nan |  | nothing marked | flag only: label 1 L: not drawn (0 voxels, 127 on the other side); label 5 R: not drawn (0 voxels, 110 on the other side); label 7 L: not drawn (8 voxels, 122 on the other side); label 8 L: not drawn (0 voxels, 680 on the other side); label 9 R: not drawn (4 voxels, 301 on the other side) |
| C_032_2_11_7 | incomplete | 8.0 | L | nan |  | nothing marked | flag only: label 1 L: not drawn (0 voxels, 127 on the other side); label 5 R: not drawn (0 voxels, 110 on the other side); label 7 L: not drawn (8 voxels, 122 on the other side); label 8 L: not drawn (0 voxels, 680 on the other side); label 9 R: not drawn (4 voxels, 301 on the other side) |
| C_032_2_11_7 | incomplete | 9.0 | R | nan |  | nothing marked | flag only: label 1 L: not drawn (0 voxels, 127 on the other side); label 5 R: not drawn (0 voxels, 110 on the other side); label 7 L: not drawn (8 voxels, 122 on the other side); label 8 L: not drawn (0 voxels, 680 on the other side); label 9 R: not drawn (4 voxels, 301 on the other side) |
| C_035_1_5_7 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 62% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 62% of the others' L3, lowest slice -1 vs theirs |
| C_035_1_5_7 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 62% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 62% of the others' L3, lowest slice -1 vs theirs |
| C_035_2_12_3 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 R: covers 68% of the others' L3, lowest slice +1 vs theirs |
| C_036_1_5_3 | far_points | 3.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 3 R: 1 piece, 1 voxels, up to 49 mm) |
| C_036_1_5_3 | stray_points | 9.0 | R | nan |  | nothing marked | fixed: 19 voxels removed (label 9 R: 1 piece, 19 voxels) |
| C_036_1_5_7 | missing_frames | 5.0 | R | y | 97-98 | nothing marked | flag only: 1 gap (label 5 R: y 97-98) |
| C_036_2_12_3 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.81), 9->7 (Dice 0.80) |
| C_036_2_12_4 | far_points | 4.0 | L | nan |  | nothing marked | fixed: 6 voxels removed (label 4 L: 2 pieces, 6 voxels, up to 75 mm) |
| C_038_1_5_5 | far_points | 9.0 | L | nan |  | nothing marked | fixed: 3 voxels removed (label 9 L: 1 piece, 3 voxels, up to 14 mm) |
| C_040_1_6_2 | far_points | 5.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 5 L: 1 piece, 1 voxels, up to 20 mm) |
| C_040_1_6_2 | missing_frames | 3.0 | L | z | 142-142 | nothing marked | flag only: 3 gaps (label 3 L: z 142; label 3 R: z 142; label 8 L: y 93) |
| C_040_1_6_2 | missing_frames | 3.0 | R | z | 142-142 | nothing marked | flag only: 3 gaps (label 3 L: z 142; label 3 R: z 142; label 8 L: y 93) |
| C_040_1_6_2 | missing_frames | 8.0 | L | y | 93-93 | nothing marked | flag only: 3 gaps (label 3 L: z 142; label 3 R: z 142; label 8 L: y 93) |
| C_040_1_6_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 56% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 57% of the others' L3, lowest slice -0 vs theirs |
| C_040_1_6_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 56% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 57% of the others' L3, lowest slice -0 vs theirs |
| C_040_2_12_1 | far_points | 4.0 | L | nan |  | nothing marked | fixed: 39 voxels removed (label 4 L: 1 piece, 39 voxels, up to 48 mm) |
| C_040_2_12_3 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.77) |
| C_040_2_12_3 | missing_nuclei | nan | nan | nan |  | nothing marked | deleted: missing 7 (8 nuclei) |
| C_041_1_6_2 | stray_points | 8.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 8 R: 1 piece, 1 voxels) |
| C_041_1_6_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 59% of the others' L3, lowest slice +0 vs theirs |
| C_041_1_6_3 | far_points | 9.0 | R | nan |  | nothing marked | fixed: 16 voxels removed (label 9 R: 1 piece, 16 voxels, up to 28 mm) |
| C_041_2_13_1 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (relabelling would merge labels): 7->9 (Dice 0.58) |
| C_041_2_13_1 | far_points | 2.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 2 R: 1 piece, 1 voxels, up to 13 mm) |
| C_041_2_13_1 | stray_points | 5.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 5 L: 1 piece, 2 voxels) |
| C_041_2_13_1 | missing_frames | 5.0 | L | z | 129-129 | nothing marked | flag only: 2 gaps (label 5 L: z 129; label 8 L: y 109) |
| C_041_2_13_1 | missing_frames | 8.0 | L | y | 109-109 | nothing marked | flag only: 2 gaps (label 5 L: z 129; label 8 L: y 109) |
| C_041_2_13_1 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 67% of the others' L3, lowest slice +2 vs theirs |
| C_041_2_13_5 | far_points | 1.0 | L | nan |  | nothing marked | fixed: 21 voxels removed (label 1 L: 2 pieces, 2 voxels, up to 96 mm; label 1 R: 1 piece, 19 voxels, up to 25 mm) |
| C_041_2_13_5 | far_points | 1.0 | R | nan |  | nothing marked | fixed: 21 voxels removed (label 1 L: 2 pieces, 2 voxels, up to 96 mm; label 1 R: 1 piece, 19 voxels, up to 25 mm) |
| C_041_2_13_5 | stray_points | 1.0 | R | nan |  | nothing marked | fixed: 25 voxels removed (label 1 R: 2 pieces, 6 voxels; label 3 R: 1 piece, 3 voxels; label 5 L: 1 piece, 5 voxels; label 8 R: 1 piece, 11 voxels) |
| C_041_2_13_5 | stray_points | 3.0 | R | nan |  | nothing marked | fixed: 25 voxels removed (label 1 R: 2 pieces, 6 voxels; label 3 R: 1 piece, 3 voxels; label 5 L: 1 piece, 5 voxels; label 8 R: 1 piece, 11 voxels) |
| C_041_2_13_5 | stray_points | 5.0 | L | nan |  | nothing marked | fixed: 25 voxels removed (label 1 R: 2 pieces, 6 voxels; label 3 R: 1 piece, 3 voxels; label 5 L: 1 piece, 5 voxels; label 8 R: 1 piece, 11 voxels) |
| C_041_2_13_5 | stray_points | 8.0 | R | nan |  | nothing marked | fixed: 25 voxels removed (label 1 R: 2 pieces, 6 voxels; label 3 R: 1 piece, 3 voxels; label 5 L: 1 piece, 5 voxels; label 8 R: 1 piece, 11 voxels) |
| C_041_2_13_5 | missing_frames | 6.0 | L | z | 135-135 | nothing marked | flag only: 1 gap (label 6 L: z 135) |
| C_041_2_13_5 | incomplete | 7.0 | L | nan |  | nothing marked | flag only: label 7 L: not drawn (0 voxels, 122 on the other side); label 3 L: covers 55% of the others' L3, lowest slice -3 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice -3 vs theirs |
| C_041_2_13_5 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 7 L: not drawn (0 voxels, 122 on the other side); label 3 L: covers 55% of the others' L3, lowest slice -3 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice -3 vs theirs |
| C_041_2_13_5 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 7 L: not drawn (0 voxels, 122 on the other side); label 3 L: covers 55% of the others' L3, lowest slice -3 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice -3 vs theirs |
| C_041_2_13_6 | far_points | 9.0 | L | nan |  | nothing marked | fixed: 25 voxels removed (label 9 L: 1 piece, 25 voxels, up to 37 mm) |
| C_041_2_13_6 | stray_points | 4.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 4 L: 1 piece, 1 voxels) |
| C_041_2_13_6 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 63% of the others' L3, lowest slice +3 vs theirs; label 3 R: covers 70% of the others' L3, lowest slice +2 vs theirs |
| C_041_2_13_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 63% of the others' L3, lowest slice +3 vs theirs; label 3 R: covers 70% of the others' L3, lowest slice +2 vs theirs |
| C_042_1_6_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 51% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice +0 vs theirs |
| C_042_1_6_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 51% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 64% of the others' L3, lowest slice +0 vs theirs |
| C_042_2_13_1 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 64% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 63% of the others' L3, lowest slice +1 vs theirs |
| C_042_2_13_1 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 64% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 63% of the others' L3, lowest slice +1 vs theirs |
| C_042_2_13_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.65), 8->7 (Dice 0.44), 9->8 (Dice 0.86) |
| C_042_2_13_5 | stray_points | 3.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 3 L: 1 piece, 1 voxels) |
| C_042_2_13_5 | incomplete | 5.0 | R | nan |  | nothing marked | flag only: label 5 R: not drawn (0 voxels, 122 on the other side); label 3 L: covers 67% of the others' L3, lowest slice +1 vs theirs |
| C_042_2_13_5 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 5 R: not drawn (0 voxels, 122 on the other side); label 3 L: covers 67% of the others' L3, lowest slice +1 vs theirs |
| C_042_2_13_6 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 65% of the others' L3, lowest slice +0 vs theirs |
| C_043_1_6_3 | missing_frames | 1.0 | L | y | 90-90 | nothing marked | flag only: 1 gap (label 1 L: y 90) |
| C_045_1_6_2 | stray_points | 7.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 7 R: 1 piece, 2 voxels) |
| C_045_1_6_2 | missing_frames | 7.0 | R | z | 129-129 | nothing marked | flag only: 3 gaps (label 7 R: z 129; label 8 R: z 129; label 9 L: z 129) |
| C_045_1_6_2 | missing_frames | 8.0 | R | z | 129-129 | nothing marked | flag only: 3 gaps (label 7 R: z 129; label 8 R: z 129; label 9 L: z 129) |
| C_045_1_6_2 | missing_frames | 9.0 | L | z | 129-129 | nothing marked | flag only: 3 gaps (label 7 R: z 129; label 8 R: z 129; label 9 L: z 129) |
| C_045_2_13_1 | missing_frames | 9.0 | R | z | 127-127 | nothing marked | flag only: 1 gap (label 9 R: z 127) |
| C_045_2_13_1 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 62% of the others' L3, lowest slice -1 vs theirs |
| C_045_2_13_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->8 (Dice 0.82), 8->9 (Dice 0.62), 9->7 (Dice 0.51) |
| C_045_2_13_6 | missing_frames | 9.0 | L | y | 98-98 | nothing marked | flag only: 1 gap (label 9 L: y 98) |
| C_045_2_13_6 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 64% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 51% of the others' L3, lowest slice +1 vs theirs |
| C_045_2_13_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 64% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 51% of the others' L3, lowest slice +1 vs theirs |
| C_047_1_6_3 | far_points | 1.0 | R | nan |  | nothing marked | fixed: 16 voxels removed (label 1 R: 1 piece, 12 voxels, up to 18 mm; label 5 L: 1 piece, 4 voxels, up to 23 mm) |
| C_047_1_6_3 | far_points | 5.0 | L | nan |  | nothing marked | fixed: 16 voxels removed (label 1 R: 1 piece, 12 voxels, up to 18 mm; label 5 L: 1 piece, 4 voxels, up to 23 mm) |
| C_047_2_14_1 | far_points | 9.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 9 R: 1 piece, 1 voxels, up to 11 mm) |
| C_047_2_14_1 | stray_points | 5.0 | R | nan |  | nothing marked | fixed: 15 voxels removed (label 5 R: 1 piece, 1 voxels; label 9 L: 1 piece, 6 voxels; label 9 R: 1 piece, 8 voxels) |
| C_047_2_14_1 | stray_points | 9.0 | L | nan |  | nothing marked | fixed: 15 voxels removed (label 5 R: 1 piece, 1 voxels; label 9 L: 1 piece, 6 voxels; label 9 R: 1 piece, 8 voxels) |
| C_047_2_14_1 | stray_points | 9.0 | R | nan |  | nothing marked | fixed: 15 voxels removed (label 5 R: 1 piece, 1 voxels; label 9 L: 1 piece, 6 voxels; label 9 R: 1 piece, 8 voxels) |
| C_047_2_14_1 | missing_frames | 3.0 | L | y | 101-101 | nothing marked | flag only: 1 gap (label 3 L: y 101) |
| C_047_2_14_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.73), 9->7 (Dice 0.55), 10->8 (Dice 0.77) |
| C_047_2_14_2 | far_points | 7.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 7 R: 1 piece, 1 voxels, up to 11 mm) |
| C_047_2_14_2 | stray_points | 5.0 | R | nan |  | nothing marked | fixed: 15 voxels removed (label 5 R: 1 piece, 1 voxels; label 9 L: 1 piece, 6 voxels; label 9 R: 1 piece, 8 voxels) |
| C_047_2_14_2 | stray_points | 9.0 | L | nan |  | nothing marked | fixed: 15 voxels removed (label 5 R: 1 piece, 1 voxels; label 9 L: 1 piece, 6 voxels; label 9 R: 1 piece, 8 voxels) |
| C_047_2_14_2 | stray_points | 9.0 | R | nan |  | nothing marked | fixed: 15 voxels removed (label 5 R: 1 piece, 1 voxels; label 9 L: 1 piece, 6 voxels; label 9 R: 1 piece, 8 voxels) |
| C_047_2_14_2 | missing_frames | 3.0 | L | y | 101-101 | nothing marked | flag only: 1 gap (label 3 L: y 101) |
| C_047_2_14_5 | stray_points | 4.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 4 L: 1 piece, 2 voxels) |
| C_047_2_14_5 | missing_frames | 2.0 | R | y | 100-100 | nothing marked | flag only: 1 gap (label 2 R: y 100) |
| C_047_2_14_6 | far_points | 2.0 | L | nan |  | nothing marked | fixed: 11 voxels removed (label 2 L: 1 piece, 1 voxels, up to 70 mm; label 2 R: 2 pieces, 2 voxels, up to 21 mm; label 4 L: 1 piece, 1 voxels, up to 10 mm; label 8 R: 2 pieces, 7 voxels, up to 35 mm) |
| C_047_2_14_6 | far_points | 2.0 | R | nan |  | nothing marked | fixed: 11 voxels removed (label 2 L: 1 piece, 1 voxels, up to 70 mm; label 2 R: 2 pieces, 2 voxels, up to 21 mm; label 4 L: 1 piece, 1 voxels, up to 10 mm; label 8 R: 2 pieces, 7 voxels, up to 35 mm) |
| C_047_2_14_6 | far_points | 4.0 | L | nan |  | nothing marked | fixed: 11 voxels removed (label 2 L: 1 piece, 1 voxels, up to 70 mm; label 2 R: 2 pieces, 2 voxels, up to 21 mm; label 4 L: 1 piece, 1 voxels, up to 10 mm; label 8 R: 2 pieces, 7 voxels, up to 35 mm) |
| C_047_2_14_6 | far_points | 8.0 | R | nan |  | nothing marked | fixed: 11 voxels removed (label 2 L: 1 piece, 1 voxels, up to 70 mm; label 2 R: 2 pieces, 2 voxels, up to 21 mm; label 4 L: 1 piece, 1 voxels, up to 10 mm; label 8 R: 2 pieces, 7 voxels, up to 35 mm) |
| C_047_2_14_6 | missing_frames | 2.0 | L | y | 98-98 | nothing marked | flag only: 4 gaps (label 2 L: y 98; label 3 L: z 119; label 7 L: y 93; label 9 L: y 84) |
| C_047_2_14_6 | missing_frames | 3.0 | L | z | 119-119 | nothing marked | flag only: 4 gaps (label 2 L: y 98; label 3 L: z 119; label 7 L: y 93; label 9 L: y 84) |
| C_047_2_14_6 | missing_frames | 7.0 | L | y | 93-93 | nothing marked | flag only: 4 gaps (label 2 L: y 98; label 3 L: z 119; label 7 L: y 93; label 9 L: y 84) |
| C_047_2_14_6 | missing_frames | 9.0 | L | y | 84-84 | nothing marked | flag only: 4 gaps (label 2 L: y 98; label 3 L: z 119; label 7 L: y 93; label 9 L: y 84) |
| C_047_2_14_6 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 60% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 70% of the others' L3, lowest slice -1 vs theirs |
| C_047_2_14_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 60% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 70% of the others' L3, lowest slice -1 vs theirs |
| C_048_1_6_3 | stray_points | 1.0 | R | nan |  | nothing marked | fixed: 4 voxels removed (label 1 R: 1 piece, 1 voxels; label 7 R: 1 piece, 3 voxels) |
| C_048_1_6_3 | stray_points | 7.0 | R | nan |  | nothing marked | fixed: 4 voxels removed (label 1 R: 1 piece, 1 voxels; label 7 R: 1 piece, 3 voxels) |
| C_048_1_6_3 | missing_frames | 8.0 | L | x | 80-80 | nothing marked | flag only: 1 gap (label 8 L: x 80) |
| C_048_2_14_1 | far_points | 6.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 6 L: 1 piece, 1 voxels, up to 20 mm) |
| C_048_2_14_1 | stray_points | 1.0 | R | nan |  | nothing marked | fixed: 8 voxels removed (label 1 R: 2 pieces, 8 voxels) |
| C_048_2_14_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.88), 8->7 (Dice 0.69), 9->8 (Dice 0.89) |
| C_048_2_14_2 | far_points | 6.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 6 L: 1 piece, 1 voxels, up to 20 mm) |
| C_048_2_14_2 | stray_points | 1.0 | R | nan |  | nothing marked | fixed: 8 voxels removed (label 1 R: 2 pieces, 8 voxels) |
| C_048_2_14_5 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 8->7 (Dice 0.64), 9->8 (Dice 0.76), 10->9 (Dice 0.68) |
| C_048_2_14_5 | stray_points | 3.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 3 L: 1 piece, 1 voxels; label 7 L: 1 piece, 1 voxels) |
| C_048_2_14_5 | stray_points | 7.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 3 L: 1 piece, 1 voxels; label 7 L: 1 piece, 1 voxels) |
| C_048_2_14_5 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 R: covers 58% of the others' L3, lowest slice +1 vs theirs |
| C_048_2_14_6 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (relabelling would merge labels): 8->7 (Dice 0.50) |
| C_048_2_14_6 | stray_points | 8.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 8 R: 1 piece, 1 voxels) |
| C_048_2_14_6 | missing_frames | 3.0 | R | z | 140-140 | nothing marked | flag only: 2 gaps (label 3 R: z 140; label 5 L: x 79) |
| C_048_2_14_6 | missing_frames | 5.0 | L | x | 79-79 | nothing marked | flag only: 2 gaps (label 3 R: z 140; label 5 L: x 79) |
| C_048_2_14_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 R: covers 66% of the others' L3, lowest slice +0 vs theirs |
| C_049_1_7_1 | far_points | 3.0 | R | nan |  | nothing marked | fixed: 13 voxels removed (label 3 R: 1 piece, 2 voxels, up to 13 mm; label 5 L: 1 piece, 10 voxels, up to 32 mm; label 5 R: 1 piece, 1 voxels, up to 136 mm) |
| C_049_1_7_1 | far_points | 5.0 | L | nan |  | nothing marked | fixed: 13 voxels removed (label 3 R: 1 piece, 2 voxels, up to 13 mm; label 5 L: 1 piece, 10 voxels, up to 32 mm; label 5 R: 1 piece, 1 voxels, up to 136 mm) |
| C_049_1_7_1 | far_points | 5.0 | R | nan |  | nothing marked | fixed: 13 voxels removed (label 3 R: 1 piece, 2 voxels, up to 13 mm; label 5 L: 1 piece, 10 voxels, up to 32 mm; label 5 R: 1 piece, 1 voxels, up to 136 mm) |
| C_049_1_7_2 | missing_frames | 3.0 | L | z | 136-136 | nothing marked | flag only: 2 gaps (label 3 L: z 136; label 3 R: z 135) |
| C_049_1_7_2 | missing_frames | 3.0 | R | z | 135-135 | nothing marked | flag only: 2 gaps (label 3 L: z 136; label 3 R: z 135) |
| C_049_1_7_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 50% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 54% of the others' L3, lowest slice +1 vs theirs |
| C_049_1_7_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 50% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 54% of the others' L3, lowest slice +1 vs theirs |
| C_049_1_7_3 | far_points | 3.0 | R | nan |  | nothing marked | fixed: 41 voxels removed (label 3 R: 1 piece, 41 voxels, up to 45 mm) |
| C_049_1_7_3 | stray_points | 5.0 | L | nan |  | nothing marked | fixed: 6 voxels removed (label 5 L: 3 pieces, 3 voxels; label 7 R: 1 piece, 3 voxels) |
| C_049_1_7_3 | stray_points | 7.0 | R | nan |  | nothing marked | fixed: 6 voxels removed (label 5 L: 3 pieces, 3 voxels; label 7 R: 1 piece, 3 voxels) |
| C_049_1_7_3 | missing_frames | 3.0 | L | y | 107-107 | nothing marked | flag only: 2 gaps (label 3 L: y 107; label 5 L: z 129) |
| C_049_1_7_3 | missing_frames | 5.0 | L | z | 129-129 | nothing marked | flag only: 2 gaps (label 3 L: y 107; label 5 L: z 129) |
| C_049_1_7_4 | far_points | 1.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 1 R: 1 piece, 1 voxels, up to 143 mm) |
| C_049_1_7_4 | stray_points | 5.0 | R | nan |  | nothing marked | fixed: 6 voxels removed (label 5 R: 1 piece, 6 voxels) |
| C_049_1_7_4 | missing_frames | 5.0 | L | z | 127-127 | nothing marked | flag only: 1 gap (label 5 L: z 127) |
| C_049_1_7_5 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.52), 8->7 (Dice 0.54), 9->8 (Dice 0.80) |
| C_049_1_7_5 | far_points | 1.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 1 R: 1 piece, 1 voxels, up to 39 mm) |
| C_049_1_7_5 | missing_frames | 8.0 | R | y | 106-106 | nothing marked | flag only: 1 gap (label 8 R: y 106) |
| C_049_1_7_5 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 24% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 30% of the others' L3, lowest slice -1 vs theirs |
| C_049_1_7_5 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 24% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 30% of the others' L3, lowest slice -1 vs theirs |
| C_049_2_14_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.61), 8->7 (Dice 0.37), 9->8 (Dice 0.78) |
| C_049_2_14_2 | far_points | 4.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 4 L: 1 piece, 1 voxels, up to 23 mm) |
| C_049_2_14_2 | stray_points | 2.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 2 R: 1 piece, 1 voxels; label 9 L: 1 piece, 1 voxels) |
| C_049_2_14_2 | stray_points | 9.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 2 R: 1 piece, 1 voxels; label 9 L: 1 piece, 1 voxels) |
| C_049_2_14_4 | far_points | 5.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 5 L: 1 piece, 1 voxels, up to 11 mm) |
| C_049_2_14_5 | stray_points | 3.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 3 L: 1 piece, 1 voxels) |
| C_049_2_14_6 | stray_points | 8.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 8 L: 1 piece, 1 voxels) |
| C_049_2_14_6 | missing_frames | 3.0 | L | z | 138-138 | nothing marked | flag only: 4 gaps (label 3 L: z 138; label 3 R: z 139; label 4 R: x 114; label 7 R: z 131) |
| C_049_2_14_6 | missing_frames | 3.0 | R | z | 139-139 | nothing marked | flag only: 4 gaps (label 3 L: z 138; label 3 R: z 139; label 4 R: x 114; label 7 R: z 131) |
| C_049_2_14_6 | missing_frames | 4.0 | R | x | 114-114 | nothing marked | flag only: 4 gaps (label 3 L: z 138; label 3 R: z 139; label 4 R: x 114; label 7 R: z 131) |
| C_049_2_14_6 | missing_frames | 7.0 | R | z | 131-131 | nothing marked | flag only: 4 gaps (label 3 L: z 138; label 3 R: z 139; label 4 R: x 114; label 7 R: z 131) |
| C_049_2_14_6 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 55% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 53% of the others' L3, lowest slice +2 vs theirs |
| C_049_2_14_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 55% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 53% of the others' L3, lowest slice +2 vs theirs |
| C_050_1_7_2 | missing_frames | 3.0 | L | z | 118-118 | nothing marked | flag only: 2 gaps (label 3 L: z 118; label 3 R: z 119) |
| C_050_1_7_2 | missing_frames | 3.0 | R | z | 119-119 | nothing marked | flag only: 2 gaps (label 3 L: z 118; label 3 R: z 119) |
| C_050_1_7_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 56% of the others' L3, lowest slice +2 vs theirs; label 3 R: covers 53% of the others' L3, lowest slice +0 vs theirs |
| C_050_1_7_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 56% of the others' L3, lowest slice +2 vs theirs; label 3 R: covers 53% of the others' L3, lowest slice +0 vs theirs |
| C_050_1_7_5 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 7->9 (Dice 0.34), 9->7 (Dice 0.35) |
| C_050_1_7_5 | stray_points | 2.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 2 R: 1 piece, 2 voxels) |
| C_050_1_7_5 | missing_frames | 7.0 | L | z | 122-122 | nothing marked | flag only: 2 gaps (label 7 L: z 122; label 7 R: z 122) |
| C_050_1_7_5 | missing_frames | 7.0 | R | z | 122-122 | nothing marked | flag only: 2 gaps (label 7 L: z 122; label 7 R: z 122) |
| C_050_1_7_5 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 58% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 55% of the others' L3, lowest slice -2 vs theirs |
| C_050_1_7_5 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 58% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 55% of the others' L3, lowest slice -2 vs theirs |
| C_050_2_7_4 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 1 usable rater, < 3): anatomy suggests 7->8, 8->7 (both sides) |
| C_051_1_7_1 | far_points | 5.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 5 L: 1 piece, 2 voxels, up to 25 mm) |
| C_051_1_7_2 | missing_frames | 3.0 | L | z | 125-126 | nothing marked | flag only: 2 gaps (label 3 L: z 125-126; label 3 R: z 129) |
| C_051_1_7_2 | missing_frames | 3.0 | R | z | 129-129 | nothing marked | flag only: 2 gaps (label 3 L: z 125-126; label 3 R: z 129) |
| C_051_1_7_2 | incomplete | 5.0 | L | nan |  | nothing marked | flag only: label 5 L: not drawn (0 voxels, 72 on the other side); label 3 L: covers 55% of the others' L3, lowest slice +2 vs theirs; label 3 R: covers 61% of the others' L3, lowest slice +2 vs theirs |
| C_051_1_7_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 5 L: not drawn (0 voxels, 72 on the other side); label 3 L: covers 55% of the others' L3, lowest slice +2 vs theirs; label 3 R: covers 61% of the others' L3, lowest slice +2 vs theirs |
| C_051_1_7_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 5 L: not drawn (0 voxels, 72 on the other side); label 3 L: covers 55% of the others' L3, lowest slice +2 vs theirs; label 3 R: covers 61% of the others' L3, lowest slice +2 vs theirs |
| C_051_1_7_5 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.34), 8->7 (Dice 0.53), 9->8 (Dice 0.77) |
| C_051_1_7_5 | far_points | 4.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 4 R: 1 piece, 1 voxels, up to 48 mm) |
| C_051_1_7_5 | stray_points | 4.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 4 R: 1 piece, 1 voxels) |
| C_051_1_7_5 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 62% of the others' L3, lowest slice -2 vs theirs |
| C_052_1_7_1 | far_points | 4.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 4 L: 1 piece, 2 voxels, up to 73 mm) |
| C_052_1_7_1 | missing_frames | 2.0 | L | y | 108-108 | nothing marked | flag only: 1 gap (label 2 L: y 108) |
| C_052_1_7_2 | missing_frames | 3.0 | L | z | 119-119 | nothing marked | flag only: 2 gaps (label 3 L: z 119; label 3 R: z 122-123) |
| C_052_1_7_2 | missing_frames | 3.0 | R | z | 122-123 | nothing marked | flag only: 2 gaps (label 3 L: z 119; label 3 R: z 122-123) |
| C_052_1_7_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 54% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 51% of the others' L3, lowest slice +0 vs theirs |
| C_052_1_7_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 54% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 51% of the others' L3, lowest slice +0 vs theirs |
| C_052_1_7_5 | far_points | 7.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 7 R: 1 piece, 1 voxels, up to 21 mm) |
| C_052_1_7_6 | stray_points | 1.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 1 R: 1 piece, 1 voxels) |
| C_052_1_7_6 | missing_frames | 3.0 | L | y | 103-104 | nothing marked | flag only: 2 gaps (label 3 L: y 103-104; label 3 R: y 104) |
| C_052_1_7_6 | missing_frames | 3.0 | R | y | 104-104 | nothing marked | flag only: 2 gaps (label 3 L: y 103-104; label 3 R: y 104) |
| C_053_2_14_1 | missing_frames | 6.0 | L | x | 85-85 | nothing marked | flag only: 3 gaps (label 6 L: x 85; label 6 L: z 132; label 6 R: z 132) |
| C_053_2_14_1 | missing_frames | 6.0 | L | z | 132-132 | nothing marked | flag only: 3 gaps (label 6 L: x 85; label 6 L: z 132; label 6 R: z 132) |
| C_053_2_14_1 | missing_frames | 6.0 | R | z | 132-132 | nothing marked | flag only: 3 gaps (label 6 L: x 85; label 6 L: z 132; label 6 R: z 132) |
| C_053_2_14_2 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (relabelling would merge labels): 9->8 (Dice 0.78), 10->9 (Dice 0.68) |
| C_053_2_14_2 | extra_nuclei | nan | nan | nan |  | nothing marked | not fixed (real nucleus, check by hand): label 10 (592 vox) suggested 9 (both sides) |
| C_053_2_14_2 | stray_points | 4.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 4 L: 1 piece, 1 voxels; label 5 L: 1 piece, 1 voxels) |
| C_053_2_14_2 | stray_points | 5.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 4 L: 1 piece, 1 voxels; label 5 L: 1 piece, 1 voxels) |
| C_053_2_14_2 | missing_frames | 8.0 | R | z | 135-135 | nothing marked | flag only: 1 gap (label 8 R: z 135) |
| C_053_2_14_2 | incomplete | 8.0 | L | nan |  | nothing marked | flag only: label 8 L: not drawn (2 voxels, 117 on the other side); label 3 L: covers 70% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 62% of the others' L3, lowest slice +0 vs theirs |
| C_053_2_14_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 8 L: not drawn (2 voxels, 117 on the other side); label 3 L: covers 70% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 62% of the others' L3, lowest slice +0 vs theirs |
| C_053_2_14_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 8 L: not drawn (2 voxels, 117 on the other side); label 3 L: covers 70% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 62% of the others' L3, lowest slice +0 vs theirs |
| C_053_2_14_5 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 68% of the others' L3, lowest slice +0 vs theirs |
| C_053_2_14_6 | missing_nuclei | nan | nan | nan |  | nothing marked | deleted: missing 3 4 5 9 (5 nuclei) |
| C_054_1_7_1 | far_points | 2.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 2 L: 1 piece, 1 voxels, up to 31 mm) |
| C_054_1_7_2 | far_points | 2.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 2 L: 1 piece, 1 voxels, up to 32 mm) |
| C_054_1_7_2 | missing_frames | 3.0 | L | z | 133-133 | nothing marked | flag only: 1 gap (label 3 L: z 133) |
| C_054_1_7_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 57% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 45% of the others' L3, lowest slice +0 vs theirs |
| C_054_1_7_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 57% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 45% of the others' L3, lowest slice +0 vs theirs |
| C_054_1_7_5 | missing_frames | 2.0 | R | y | 108-108 | nothing marked | flag only: 1 gap (label 2 R: y 108) |
| C_054_1_7_5 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 61% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 53% of the others' L3, lowest slice -1 vs theirs |
| C_054_1_7_5 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 61% of the others' L3, lowest slice -1 vs theirs; label 3 R: covers 53% of the others' L3, lowest slice -1 vs theirs |
| C_054_1_7_6 | missing_frames | 5.0 | R | x | 117-117 | nothing marked | flag only: 1 gap (label 5 R: x 117) |
| C_055_2_14_1 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 64% of the others' L3, lowest slice +4 vs theirs; label 3 R: covers 63% of the others' L3, lowest slice +4 vs theirs |
| C_055_2_14_1 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 64% of the others' L3, lowest slice +4 vs theirs; label 3 R: covers 63% of the others' L3, lowest slice +4 vs theirs |
| C_055_2_14_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.66), 8->7 (Dice 0.58), 9->8 (Dice 0.82) |
| C_055_2_14_2 | stray_points | 4.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 4 R: 1 piece, 1 voxels; label 7 L: 1 piece, 1 voxels) |
| C_055_2_14_2 | stray_points | 7.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 4 R: 1 piece, 1 voxels; label 7 L: 1 piece, 1 voxels) |
| C_055_2_14_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 70% of the others' L3, lowest slice -3 vs theirs |
| C_055_2_14_4 | far_points | 8.0 | L | nan |  | nothing marked | fixed: 24 voxels removed (label 8 L: 3 pieces, 7 voxels, up to 40 mm; label 8 R: 13 pieces, 17 voxels, up to 76 mm) |
| C_055_2_14_4 | far_points | 8.0 | R | nan |  | nothing marked | fixed: 24 voxels removed (label 8 L: 3 pieces, 7 voxels, up to 40 mm; label 8 R: 13 pieces, 17 voxels, up to 76 mm) |
| C_055_2_14_5 | stray_points | 9.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 9 L: 1 piece, 1 voxels) |
| C_055_2_14_6 | far_points | 2.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 2 L: 1 piece, 1 voxels, up to 12 mm; label 7 R: 1 piece, 1 voxels, up to 11 mm) |
| C_055_2_14_6 | far_points | 7.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 2 L: 1 piece, 1 voxels, up to 12 mm; label 7 R: 1 piece, 1 voxels, up to 11 mm) |
| C_055_2_14_6 | stray_points | 9.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 9 R: 1 piece, 2 voxels) |
| C_055_2_14_6 | missing_frames | 3.0 | L | z | 110-110 | nothing marked | flag only: 2 gaps (label 3 L: z 110; label 3 R: z 109) |
| C_055_2_14_6 | missing_frames | 3.0 | R | z | 109-109 | nothing marked | flag only: 2 gaps (label 3 L: z 110; label 3 R: z 109) |
| C_055_2_14_6 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 57% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 67% of the others' L3, lowest slice -1 vs theirs |
| C_055_2_14_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 57% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 67% of the others' L3, lowest slice -1 vs theirs |
| G_001_2_16_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 1 usable rater, < 3): anatomy suggests 9->7 (left) |
| G_001_2_16_3 | extra_nuclei | nan | nan | nan |  | nothing marked | not fixed (real nucleus, check by hand): label 10 (1143 vox) suggested 8 (missing) (both sides); label 11 (486 vox) suggested 9 (both sides) |
| G_001_2_16_3 | missing_nuclei | nan | nan | nan |  | nothing marked | not fixed (9 nuclei, some numbered outside 1-9: see extra_nuclei): missing 7 8; extra 10 11 (9 nuclei) |
| G_001_2_16_3 | far_points | 3.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 3 L: 1 piece, 2 voxels, up to 11 mm) |
| G_001_2_16_3 | stray_points | 2.0 | L | nan |  | nothing marked | fixed: 8 voxels removed (label 2 L: 1 piece, 1 voxels; label 6 R: 1 piece, 1 voxels; label 9 L: 1 piece, 1 voxels; label 9 R: 2 pieces, 5 voxels) |
| G_001_2_16_3 | stray_points | 6.0 | R | nan |  | nothing marked | fixed: 8 voxels removed (label 2 L: 1 piece, 1 voxels; label 6 R: 1 piece, 1 voxels; label 9 L: 1 piece, 1 voxels; label 9 R: 2 pieces, 5 voxels) |
| G_001_2_16_3 | stray_points | 9.0 | L | nan |  | nothing marked | fixed: 8 voxels removed (label 2 L: 1 piece, 1 voxels; label 6 R: 1 piece, 1 voxels; label 9 L: 1 piece, 1 voxels; label 9 R: 2 pieces, 5 voxels) |
| G_001_2_16_3 | stray_points | 9.0 | R | nan |  | nothing marked | fixed: 8 voxels removed (label 2 L: 1 piece, 1 voxels; label 6 R: 1 piece, 1 voxels; label 9 L: 1 piece, 1 voxels; label 9 R: 2 pieces, 5 voxels) |
| G_001_2_16_3 | missing_frames | 2.0 | R | z | 145-145 | nothing marked | flag only: 2 gaps (label 2 R: z 145; label 9 R: z 131) |
| G_001_2_16_3 | missing_frames | 9.0 | R | z | 131-131 | nothing marked | flag only: 2 gaps (label 2 R: z 145; label 9 R: z 131) |
| G_002_1_9_2 | stray_points | 5.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 5 L: 2 pieces, 2 voxels) |
| G_002_1_9_3 | missing_frames | 3.0 | R | z | 147-147 | nothing marked | flag only: 2 gaps (label 3 R: z 147; label 8 R: z 131) |
| G_002_1_9_3 | missing_frames | 8.0 | R | z | 131-131 | nothing marked | flag only: 2 gaps (label 3 R: z 147; label 8 R: z 131) |
| G_002_1_9_4 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 7->9 (Dice 0.57), 9->7 (Dice 0.41) |
| G_002_1_9_4 | far_points | 2.0 | R | nan |  | nothing marked | fixed: 5 voxels removed (label 2 R: 1 piece, 5 voxels, up to 19 mm) |
| G_002_1_9_4 | stray_points | 3.0 | L | nan |  | nothing marked | fixed: 19 voxels removed (label 3 L: 1 piece, 6 voxels; label 4 R: 1 piece, 13 voxels) |
| G_002_1_9_4 | stray_points | 4.0 | R | nan |  | nothing marked | fixed: 19 voxels removed (label 3 L: 1 piece, 6 voxels; label 4 R: 1 piece, 13 voxels) |
| G_002_2_16_3 | far_points | 3.0 | R | nan |  | nothing marked | fixed: 1 voxels removed (label 3 R: 1 piece, 1 voxels, up to 19 mm) |
| G_003_1_10_1 | far_points | 1.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 1 L: 1 piece, 1 voxels, up to 25 mm) |
| G_003_1_10_1 | missing_frames | 2.0 | R | y | 100-100 | nothing marked | flag only: 2 gaps (label 2 R: y 100; label 2 R: z 143) |
| G_003_1_10_1 | missing_frames | 2.0 | R | z | 143-143 | nothing marked | flag only: 2 gaps (label 2 R: y 100; label 2 R: z 143) |
| G_003_1_10_1 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 66% of the others' L3, lowest slice +3 vs theirs; label 3 R: covers 56% of the others' L3, lowest slice +1 vs theirs |
| G_003_1_10_1 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 66% of the others' L3, lowest slice +3 vs theirs; label 3 R: covers 56% of the others' L3, lowest slice +1 vs theirs |
| G_003_1_10_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.58), 9->7 (Dice 0.49) |
| G_003_1_10_2 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 R: covers 62% of the others' L3, lowest slice +2 vs theirs |
| G_003_1_10_7 | far_points | 4.0 | L | nan |  | nothing marked | fixed: 4 voxels removed (label 4 L: 1 piece, 4 voxels, up to 29 mm) |
| G_003_1_10_7 | stray_points | 1.0 | R | nan |  | nothing marked | fixed: 5 voxels removed (label 1 R: 1 piece, 1 voxels; label 2 R: 1 piece, 1 voxels; label 4 L: 1 piece, 2 voxels; label 9 L: 1 piece, 1 voxels) |
| G_003_1_10_7 | stray_points | 2.0 | R | nan |  | nothing marked | fixed: 5 voxels removed (label 1 R: 1 piece, 1 voxels; label 2 R: 1 piece, 1 voxels; label 4 L: 1 piece, 2 voxels; label 9 L: 1 piece, 1 voxels) |
| G_003_1_10_7 | stray_points | 4.0 | L | nan |  | nothing marked | fixed: 5 voxels removed (label 1 R: 1 piece, 1 voxels; label 2 R: 1 piece, 1 voxels; label 4 L: 1 piece, 2 voxels; label 9 L: 1 piece, 1 voxels) |
| G_003_1_10_7 | stray_points | 9.0 | L | nan |  | nothing marked | fixed: 5 voxels removed (label 1 R: 1 piece, 1 voxels; label 2 R: 1 piece, 1 voxels; label 4 L: 1 piece, 2 voxels; label 9 L: 1 piece, 1 voxels) |
| G_004_1_11_1 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.68), 9->7 (Dice 0.56) |
| G_004_1_11_4 | far_points | 4.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 4 L: 1 piece, 1 voxels, up to 20 mm) |
| G_004_1_11_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 R: covers 68% of the others' L3, lowest slice +1 vs theirs |
| G_004_1_11_7 | stray_points | 3.0 | L | nan |  | nothing marked | fixed: 13 voxels removed (label 3 L: 1 piece, 1 voxels; label 7 R: 1 piece, 1 voxels; label 8 L: 1 piece, 11 voxels) |
| G_004_1_11_7 | stray_points | 7.0 | R | nan |  | nothing marked | fixed: 13 voxels removed (label 3 L: 1 piece, 1 voxels; label 7 R: 1 piece, 1 voxels; label 8 L: 1 piece, 11 voxels) |
| G_004_1_11_7 | stray_points | 8.0 | L | nan |  | nothing marked | fixed: 13 voxels removed (label 3 L: 1 piece, 1 voxels; label 7 R: 1 piece, 1 voxels; label 8 L: 1 piece, 11 voxels) |
| G_006_1_12_1 | far_points | 1.0 | L | nan |  | nothing marked | fixed: 7 voxels removed (label 1 L: 2 pieces, 6 voxels, up to 116 mm; label 8 L: 1 piece, 1 voxels, up to 10 mm) |
| G_006_1_12_1 | far_points | 8.0 | L | nan |  | nothing marked | fixed: 7 voxels removed (label 1 L: 2 pieces, 6 voxels, up to 116 mm; label 8 L: 1 piece, 1 voxels, up to 10 mm) |
| G_006_1_12_2 | far_points | 1.0 | R | nan |  | nothing marked | fixed: 7 voxels removed (label 1 R: 1 piece, 3 voxels, up to 34 mm; label 4 R: 1 piece, 4 voxels, up to 33 mm) |
| G_006_1_12_2 | far_points | 4.0 | R | nan |  | nothing marked | fixed: 7 voxels removed (label 1 R: 1 piece, 3 voxels, up to 34 mm; label 4 R: 1 piece, 4 voxels, up to 33 mm) |
| G_006_1_12_2 | stray_points | 8.0 | L | nan |  | nothing marked | fixed: 3 voxels removed (label 8 L: 1 piece, 2 voxels; label 9 R: 1 piece, 1 voxels) |
| G_006_1_12_2 | stray_points | 9.0 | R | nan |  | nothing marked | fixed: 3 voxels removed (label 8 L: 1 piece, 2 voxels; label 9 R: 1 piece, 1 voxels) |
| G_006_1_12_2 | missing_frames | 7.0 | L | z | 128-129 | nothing marked | flag only: 1 gap (label 7 L: z 128-129) |
| G_006_1_12_3 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.65) |
| G_006_1_12_3 | missing_nuclei | nan | nan | nan |  | nothing marked | deleted: missing 7 8 (7 nuclei) |
| G_007_1_13_1 | far_points | 5.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 5 L: 1 piece, 1 voxels, up to 11 mm) |
| G_007_1_13_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 5->8 (Dice 0.79), 7->5 (Dice 0.74), 8->9 (Dice 0.72), 9->7 (Dice 0.60) |
| G_007_1_13_2 | stray_points | 9.0 | R | nan |  | nothing marked | fixed: 8 voxels removed (label 9 R: 1 piece, 8 voxels) |
| G_007_1_13_3 | far_points | 2.0 | L | nan |  | nothing marked | fixed: 3 voxels removed (label 2 L: 3 pieces, 3 voxels, up to 91 mm) |
| G_007_1_13_3 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 R: covers 66% of the others' L3, lowest slice -1 vs theirs |
| G_007_1_13_6 | stray_points | 3.0 | L | nan |  | nothing marked | fixed: 12 voxels removed (label 3 L: 2 pieces, 12 voxels) |
| G_007_1_13_6 | missing_frames | 5.0 | L | y | 98-98 | nothing marked | flag only: 1 gap (label 5 L: y 98) |
| G_007_1_13_6 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 63% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 59% of the others' L3, lowest slice +2 vs theirs |
| G_007_1_13_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 63% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 59% of the others' L3, lowest slice +2 vs theirs |
| G_007_2_12_1 | far_points | 2.0 | R | nan |  | nothing marked | fixed: 5 voxels removed (label 2 R: 1 piece, 5 voxels, up to 74 mm) |
| G_007_2_12_3 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 9->8 (Dice 0.83) |
| G_007_2_12_3 | missing_nuclei | nan | nan | nan |  | nothing marked | deleted: missing 9 (8 nuclei) |
| G_008_1_14_1 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.63), 8->7 (Dice 0.66), 9->8 (Dice 0.87) |
| G_008_1_14_1 | far_points | 3.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 3 R: 1 piece, 1 voxels, up to 27 mm; label 7 R: 1 piece, 1 voxels, up to 11 mm) |
| G_008_1_14_1 | far_points | 7.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 3 R: 1 piece, 1 voxels, up to 27 mm; label 7 R: 1 piece, 1 voxels, up to 11 mm) |
| G_008_1_14_1 | stray_points | 3.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 3 L: 1 piece, 1 voxels) |
| G_008_1_14_1 | missing_frames | 4.0 | L | x | 89-89 | nothing marked | flag only: 1 gap (label 4 L: x 89) |
| G_008_1_14_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.77), 8->7 (Dice 0.81), 9->8 (Dice 0.91) |
| G_008_1_14_2 | far_points | 3.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 3 R: 1 piece, 1 voxels, up to 27 mm; label 7 R: 1 piece, 1 voxels, up to 11 mm) |
| G_008_1_14_2 | far_points | 7.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 3 R: 1 piece, 1 voxels, up to 27 mm; label 7 R: 1 piece, 1 voxels, up to 11 mm) |
| G_008_1_14_2 | stray_points | 3.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 3 L: 1 piece, 1 voxels) |
| G_008_1_14_2 | missing_frames | 4.0 | L | x | 89-89 | nothing marked | flag only: 1 gap (label 4 L: x 89) |
| G_008_1_14_3 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 57% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 61% of the others' L3, lowest slice +0 vs theirs |
| G_008_1_14_3 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 57% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 61% of the others' L3, lowest slice +0 vs theirs |
| G_008_1_14_4 | far_points | 1.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 1 L: 1 piece, 1 voxels, up to 111 mm; label 4 L: 1 piece, 1 voxels, up to 36 mm) |
| G_008_1_14_4 | far_points | 4.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 1 L: 1 piece, 1 voxels, up to 111 mm; label 4 L: 1 piece, 1 voxels, up to 36 mm) |
| G_008_1_14_6 | missing_frames | 3.0 | L | z | 132-133 | nothing marked | flag only: 2 gaps (label 3 L: z 132-133; label 3 R: z 132-133) |
| G_008_1_14_6 | missing_frames | 3.0 | R | z | 132-133 | nothing marked | flag only: 2 gaps (label 3 L: z 132-133; label 3 R: z 132-133) |
| G_008_1_14_6 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 58% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 57% of the others' L3, lowest slice +1 vs theirs |
| G_008_1_14_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 58% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 57% of the others' L3, lowest slice +1 vs theirs |
| G_008_2_13_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->8 (Dice 0.76), 8->7 (Dice 0.47) |
| G_008_2_13_6 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 51% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 58% of the others' L3, lowest slice +0 vs theirs |
| G_008_2_13_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 51% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 58% of the others' L3, lowest slice +0 vs theirs |
| G_009_1_15_1 | shifted_scan | nan | nan | nan |  | nothing marked | flag only: Dice 0.02 with the others' region, centre x +1, y -2, z -12 voxels |
| G_009_1_15_1 | missing_nuclei | nan | nan | nan |  | nothing marked | deleted: missing 1 2 3 4 6 7 8 9 (1 nuclei) |
| G_009_1_15_2 | stray_points | 9.0 | L | nan |  | nothing marked | fixed: 3 voxels removed (label 9 L: 1 piece, 3 voxels) |
| G_009_1_15_3 | far_points | 2.0 | R | nan |  | nothing marked | fixed: 6 voxels removed (label 2 R: 1 piece, 1 voxels, up to 113 mm; label 4 L: 1 piece, 1 voxels, up to 37 mm; label 4 R: 1 piece, 1 voxels, up to 58 mm; label 5 L: 1 piece, 1 voxels, up to 48 mm; label 5 R: 2 pieces, 2 voxels, up to 91 mm) |
| G_009_1_15_3 | far_points | 4.0 | L | nan |  | nothing marked | fixed: 6 voxels removed (label 2 R: 1 piece, 1 voxels, up to 113 mm; label 4 L: 1 piece, 1 voxels, up to 37 mm; label 4 R: 1 piece, 1 voxels, up to 58 mm; label 5 L: 1 piece, 1 voxels, up to 48 mm; label 5 R: 2 pieces, 2 voxels, up to 91 mm) |
| G_009_1_15_3 | far_points | 4.0 | R | nan |  | nothing marked | fixed: 6 voxels removed (label 2 R: 1 piece, 1 voxels, up to 113 mm; label 4 L: 1 piece, 1 voxels, up to 37 mm; label 4 R: 1 piece, 1 voxels, up to 58 mm; label 5 L: 1 piece, 1 voxels, up to 48 mm; label 5 R: 2 pieces, 2 voxels, up to 91 mm) |
| G_009_1_15_3 | far_points | 5.0 | L | nan |  | nothing marked | fixed: 6 voxels removed (label 2 R: 1 piece, 1 voxels, up to 113 mm; label 4 L: 1 piece, 1 voxels, up to 37 mm; label 4 R: 1 piece, 1 voxels, up to 58 mm; label 5 L: 1 piece, 1 voxels, up to 48 mm; label 5 R: 2 pieces, 2 voxels, up to 91 mm) |
| G_009_1_15_3 | far_points | 5.0 | R | nan |  | nothing marked | fixed: 6 voxels removed (label 2 R: 1 piece, 1 voxels, up to 113 mm; label 4 L: 1 piece, 1 voxels, up to 37 mm; label 4 R: 1 piece, 1 voxels, up to 58 mm; label 5 L: 1 piece, 1 voxels, up to 48 mm; label 5 R: 2 pieces, 2 voxels, up to 91 mm) |
| G_009_1_15_5 | far_points | 3.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 3 L: 1 piece, 1 voxels, up to 47 mm; label 4 R: 1 piece, 1 voxels, up to 43 mm) |
| G_009_1_15_5 | far_points | 4.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 3 L: 1 piece, 1 voxels, up to 47 mm; label 4 R: 1 piece, 1 voxels, up to 43 mm) |
| G_009_1_15_5 | stray_points | 9.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 9 L: 1 piece, 1 voxels) |
| G_009_2_14_2 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 8->9 (Dice 0.69), 9->8 (Dice 0.85) |
| G_009_2_14_2 | stray_points | 4.0 | L | nan |  | nothing marked | fixed: 3 voxels removed (label 4 L: 1 piece, 1 voxels; label 4 R: 1 piece, 1 voxels; label 9 L: 1 piece, 1 voxels) |
| G_009_2_14_2 | stray_points | 4.0 | R | nan |  | nothing marked | fixed: 3 voxels removed (label 4 L: 1 piece, 1 voxels; label 4 R: 1 piece, 1 voxels; label 9 L: 1 piece, 1 voxels) |
| G_009_2_14_2 | stray_points | 9.0 | L | nan |  | nothing marked | fixed: 3 voxels removed (label 4 L: 1 piece, 1 voxels; label 4 R: 1 piece, 1 voxels; label 9 L: 1 piece, 1 voxels) |
| G_009_2_14_2 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 70% of the others' L3, lowest slice +0 vs theirs |
| G_009_2_14_3 | missing_frames | 1.0 | L | y | 111-111 | nothing marked | flag only: 4 gaps (label 1 L: y 111; label 1 R: z 132; label 2 L: z 127; label 7 R: x 106) |
| G_009_2_14_3 | missing_frames | 1.0 | R | z | 132-132 | nothing marked | flag only: 4 gaps (label 1 L: y 111; label 1 R: z 132; label 2 L: z 127; label 7 R: x 106) |
| G_009_2_14_3 | missing_frames | 2.0 | L | z | 127-127 | nothing marked | flag only: 4 gaps (label 1 L: y 111; label 1 R: z 132; label 2 L: z 127; label 7 R: x 106) |
| G_009_2_14_3 | missing_frames | 7.0 | R | x | 106-106 | nothing marked | flag only: 4 gaps (label 1 L: y 111; label 1 R: z 132; label 2 L: z 127; label 7 R: x 106) |
| G_009_2_14_3 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 56% of the others' L3, lowest slice +5 vs theirs; label 3 R: covers 45% of the others' L3, lowest slice +6 vs theirs |
| G_009_2_14_3 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 56% of the others' L3, lowest slice +5 vs theirs; label 3 R: covers 45% of the others' L3, lowest slice +6 vs theirs |
| G_009_2_14_6 | stray_points | 5.0 | L | nan |  | nothing marked | fixed: 5 voxels removed (label 5 L: 1 piece, 5 voxels) |
| G_009_2_14_6 | missing_frames | 3.0 | L | z | 131-131 | nothing marked | flag only: 2 gaps (label 3 L: z 131; label 3 R: z 131) |
| G_009_2_14_6 | missing_frames | 3.0 | R | z | 131-131 | nothing marked | flag only: 2 gaps (label 3 L: z 131; label 3 R: z 131) |
| G_009_2_14_6 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 66% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 63% of the others' L3, lowest slice +1 vs theirs |
| G_009_2_14_6 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 66% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 63% of the others' L3, lowest slice +1 vs theirs |
| G_010_1_15_1 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.64), 9->7 (Dice 0.58) |
| G_010_1_15_1 | far_points | 2.0 | R | nan |  | nothing marked | fixed: 9 voxels removed (label 2 R: 1 piece, 9 voxels, up to 19 mm) |
| G_010_1_15_1 | missing_frames | 4.0 | L | z | 117-117 | nothing marked | flag only: 2 gaps (label 4 L: z 117; label 8 R: z 135) |
| G_010_1_15_1 | missing_frames | 8.0 | R | z | 135-135 | nothing marked | flag only: 2 gaps (label 4 L: z 117; label 8 R: z 135) |
| G_010_1_15_1 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 52% of the others' L3, lowest slice +1 vs theirs |
| G_010_1_15_2 | far_points | 9.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 9 L: 1 piece, 1 voxels, up to 122 mm) |
| G_010_1_15_3 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.56), 9->7 (Dice 0.44) |
| G_010_1_15_4 | missing_frames | 1.0 | R | y | 104-104 | nothing marked | flag only: 2 gaps (label 1 R: y 104; label 3 L: y 100) |
| G_010_1_15_4 | missing_frames | 3.0 | L | y | 100-100 | nothing marked | flag only: 2 gaps (label 1 R: y 104; label 3 L: y 100) |
| G_010_1_15_4 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 69% of the others' L3, lowest slice -0 vs theirs |
| G_010_1_15_5 | far_points | 2.0 | L | nan |  | nothing marked | fixed: 19 voxels removed (label 2 L: 1 piece, 1 voxels, up to 35 mm; label 2 R: 2 pieces, 2 voxels, up to 21 mm; label 3 L: 1 piece, 1 voxels, up to 13 mm; label 3 R: 2 pieces, 2 voxels, up to 22 mm; label 7 L: 1 piece, 1 voxels, up to 13 mm; label 7 R: 2 pieces, 2 voxels, up to 31 mm; label 8 L: 2 pieces, 5 voxels, up to 33 mm; label 8 R: 2 pieces, 5 voxels, up to 32 mm) |
| G_010_1_15_5 | far_points | 2.0 | R | nan |  | nothing marked | fixed: 19 voxels removed (label 2 L: 1 piece, 1 voxels, up to 35 mm; label 2 R: 2 pieces, 2 voxels, up to 21 mm; label 3 L: 1 piece, 1 voxels, up to 13 mm; label 3 R: 2 pieces, 2 voxels, up to 22 mm; label 7 L: 1 piece, 1 voxels, up to 13 mm; label 7 R: 2 pieces, 2 voxels, up to 31 mm; label 8 L: 2 pieces, 5 voxels, up to 33 mm; label 8 R: 2 pieces, 5 voxels, up to 32 mm) |
| G_010_1_15_5 | far_points | 3.0 | L | nan |  | nothing marked | fixed: 19 voxels removed (label 2 L: 1 piece, 1 voxels, up to 35 mm; label 2 R: 2 pieces, 2 voxels, up to 21 mm; label 3 L: 1 piece, 1 voxels, up to 13 mm; label 3 R: 2 pieces, 2 voxels, up to 22 mm; label 7 L: 1 piece, 1 voxels, up to 13 mm; label 7 R: 2 pieces, 2 voxels, up to 31 mm; label 8 L: 2 pieces, 5 voxels, up to 33 mm; label 8 R: 2 pieces, 5 voxels, up to 32 mm) |
| G_010_1_15_5 | far_points | 3.0 | R | nan |  | nothing marked | fixed: 19 voxels removed (label 2 L: 1 piece, 1 voxels, up to 35 mm; label 2 R: 2 pieces, 2 voxels, up to 21 mm; label 3 L: 1 piece, 1 voxels, up to 13 mm; label 3 R: 2 pieces, 2 voxels, up to 22 mm; label 7 L: 1 piece, 1 voxels, up to 13 mm; label 7 R: 2 pieces, 2 voxels, up to 31 mm; label 8 L: 2 pieces, 5 voxels, up to 33 mm; label 8 R: 2 pieces, 5 voxels, up to 32 mm) |
| G_010_1_15_5 | far_points | 7.0 | L | nan |  | nothing marked | fixed: 19 voxels removed (label 2 L: 1 piece, 1 voxels, up to 35 mm; label 2 R: 2 pieces, 2 voxels, up to 21 mm; label 3 L: 1 piece, 1 voxels, up to 13 mm; label 3 R: 2 pieces, 2 voxels, up to 22 mm; label 7 L: 1 piece, 1 voxels, up to 13 mm; label 7 R: 2 pieces, 2 voxels, up to 31 mm; label 8 L: 2 pieces, 5 voxels, up to 33 mm; label 8 R: 2 pieces, 5 voxels, up to 32 mm) |
| G_010_1_15_5 | far_points | 7.0 | R | nan |  | nothing marked | fixed: 19 voxels removed (label 2 L: 1 piece, 1 voxels, up to 35 mm; label 2 R: 2 pieces, 2 voxels, up to 21 mm; label 3 L: 1 piece, 1 voxels, up to 13 mm; label 3 R: 2 pieces, 2 voxels, up to 22 mm; label 7 L: 1 piece, 1 voxels, up to 13 mm; label 7 R: 2 pieces, 2 voxels, up to 31 mm; label 8 L: 2 pieces, 5 voxels, up to 33 mm; label 8 R: 2 pieces, 5 voxels, up to 32 mm) |
| G_010_1_15_5 | far_points | 8.0 | L | nan |  | nothing marked | fixed: 19 voxels removed (label 2 L: 1 piece, 1 voxels, up to 35 mm; label 2 R: 2 pieces, 2 voxels, up to 21 mm; label 3 L: 1 piece, 1 voxels, up to 13 mm; label 3 R: 2 pieces, 2 voxels, up to 22 mm; label 7 L: 1 piece, 1 voxels, up to 13 mm; label 7 R: 2 pieces, 2 voxels, up to 31 mm; label 8 L: 2 pieces, 5 voxels, up to 33 mm; label 8 R: 2 pieces, 5 voxels, up to 32 mm) |
| G_010_1_15_5 | far_points | 8.0 | R | nan |  | nothing marked | fixed: 19 voxels removed (label 2 L: 1 piece, 1 voxels, up to 35 mm; label 2 R: 2 pieces, 2 voxels, up to 21 mm; label 3 L: 1 piece, 1 voxels, up to 13 mm; label 3 R: 2 pieces, 2 voxels, up to 22 mm; label 7 L: 1 piece, 1 voxels, up to 13 mm; label 7 R: 2 pieces, 2 voxels, up to 31 mm; label 8 L: 2 pieces, 5 voxels, up to 33 mm; label 8 R: 2 pieces, 5 voxels, up to 32 mm) |
| G_012_1_15_1 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.54), 9->7 (Dice 0.54) |
| G_012_1_15_1 | missing_frames | 2.0 | R | x | 100-100 | nothing marked | flag only: 1 gap (label 2 R: x 100) |
| G_012_1_15_1 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 65% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 62% of the others' L3, lowest slice +0 vs theirs |
| G_012_1_15_1 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 65% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 62% of the others' L3, lowest slice +0 vs theirs |
| G_012_1_15_3 | swapped_labels | nan | nan | nan |  | nothing marked | fixed: relabelled 7->9 (Dice 0.63), 9->7 (Dice 0.59) |
| G_012_1_15_3 | stray_points | 7.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 7 L: 1 piece, 1 voxels) |
| G_012_1_15_5 | far_points | 4.0 | R | nan |  | nothing marked | fixed: 8 voxels removed (label 4 R: 2 pieces, 5 voxels, up to 51 mm; label 8 L: 1 piece, 1 voxels, up to 18 mm; label 9 L: 1 piece, 1 voxels, up to 43 mm; label 9 R: 1 piece, 1 voxels, up to 12 mm) |
| G_012_1_15_5 | far_points | 8.0 | L | nan |  | nothing marked | fixed: 8 voxels removed (label 4 R: 2 pieces, 5 voxels, up to 51 mm; label 8 L: 1 piece, 1 voxels, up to 18 mm; label 9 L: 1 piece, 1 voxels, up to 43 mm; label 9 R: 1 piece, 1 voxels, up to 12 mm) |
| G_012_1_15_5 | far_points | 9.0 | L | nan |  | nothing marked | fixed: 8 voxels removed (label 4 R: 2 pieces, 5 voxels, up to 51 mm; label 8 L: 1 piece, 1 voxels, up to 18 mm; label 9 L: 1 piece, 1 voxels, up to 43 mm; label 9 R: 1 piece, 1 voxels, up to 12 mm) |
| G_012_1_15_5 | far_points | 9.0 | R | nan |  | nothing marked | fixed: 8 voxels removed (label 4 R: 2 pieces, 5 voxels, up to 51 mm; label 8 L: 1 piece, 1 voxels, up to 18 mm; label 9 L: 1 piece, 1 voxels, up to 43 mm; label 9 R: 1 piece, 1 voxels, up to 12 mm) |
| G_012_1_15_5 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 70% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 69% of the others' L3, lowest slice +1 vs theirs |
| G_012_1_15_5 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 70% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 69% of the others' L3, lowest slice +1 vs theirs |
| G_013_1_15_1 | shifted_scan | nan | nan | nan |  | nothing marked | flag only: Dice 0.05 with the others' region, centre x -0, y -3, z -8 voxels |
| G_013_1_15_1 | missing_nuclei | nan | nan | nan |  | nothing marked | deleted: missing 2 3 4 7 8 9 (3 nuclei) |
| G_013_1_15_2 | far_points | 9.0 | L | nan |  | nothing marked | fixed: 3 voxels removed (label 9 L: 1 piece, 3 voxels, up to 23 mm) |
| G_013_1_15_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 7->9 (Dice 0.46), 9->7 (Dice 0.35) |
| G_013_1_15_3 | missing_frames | 4.0 | R | z | 110-110 | nothing marked | flag only: 1 gap (label 4 R: z 110) |
| G_013_1_15_5 | far_points | 3.0 | L | nan |  | nothing marked | fixed: 3 voxels removed (label 3 L: 1 piece, 1 voxels, up to 23 mm; label 3 R: 1 piece, 2 voxels, up to 15 mm) |
| G_013_1_15_5 | far_points | 3.0 | R | nan |  | nothing marked | fixed: 3 voxels removed (label 3 L: 1 piece, 1 voxels, up to 23 mm; label 3 R: 1 piece, 2 voxels, up to 15 mm) |
| G_014_1_15_1 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 7->9 (Dice 0.31) |
| G_014_1_15_1 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 45% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 50% of the others' L3, lowest slice +2 vs theirs |
| G_014_1_15_1 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 45% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 50% of the others' L3, lowest slice +2 vs theirs |
| G_014_1_15_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 7->9 (Dice 0.52), 9->7 (Dice 0.42) |
| G_014_1_15_3 | missing_frames | 2.0 | L | z | 128-128 | nothing marked | flag only: 1 gap (label 2 L: z 128) |
| G_014_1_15_5 | far_points | 7.0 | R | nan |  | nothing marked | fixed: 41 voxels removed (label 7 R: 1 piece, 41 voxels, up to 52 mm) |
| G_014_1_15_5 | stray_points | 3.0 | L | nan |  | nothing marked | fixed: 4 voxels removed (label 3 L: 2 pieces, 3 voxels; label 8 L: 1 piece, 1 voxels) |
| G_014_1_15_5 | stray_points | 8.0 | L | nan |  | nothing marked | fixed: 4 voxels removed (label 3 L: 2 pieces, 3 voxels; label 8 L: 1 piece, 1 voxels) |
| G_014_1_15_5 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 R: covers 66% of the others' L3, lowest slice +1 vs theirs |
| G_015_1_15_1 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (Dice too low to relabel): 7->9 (Dice 0.48) |
| G_015_1_15_1 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 64% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 60% of the others' L3, lowest slice +1 vs theirs |
| G_015_1_15_1 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 64% of the others' L3, lowest slice +1 vs theirs; label 3 R: covers 60% of the others' L3, lowest slice +1 vs theirs |
| G_015_1_15_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (relabelling would merge labels): 7->9 (Dice 0.63) |
| G_015_1_15_3 | missing_frames | 2.0 | R | z | 115-115 | nothing marked | flag only: 1 gap (label 2 R: z 115) |
| G_015_1_15_5 | missing_nuclei | nan | nan | nan |  | nothing marked | deleted: missing 7 8 (7 nuclei) |
| G_016_1_15_1 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->9, 9->7 (left) |
| G_016_1_15_1 | incomplete | 3.0 | L | nan |  | nothing marked | flag only: label 3 L: covers 43% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 40% of the others' L3, lowest slice +0 vs theirs |
| G_016_1_15_1 | incomplete | 3.0 | R | nan |  | nothing marked | flag only: label 3 L: covers 43% of the others' L3, lowest slice +0 vs theirs; label 3 R: covers 40% of the others' L3, lowest slice +0 vs theirs |
| G_016_1_15_3 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->9, 9->7 (both sides) |
| G_016_1_15_5 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->9, 9->7 (both sides) |
| G_016_1_15_5 | far_points | 4.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 4 R: 1 piece, 1 voxels, up to 27 mm; label 7 R: 1 piece, 1 voxels, up to 22 mm) |
| G_016_1_15_5 | far_points | 7.0 | R | nan |  | nothing marked | fixed: 2 voxels removed (label 4 R: 1 piece, 1 voxels, up to 27 mm; label 7 R: 1 piece, 1 voxels, up to 22 mm) |
| G_016_1_15_5 | missing_frames | 3.0 | R | x | 105-105 | nothing marked | flag only: 1 gap (label 3 R: x 105) |
| G_017_1_16_1 | far_points | 2.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 2 L: 1 piece, 1 voxels, up to 37 mm; label 6 L: 1 piece, 1 voxels, up to 26 mm) |
| G_017_1_16_1 | far_points | 6.0 | L | nan |  | nothing marked | fixed: 2 voxels removed (label 2 L: 1 piece, 1 voxels, up to 37 mm; label 6 L: 1 piece, 1 voxels, up to 26 mm) |
| G_017_1_16_1 | missing_frames | 3.0 | R | y | 90-90 | nothing marked | flag only: 1 gap (label 3 R: y 90) |
| G_018_1_16_2 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 3->9, 7->8, 8->3, 9->7 (both sides) |
| G_018_1_16_2 | far_points | 2.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 2 L: 1 piece, 1 voxels, up to 113 mm) |
| G_018_1_16_2 | missing_frames | 3.0 | L | y | 114-114 | nothing marked | flag only: 1 gap (label 3 L: y 114) |
| G_019_1_16_2 | swapped_labels | nan | nan | nan |  | nothing marked | not fixed (only 2 usable raters, < 3): anatomy suggests 7->8, 8->9, 9->7 (left); 3->8, 7->3, 8->9, 9->7 (right) |
| G_019_1_16_2 | far_points | 1.0 | L | nan |  | nothing marked | fixed: 1 voxels removed (label 1 L: 1 piece, 1 voxels, up to 28 mm) |
| G_019_1_16_2 | missing_frames | 3.0 | L | y | 107-107 | nothing marked | flag only: 2 gaps (label 3 L: y 107; label 3 R: y 107) |
| G_019_1_16_2 | missing_frames | 3.0 | R | y | 107-107 | nothing marked | flag only: 2 gaps (label 3 L: y 107; label 3 R: y 107) |
| G_019_1_16_3 | incomplete | 1.0 | L | nan |  | nothing marked | flag only: label 1 L: not drawn (0 voxels, 39 on the other side) |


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
