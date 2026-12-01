"""
build_before_after.py — Prepares the before / after page of the viewer: what fix_problems.py changed.

For every delineation that fix_problems.py changed or deleted, i.e. every file of DATA/DELINEATION_BEFORE_FIX
(copied by fix_problems.py just before its first fix), compares:
  before = DATA/DELINEATION_BEFORE_FIX/<scan>/<name>.nii.gz   (state written by build_clean_data.py)
  after  = DATA/DELINEATION_CLEAN/<scan>/<name>.nii.gz        (after every fix; missing = deleted by a fix)
and writes, for the page RESULTS/viewer/before_after.html (copy of ANALYSIS/viewer/before_after.html):
  RESULTS/viewer/data/before_after/index.js     list of the changed delineations, with their fix texts
  RESULTS/viewer/data/before_after/<name>.js    both masks (non-zero voxels in the box around before + after),
                                                 the label transitions (from -> to: voxels) and the changed spots
Changed voxel = its label differs between before and after: removed (label -> 0), added (0 -> label) or
relabelled (label -> other label). Spots = connected pieces (26-connectivity) of changed voxels, largest first.
Does not modify any file of DATA/. Also run at the end of build_viewer.py.

Usage: python ANALYSIS/viewer/build_before_after.py   then open RESULTS/viewer/before_after.html
"""

import base64
import csv
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))  # helpers.py and fix_problems.py are in ANALYSIS/
from helpers import load  # noqa: E402
from fix_problems import BEFORE_NAME, PROBLEMS  # noqa: E402

ROOT = HERE.parents[1]
CLEAN = ROOT / "DATA" / "DELINEATION_CLEAN"
BEFORE = ROOT / "DATA" / BEFORE_NAME
TABLE = CLEAN / "delineations.csv"
OUT = ROOT / "RESULTS" / "viewer"
DATA_DIR = OUT / "data" / "before_after"
MARGIN = 6           # voxels around the box of before + after
MAX_SPOTS = 200      # changed spots listed per delineation (the totals stay exact)
STRUCT = np.ones((3, 3, 3), bool)


def b64(arr):
    return base64.b64encode(np.ascontiguousarray(arr).tobytes()).decode("ascii")


def read_mask(path):
    data = load(path)[2]
    if data is None:
        raise ValueError(f"unreadable: {path}")
    return np.rint(data).astype(np.int64)


def sparse(crop, shape):
    """Non-zero voxels of the box as (flat index, x fastest; label), like build_viewer.py."""
    x, y, z = np.nonzero(crop)
    idx = (x + shape[0] * (y + shape[1] * z)).astype("<u4")
    return b64(idx), b64(np.clip(crop[x, y, z], 0, 65535).astype("<u2"))


