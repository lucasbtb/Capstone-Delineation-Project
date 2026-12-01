"""
test_rerun.py — Checks the problems of fix_problems.py on a synthetic scan, and that rerunning never loses the history
of the fixes.

Builds a small synthetic DELINEATION_CLEAN in a temporary folder (never touches DATA/): one scan, 6 raters, the 9
nuclei drawn as small blocks on both sides, at their usual positions (fix_problems.ANATOMY), with known problems:
  rater 1_1  a voxel of label 3 far from everything, and one 5 mm from its nucleus -> far_points, stray_points
  rater 1_2  labels 7 and 9 swapped                             -> swapped_labels relabels it
  rater 1_3  nucleus 9 missing                                  -> missing_nuclei deletes it (8 nuclei)
  rater 1_4  a 3-voxel label 11 next to the nuclei              -> extra_nuclei removes it (outlier)
  rater 1_5  correct
  rater 1_6  an extra 64-voxel label 12 next to nucleus 4       -> extra_nuclei flags it (real nucleus), kept
Then runs every problem twice and checks:
  - the 1st run fixed / flagged what it should;
  - every changed or deleted file was copied first to DELINEATION_BEFORE_FIX, identical to the original;
  - the 2nd run changes nothing: delineations.csv byte-identical, every file identical (checksums),
    no new line in RESULTS/fix_problems_log.csv, the copies in DELINEATION_BEFORE_FIX are not rewritten;
  - merge_history keeps earlier actions and replaces only the current status.
Usage: python ANALYSIS/tests/test_rerun.py      (prints OK, or stops at the first failed check)
"""

import hashlib
import sys
import tempfile
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # ANALYSIS/
import fix_problems as fp  # noqa: E402

SHAPE = (60, 50, 50)
CENTRES = {"L": 15, "R": 45}  # x of the centre of each side; y = z = 25


def where(label, side):
    """Voxel of the centre of `label` on `side`: its usual position (x towards the midline)."""
    (x, y, z), _ = fp.ANATOMY[label]
    cx = CENTRES[side] + (x if side == "L" else -x)
    return int(round(cx)), int(round(25 + y)), int(round(25 + z))


def base_mask():
    """Labels 1-9, each a 3x3x3 block at its usual position, on the left and on the right side."""
    m = np.zeros(SHAPE, np.uint8)
    for k in range(1, 10):
        for side in CENTRES:
            x, y, z = where(k, side)
            m[x - 1:x + 2, y - 1:y + 2, z - 1:z + 2] = k
    return m


def make_dataset(root):
    clean = root / "DATA" / "DELINEATION_CLEAN"
    scan = clean / "C_001_1"
    scan.mkdir(parents=True)
    masks = {r: base_mask() for r in ("1_1", "1_2", "1_3", "1_4", "1_5", "1_6")}
    masks["1_1"][58, 2, 2] = 3                                     # far from everything (> 10 mm)
    x, y, z = where(3, "L")
    masks["1_1"][x, y, z + 6] = 3                                  # 5 mm above the block of label 3: stray
    m = masks["1_2"]
    masks["1_2"] = np.where(m == 7, 9, np.where(m == 9, 7, m)).astype(np.uint8)  # 7 <-> 9
    masks["1_3"][masks["1_3"] == 9] = 0                            # nucleus 9 missing
    x, y, z = where(4, "R")
    masks["1_4"][x, y - 2, z - 3:z] = 11                           # 3 voxels of label 11 just below nucleus 4
    x, y, z = where(4, "L")
    masks["1_6"][x - 2:x + 2, y - 6:y - 2, z - 2:z + 2] = 12       # 64 voxels of label 12 next to nucleus 4
    rows = []
    for rater, data in masks.items():
        path = scan / f"C_001_1_{rater}.nii.gz"
        nib.save(nib.Nifti1Image(data, np.eye(4)), path)
        rows.append({"filepath": path.relative_to(root).as_posix(), "scantype": "C", "delineationID": "001",
                     "session": 1, "raterID": rater})
    table = pd.DataFrame(rows)
    table.index.name = "index"
    table.to_csv(clean / "delineations.csv", encoding="utf-8-sig")
    return clean


def snapshot(clean, log):
    files = {p.name: hashlib.md5(p.read_bytes()).hexdigest() for p in sorted(clean.rglob("*.nii.gz"))}
    return (clean / "delineations.csv").read_bytes(), files, (log.read_bytes() if log.exists() else b"")


