# Never to be modified by an AI

Structure of the Analysis part of the project.
Here, we start with raw data with many different issues, and we make it slowly but surely more usable.

General rules  
- DATA/DELINEATION_DATA (raw data) is never modified.
- The viewer shows the files as they are on disk and never alters them. It may also show the original version of a fixed file, labelled as such.
- A delineation is deleted only when no fix can make it usable


# Initial problems and `build_clean_data.py`

The data downloaded from the Google Drive is mislabeled, a mess, some of it is garbage etc...
To even be able to start considering further problems, we need a good base to start work on.

## Problems list

-  files are not named correctly : the name does not follow DOCUMENTATION/given_documents/naming.md
-  wrong file extension: the file is not a real .nii.gz
-  duplicate files : same rater, same scan
-  files are scans, not delineations
-  The file is not stored in RAS orientation, or not on the expected 192×224×224 grid at 1 mm.

## Solution

The `build_clean_data.py` file takes in the file structure of the google drive that are in DELINEATION_DATA.
It makes a DELINEATION_CLEAN folder.
Organises it the following way:
  all the delineations are put in a folder corresponding to their scan (so one folder for each C/G ID, session number combination). 
Raters who have no delineations are removed and the other raters are renumbered accordingly.
We make a dataframe which has the following columns:
index, filepath, scantype(G or C), delineationID, session number, raterID

How each problem is fixed :
- Naming: the name is corrected if all the information is in the old name (or known from the team: NAME_FIXES) 
- Extension: converted to .nii.gz if the content is a readable NIfTI. Otherwise not copied.
- Duplicates: if two files are identical voxel by voxel, only one is kept, we fo prefer the most complete one.
- Scans instead of delineations: not copied.
- If the file is not RAS, it rearranges the voxels into RAS order. The delineation itself is unchanged, only the storage order changes.

The build_clean_data.py file also takes the team's own delineations in DATA/completed_personal_delineation (flat folder, files named SUBJECTID_SESSION_<firstname>_manual_seg.nii.gz). They go through the same checks and are placed in DELINEATION_CLEAN like the others, as raters of a separate group 99 (one rater per first name, numbered in alphabetical order). This folder is never modified.

Report: RESULTS/build_clean_data_report.csv explains clearly what happened to each raw file:
kept or not copied, which problem, what was done (name corrected, old extension, converted...), and the new file it became.



# Further problems and fix_problems.py

Now we work with the data in DATA/DELINEATION_CLEAN

## Problems 

1. Delineation has more than 9 nuclei (labels outside 1–9)
2. Delineation has less than 9 nuclei (in total, counting the extra labels that are real nuclei)
3. Stray points: small pieces separated from the nuclei
4. Swapped labels: the label numbers do not match the nuclei / colours of DOCUMENTATION/given_documents/colors.md
5. missing frame
6. Incomplete delineation: a part of a nucleus that the other raters agree on is not drawn (e.g. inferior part of L3), or a nucleus is drawn on one side only
7. The rater stopped halfway through the delineation
8. Shifted delineation / wrong scan

## Solutions

For each of these problems, we define a function in fix_problems.py that iterates over all the delineations in delineations.csv (that should be all of them). It adds two columns in delineation.csv  with the problem name (shortened) like 'problem_name_flag' and the other like 'problem_name_fix'. It checks to see if that problem exists in that delineation. If it does, it flags it in the dataframe (True).  If it doesn't it does not flag it (False). Unless the argument no_changes=True, the function also fixes IN PLACE the issue with that delineation. It writes a string summarising its changes in the second column (standardised accross an issue). Saving the .csv and updating the files should be done at the same time to avoid out of syncness.

All the problem funcions can call helpers. All the problems functions should be idempotent = A second run changes neither the files nor delineations.csv
A main function exists in fix_problems.py that runs every other function.
Furthermore, all functions should be able to be ran also on a single delineation.
Problems without a fix below are only flagged. The manual reviews exported from the viewer (RESULTS/error_report/) are the reference used to check the flagging.

1) If more than 9 nuclei, each extra label is checked. If it is an outlier (less than 50 voxels, or all its pieces more than 5 mm from the nuclei 1–9), it is deleted and the delineation goes on through the pipeline. If it is a real nucleus, it is only flagged, with a suggested nucleus (from its position) to check by hand.

2) If less than 9 nuclei in total, delete the delineation and write which nuclei are missing. Runs after 4).

3) For each delineation if there exist a pixel that is not adjacent in 3D (with some margin) to the main structure of the nuclei, delete the stray points

4) Swapped labels: for each delineation, build the consensus of the other raters of the same scan
(majority vote, without the delineation itself). Match each label of the delineation, including labels
outside 1–9 (10–13, 35…), to the consensus nucleus it overlaps most. If the best
match is not the identity and clearly improves the agreement (Dice of the relabelled nuclei > 0.5),
relabel the delineation; otherwise only flag it. Scans with fewer than 3 raters are only flagged, to be
checked manually in the viewer. This problem runs before problems 1–2 (number of nuclei), so that
relabelled delineations are not deleted.

5) For each delineation, we analyse it as 2D for each of the three axes. Then we flag all the delineations and spots where you have one set of coords that has somthh, the next one that dones'tn, and the one after that has again. A gap counts only if the other raters draw that nucleus on the empty slice.

6) Incomplete delineation: flag only.

8) Shifted delineation: the delineation overlaps the other raters poorly on every nucleus while its shapes are normal. Flag only.



# Staple and staple.py

For each scan with three or more clean delineations, a file is created that:
- takes the clean delineations CLEAN_DELINEATIONS. A delineation is not clean while it is still flagged for an incomplete delineation, a shifted delineation, swapped labels not fixed, real extra nuclei or missing frames (stray points do not count: they are fixed)
- applies the staple algorithm to all the groups of delineations, thus producing a set of "reference delineations"
- saves that in DATA/STAPLE
- makes a report with statistics
- the report shall include a line about the problems that were ran or not at the point when staple.py was run