def compare(before, after):
    """Payload of one delineation: both masks in their common box (+ MARGIN), transitions and changed spots."""
    if after is None:
        after = np.zeros_like(before)
    union = (before != 0) | (after != 0)
    if union.any():
        coords = np.argwhere(union)
        lo = np.maximum(coords.min(0) - MARGIN, 0)
        hi = np.minimum(coords.max(0) + 1 + MARGIN, before.shape)
    else:  # empty mask (e.g. deleted by `missing_nuclei`: 'empty mask'): nothing changed, show the whole volume
        lo, hi = np.zeros(3, int), np.array(before.shape)
    box = tuple(slice(a, b) for a, b in zip(lo, hi))
    b, a = before[box], after[box]
    shape = b.shape

    changed = b != a
    pairs, counts = np.unique(np.stack([b[changed], a[changed]]), axis=1, return_counts=True)
    transitions = sorted(([int(f), int(t), int(n)] for (f, t), n in zip(pairs.T, counts)), key=lambda x: -x[2])
    nb = np.bincount(b.ravel(), minlength=1)
    na = np.bincount(a.ravel(), minlength=1)
    labels = sorted((set(np.nonzero(nb)[0]) | set(np.nonzero(na)[0])) - {0})
    per_label = [[int(l), int(nb[l]) if l < len(nb) else 0, int(na[l]) if l < len(na) else 0] for l in labels]

    spots = []
    pieces, n = ndimage.label(changed, STRUCT)
    if n:
        sizes = np.bincount(pieces.ravel())
        sizes[0] = 0
        centres = ndimage.center_of_mass(changed, pieces, np.arange(1, n + 1))
        objects = ndimage.find_objects(pieces)  # box of each spot: no full-volume pass per spot
        for j in np.argsort(sizes)[::-1][:min(n, MAX_SPOTS)]:
            if not sizes[j]:
                break
            sl = objects[j - 1]
            m = pieces[sl] == j
            code, k = np.unique(b[sl][m] * 65536 + a[sl][m], return_counts=True)
            main = int(code[k.argmax()])  # most frequent transition of the spot
            c = [int(round(v)) + int(o) for v, o in zip(centres[j - 1], lo)]
            spots.append([int(sizes[j]), main // 65536, main % 65536] + c)
    bi, bl = sparse(b, shape)
    ai, al = sparse(a, shape)
    return {"shape": list(before.shape), "bbox": {"x0": int(lo[0]), "y0": int(lo[1]), "z0": int(lo[2]),
                                                  "nx": shape[0], "ny": shape[1], "nz": shape[2]},
            "before": {"idx": bi, "lab": bl}, "after": {"idx": ai, "lab": al},
            "nchanged": int(changed.sum()), "nspots": int(n), "transitions": transitions,
            "labels": per_label, "spots": spots}


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / "before_after.html", OUT / "before_after.html")
    for p in DATA_DIR.glob("*.js"):  # rebuilt from scratch: no file of an older build stays
        p.unlink()
    if not TABLE.exists():
        print(f"! {TABLE.relative_to(ROOT)} missing: run build_clean_data.py, then fix_problems.py")
        rows = []
    else:
        with open(TABLE, newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
    index = []
    for row in rows:
        after_path = ROOT / row["filepath"]
        before_path = BEFORE / after_path.relative_to(CLEAN)
        if not before_path.exists():
            continue  # no fix changed this file
        name = after_path.name.removesuffix(".nii.gz")
        deleted = not after_path.exists()
        payload = compare(read_mask(before_path), None if deleted else read_mask(after_path))
        fixes = [[p, row.get(f"{p}_fix", "")] for p in PROBLEMS if row.get(f"{p}_flag", "") == "True"]
        meta = {"name": name, "scan": f"{row['scantype']}_{row['delineationID']}_{row['session']}",
                "rater": row["raterID"], "group": row["raterID"].split("_")[0], "file": row["filepath"],
                "before_file": before_path.relative_to(ROOT).as_posix(), "raw_file": row.get("raw_filepath", ""),
                "deleted": deleted, "fixes": fixes, "nchanged": payload["nchanged"], "nspots": payload["nspots"]}
        (DATA_DIR / f"{name}.js").write_text(
            f"window.BA_DATA=window.BA_DATA||{{}};window.BA_DATA[{json.dumps(name)}]="
            + json.dumps({**meta, **payload}, separators=(",", ":")) + ";", encoding="utf-8")
        index.append(meta)
        print(f"   {name:16s} {'deleted' if deleted else 'changed'}: {payload['nchanged']} voxels "
              f"({', '.join(p for p, _ in fixes) or 'no flag in delineations.csv'})")
    (DATA_DIR / "index.js").write_text(
        f"window.BA_BUILD={int(time.time())};\nwindow.BA_PROBLEMS={json.dumps(list(PROBLEMS))};\n"
        f"window.BA_INDEX={json.dumps(index, indent=0)};", encoding="utf-8")
    if not index:
        print(f"Before / after: nothing to compare ({BEFORE.relative_to(ROOT)} empty or missing: "
              f"run fix_problems.py, which copies each file before fixing it)")
    print(f"Before / after: {len(index)} delineations -> open {OUT / 'before_after.html'}")


if __name__ == "__main__":
    main()