def check(condition, message):
    if not condition:
        sys.exit(f"FAILED: {message}")
    print(f"  ok  {message}")


def test_merge_history():
    print("merge_history")
    check(fp.merge_history("", False, "") == (False, ""), "nothing before, nothing now -> empty")
    check(fp.merge_history("", True, "fixed: A") == (True, "fixed: A"), "first fix is recorded")
    check(fp.merge_history("fixed: A", False, "") == (True, "fixed: A"), "rerun finding nothing keeps the fix")
    check(fp.merge_history("fixed: A", True, "fixed: B") == (True, "fixed: A | fixed: B"), "a new fix is appended")
    check(fp.merge_history("fixed: A | not fixed (x): B", True, "not fixed (x): C") == (True, "fixed: A | not fixed (x): C"),
          "the current status replaces the previous status, the fix stays")
    check(fp.merge_history("fixed: A | not fixed (x): B", False, "") == (True, "fixed: A"),
          "a status that disappeared is dropped, the fix stays")
    check(fp.merge_history("not fixed (no_changes): A", True, "fixed: A") == (True, "fixed: A"),
          "a real fix replaces a no_changes preview")


def test_rerun():
    print("rerun of fix_problems.main() on a synthetic scan")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        clean = make_dataset(root)
        originals = {p.name: hashlib.md5(p.read_bytes()).hexdigest() for p in clean.rglob("*.nii.gz")}
        before = root / "DATA" / fp.BEFORE_NAME
        fp.ROOT, fp.CLEAN, fp.TABLE = root, clean, clean / "delineations.csv"
        fp.LOG = root / "RESULTS" / "fix_problems_log.csv"

        fp.main()
        first = snapshot(clean, fp.LOG)
        t = fp.read_table().set_index("raterID")
        check(t.loc["1_1", "far_points_fix"].startswith("fixed: 1 voxels removed (label 3"), "1st run: far voxel removed")
        check(t.loc["1_1", "stray_points_fix"].startswith("fixed: 1 voxels removed (label 3 L"), "1st run: stray voxel removed")
        check(t.loc["1_2", "swapped_labels_fix"].startswith("fixed: relabelled"), "1st run: 7 <-> 9 relabelled")
        check(t.loc["1_3", "missing_nuclei_fix"] == "deleted: missing 9 (8 nuclei)", "1st run: delineation missing 9 deleted")
        check(t.loc["1_4", "extra_nuclei_fix"].startswith("fixed: removed outlier label 11"), "1st run: outlier label removed")
        check(t.loc["1_6", "extra_nuclei_fix"].startswith("not fixed (real nucleus"), "1st run: real extra nucleus flagged")
        check(str(t.loc["1_6", "missing_nuclei_flag"]) == "False", "1st run: a real extra nucleus is not 'missing'")
        others = [p for p in fp.PROBLEMS if p not in ("lr_flip", "stopped_halfway")]
        check(all(str(t.loc["1_5", f"{p}_flag"]) == "False" for p in others), "1st run: the correct rater is not flagged")
        check(fp.still_flagged(t.loc["1_6"]) == ["extra_nuclei"] and fp.still_flagged(t.loc["1_2"]) == [],
              "still_flagged: a real extra nucleus blocks, a fixed swap does not")
        n_log = len(pd.read_csv(fp.LOG))
        check(n_log >= 5, f"1st run: {n_log} actions in the log")
        copies = {p.name: hashlib.md5(p.read_bytes()).hexdigest() for p in before.rglob("*.nii.gz")}
        check(sorted(copies) == [f"C_001_1_{r}.nii.gz" for r in ("1_1", "1_2", "1_3", "1_4")],
              "1st run: the 4 changed / deleted files were copied to DELINEATION_BEFORE_FIX")
        check(all(copies[n] == originals[n] for n in copies), "1st run: each copy is the file before any fix")
        mtimes = {p.name: p.stat().st_mtime_ns for p in before.rglob("*.nii.gz")}

        fp.main()
        second = snapshot(clean, fp.LOG)
        check(second[0] == first[0], "2nd run: delineations.csv byte-identical (no fix erased)")
        check(second[1] == first[1], "2nd run: every file identical")
        check(second[2] == first[2], "2nd run: no new action in the log")
        check({p.name: p.stat().st_mtime_ns for p in before.rglob("*.nii.gz")} == mtimes,
              "2nd run: the copies in DELINEATION_BEFORE_FIX are not rewritten")


if __name__ == "__main__":
    test_merge_history()
    test_rerun()
    print("OK")
