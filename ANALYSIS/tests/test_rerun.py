"""
test_rerun.py — Checks that rerunning fix_problems.py never loses the history of the fixes.

Builds a small synthetic DELINEATION_CLEAN in a temporary folder (never touches DATA/): one scan, 5 raters,
9 nuclei drawn as small blocks on both sides, with known problems:
  rater 1_1  a stray voxel of label 3, far from its nucleus     -> stray_points fixes it
  rater 1_2  labels 7 and 9 swapped                             -> swapped_labels relabels it
  rater 1_3  nucleus 9 missing                                  -> nuclei deletes it
  raters 1_4, 1_5  correct
Then runs every problem twice and checks:
  - the 1st run fixed what it should (fix texts start with 'fixed' / 'deleted');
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

SHAPE = (40, 20, 20)


def base_mask():
    """Labels 1-9, each a block on the left (x 2-6) and on the right (x 30-34) side."""
    m = np.zeros(SHAPE, np.uint8)
    for k in range(1, 10):
        y = slice(2 * k - 2, 2 * k)
        m[2:7, y, 5:10] = k
        m[30:35, y, 5:10] = k
    return m


def make_dataset(root):
    clean = root / "DATA" / "DELINEATION_CLEAN"
    scan = clean / "C_001_1"
    scan.mkdir(parents=True)
    masks = {r: base_mask() for r in ("1_1", "1_2", "1_3", "1_4", "1_5")}
    masks["1_1"][18, 18, 18] = 3                                   # stray voxel, > 5 mm from label 3
    m = masks["1_2"]
    masks["1_2"] = np.where(m == 7, 9, np.where(m == 9, 7, m)).astype(np.uint8)  # 7 <-> 9
    masks["1_3"][masks["1_3"] == 9] = 0                            # nucleus 9 missing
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
        check(t.loc["1_1", "stray_points_fix"].startswith("fixed: 1 voxels removed"), "1st run: stray voxel removed")
        check(t.loc["1_2", "swapped_labels_fix"].startswith("fixed: relabelled"), "1st run: 7 <-> 9 relabelled")
        check(t.loc["1_3", "nuclei_fix"] == "deleted: missing 9", "1st run: delineation missing 9 deleted")
        n_log = len(pd.read_csv(fp.LOG))
        check(n_log >= 3, f"1st run: {n_log} actions in the log")
        copies = {p.name: hashlib.md5(p.read_bytes()).hexdigest() for p in before.rglob("*.nii.gz")}
        check(sorted(copies) == [f"C_001_1_{r}.nii.gz" for r in ("1_1", "1_2", "1_3")],
              "1st run: the 3 changed / deleted files were copied to DELINEATION_BEFORE_FIX")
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
