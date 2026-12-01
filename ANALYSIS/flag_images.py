"""
flag_images.py — Contact sheets of the reviewer's decisions (or of the flags), to learn the reviewer's criteria by eye.

Step 2 of ANALYSIS/docs/flagging_improvement_plan.md. Reads the items of a benchmark run
(RESULTS/flag_benchmark/<run>/items.csv, written by flag_benchmark.py) and draws, for each item, one row of small
views of the files AS THE REVIEWER SAW THEM (DATA/DELINEATION_BEFORE_FIX copy, else DATA/DELINEATION_CLEAN):
  stray / gap / volume / incomplete   rater's nucleus (gold contour) over the frequency of that nucleus among the
                                      other raters of the scan (grey: white = none, black = all), 3 planes through
                                      the item's position; fragment in red, empty slice as a blue line;
  swapped / nuclei                    rater's labels (nucleus colours, labels outside 1–9 in white) next to the
                                      majority of the other raters, axial and coronal planes;
  shifted                             rater's whole mask (gold) over the frequency of any nucleus among the others;
  far                                 projections of the whole volume: rater's mask (gold) and the others (grey).
Planes: axial (z, anterior up), coronal (y, superior up), sagittal (x, superior up); 48 x 48 voxels around the spot.
One PNG per error type and decision, 8 items per sheet: RESULTS/flag_benchmark/<run>/images/<type>_<decision>_<n>.png
Never modifies DATA/.
Usage: python ANALYSIS/flag_images.py [RUN] [--types stray gap ...] [--only missed|wrong|all]
       (RUN: folder name in RESULTS/flag_benchmark/, default the latest)
"""

import argparse
import re
import sys
from functools import lru_cache
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import nibabel as nib  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from scipy import ndimage  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "RESULTS" / "flag_benchmark"
CLEAN = ROOT / "DATA" / "DELINEATION_CLEAN"
BEFORE = ROOT / "DATA" / "DELINEATION_BEFORE_FIX"
HALF = 24  # half window, voxels
ROWS = 8   # items per sheet
NUCLEUS_COLORS = ["#000000", "#40e0d0", "#ff69b4", "#ffd700", "#e32626", "#2eb82e", "#2a6fdb", "#8b5a2b",
                  "#8e44ad", "#ff8c00", "#ffffff"]  # 0 background, 1-9 nuclei (viewer colours), 10 = outside 1-9
LABEL_CMAP = ListedColormap(NUCLEUS_COLORS)
STRUCT = np.ones((3, 3, 3), bool)


# ================================================================ data as reviewed
def reviewed_path(filepath):
    clean = ROOT / filepath
    before = BEFORE / clean.relative_to(CLEAN)
    return before if before.exists() else clean


@lru_cache(maxsize=64)
def volume(filepath):
    return np.rint(np.asarray(nib.load(reviewed_path(filepath)).dataobj)).astype(np.int16)


@lru_cache(maxsize=1)
def table():
    t = pd.read_csv(CLEAN / "delineations.csv", index_col="index", dtype={"delineationID": str, "raterID": str},
                    keep_default_na=False)
    t["name"] = t.filepath.map(lambda f: Path(f).name.removesuffix(".nii.gz"))
    t["scan"] = t.scantype + "_" + t.delineationID + "_" + t.session.astype(str)
    return t


def peers(name, unseen):
    """Volumes of the other raters of the scan that the reviewer could see."""
    t = table()
    scan = t.loc[t.name == name, "scan"].iloc[0]
    return [volume(f) for f, n in zip(t.filepath[t.scan == scan], t.name[t.scan == scan])
            if n != name and n not in unseen and reviewed_path(f).exists()]


def filepath_of(name):
    return table().loc[table().name == name, "filepath"].iloc[0]


def consensus(vols):
    """Majority of the other raters per voxel (a nucleus wins with more than half of the votes), 0 elsewhere."""
    if not vols:
        return None
    votes = np.stack([np.stack([v == c for v in vols]).sum(0) for c in range(1, 10)])
    win = votes * 2 > len(vols)
    return np.where(win.any(0), win.argmax(0) + 1, 0)


# ================================================================ drawing
PLANES = [("axial", 2), ("coronal", 1), ("sagittal", 0)]  # name, fixed axis


def cut(arr, axis, centre):
    """2D window of `arr` on the plane `axis` = centre[axis], HALF voxels around the centre; rows = horizontal axis."""
    sl = [slice(None)] * 3
    sl[axis] = int(np.clip(centre[axis], 0, arr.shape[axis] - 1))
    other = [a for a in range(3) if a != axis]
    for a in other:
        lo = int(centre[a]) - HALF
        sl[a] = slice(max(lo, 0), max(lo, 0) + 2 * HALF)
    return arr[tuple(sl)], other


def show(ax, img, cmap="Greys", vmin=0, vmax=1, title=""):
    ax.imshow(img.T, origin="lower", cmap=cmap, vmin=vmin, vmax=vmax, interpolation="nearest")
    ax.set_xticks([]), ax.set_yticks([])
    ax.set_title(title, fontsize=7)


def contour(ax, mask, color, lw=1.2):
    if mask.any():
        ax.contour(mask.T.astype(float), [0.5], colors=color, linewidths=lw)


def label_side(vol, label, side):
    """Mask of `label` on `side` ('L' / 'R' / ''): side of each piece = side of its centre vs the left-right centre."""
    m = vol == label
    if not side or not m.any():
        return m
    cx = np.argwhere(vol).mean(0)[0]
    pieces, n = ndimage.label(m, STRUCT)
    cents = ndimage.center_of_mass(m, pieces, range(1, n + 1))
    keep = [i + 1 for i, c in enumerate(cents) if (c[0] < cx) == (side == "L")]
    return np.isin(pieces, keep)


def centre_of(*masks):
    """Centre of the first non-empty mask (empty everywhere: centre of the grid)."""
    for m in masks:
        if m is not None and m.any():
            return np.argwhere(m).mean(0)
    return np.array(masks[0].shape) / 2


def parse_pos(text):
    nums = re.findall(r"\d+", str(text))
    return np.array([int(n) for n in nums[:3]]) if len(nums) >= 3 else None


def row_nucleus(axes, it, vol, others):
    """stray / gap / volume / incomplete: rater's nucleus over the others' frequency of that nucleus."""
    label = int(it.label) if pd.notna(it.label) else 3
    side = it.side if isinstance(it.side, str) else ""
    mine = vol == label
    freq = np.mean([o == label for o in others], 0) if others else np.zeros(vol.shape)
    pos = parse_pos(it.position)
    if it.type in ("incomplete", "volume"):  # centre on the nucleus (rater + others) of the side clicked / named
        if not side and pos is not None and vol.any():
            side = "L" if pos[0] < np.argwhere(vol).mean(0)[0] else "R"
        others_side = label_side(np.where(freq > 0.5, label, 0).astype(np.int16), label, side) if side else freq > 0.5
        centre = centre_of(label_side(vol, label, side) | others_side, vol > 0)
    else:
        centre = pos if pos is not None else centre_of(label_side(vol, label, side), vol > 0, freq > 0)
    frag = np.zeros(vol.shape, bool)
    if it.type in ("stray", "far") and pos is not None and mine.any():
        pieces, n = ndimage.label(mine, STRUCT)
        d = ndimage.distance_transform_edt(pieces == 0, return_indices=True)[1]
        frag = pieces == pieces[tuple(d[:, pos[0], pos[1], pos[2]])]
    gaps = re.findall(r"([xyz]) = (\d+)(?:–(\d+))?", str(it.detail)) if it.type == "gap" else []
    for ax, (pname, axis) in zip(axes, PLANES):
        f, other = cut(freq, axis, centre)
        show(ax, f, title=f"{pname} {'xyz'[axis]}={int(centre[axis])}")
        contour(ax, cut(mine, axis, centre)[0], "gold")
        fr = cut(frag, axis, centre)[0]
        if fr.any():
            ax.imshow(np.ma.masked_where(~fr.T, fr.T), origin="lower", cmap=ListedColormap(["red"]), alpha=0.9)
        for g_axis, first, last in gaps:  # empty slices: blue lines on the planes where that axis is visible
            a = "xyz".index(g_axis)
            if a in other:
                k = other.index(a)
                lo = max(int(centre[a]) - HALF, 0)
                for s in range(int(first), int(last or first) + 1):
                    (ax.axvline if k == 0 else ax.axhline)(s - lo, color="#1f77ff", lw=0.8, ls="--")


def row_labels(axes, it, vol, others):
    """swapped / nuclei: rater's labels next to the majority of the others."""
    cons = consensus(others)
    show_vol = np.where(vol > 9, 10, vol)
    pos = parse_pos(it.position)
    sel = np.isin(vol, [7, 8, 9]) if it.type == "swapped" else (vol > 9) if (vol > 9).any() else vol > 0
    centre = pos if pos is not None else centre_of(sel, vol > 0, cons > 0 if cons is not None else None)
    for k, (pname, axis) in enumerate([("axial", 2), ("coronal", 1)]):
        show(axes[2 * k], cut(show_vol, axis, centre)[0], cmap=LABEL_CMAP, vmin=0, vmax=10,
             title=f"rater {pname} {'xyz'[axis]}={int(centre[axis])}")
        if cons is not None:
            show(axes[2 * k + 1], cut(cons, axis, centre)[0], cmap=LABEL_CMAP, vmin=0, vmax=10,
                 title=f"others (majority) {pname}")
        else:
            axes[2 * k + 1].set_axis_off()


def row_whole(axes, it, vol, others):
    """shifted: rater's whole mask over the others' frequency of any nucleus."""
    freq = np.mean([o > 0 for o in others], 0) if others else np.zeros(vol.shape)
    centre = centre_of(freq > 0.5, vol > 0)
    for ax, (pname, axis) in zip(axes, PLANES):
        show(ax, cut(freq, axis, centre)[0], title=f"{pname} {'xyz'[axis]}={int(centre[axis])}")
        contour(ax, cut(vol > 0, axis, centre)[0], "gold")


def row_far(axes, it, vol, others):
    """far: projections of the whole volume (the stray voxels can be anywhere)."""
    freq = np.mean([o > 0 for o in others], 0) if others else np.zeros(vol.shape)
    for ax, (pname, axis) in zip(axes, PLANES):
        show(ax, freq.max(axis), title=f"{pname} projection")
        mine = (vol > 0).max(axis)
        ax.imshow(np.ma.masked_where(~mine.T, mine.T), origin="lower", cmap=ListedColormap(["gold"]), alpha=0.9)


DRAW = {"stray": row_nucleus, "gap": row_nucleus, "volume": row_nucleus, "incomplete": row_nucleus,
        "swapped": row_labels, "nuclei": row_labels, "shifted": row_whole, "far": row_far, "other": row_nucleus}


def sheet(items, path, unseen):
    n_cols = 4 if items.type.iloc[0] in ("swapped", "nuclei") else 3
    fig, axes = plt.subplots(len(items), n_cols + 1, figsize=(2 * (n_cols + 1.2), 2.1 * len(items) + 0.2), squeeze=False,
                             gridspec_kw={"width_ratios": [1.2] + [1] * n_cols})
    for row, (_, it) in zip(axes, items.iterrows()):
        info = row[0]
        info.set_axis_off()
        lab = f"L{int(it.label)}" if pd.notna(it.label) else ""
        comment = str(it.comment) if isinstance(it.comment, str) else ""
        lines = [it.delineation, f"{it.type} {lab} {it.side if isinstance(it.side, str) else ''}",
                 str(it.detail)[:34], str(it.detail)[34:68],
                 it.decision + (f", caught by {it.caught_by}" if isinstance(it.caught_by, str) and it.caught_by
                                else ", not caught"),
                 comment[:34], comment[34:68], comment[68:102]]
        info.text(0, 0.5, "\n".join(l for l in lines if l), fontsize=6.5, va="center")
        try:
            vol = volume(filepath_of(it.delineation))
        except FileNotFoundError:
            info.text(0, 0.05, "file not found", fontsize=7, color="red")
            for ax in row[1:]:
                ax.set_axis_off()
            continue
        DRAW.get(it.type, row_nucleus)(row[1:], it, vol, peers(it.delineation, unseen))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.97, bottom=0.01, wspace=0.08, hspace=0.25)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=72)
    plt.close(fig)


def main(run=None, types=None, only="all"):
    runs = sorted(p for p in OUT.iterdir() if p.is_dir())
    run_dir = OUT / run if run else runs[-1]
    items = pd.read_csv(run_dir / "items.csv", encoding="utf-8-sig", keep_default_na=False,
                        dtype={"label": str}).replace({"label": {"": np.nan}})
    items["label"] = items.label.astype(float)
    items["truth"] = items.truth.map({"True": True, "False": False, "": None})
    if only == "missed":
        items = items[(items.truth == True) & (items.caught == "False")]  # noqa: E712
    elif only == "wrong":
        items = items[(items.truth == False) & (items.caught == "True")]  # noqa: E712
    if types:
        items = items[items.type.isin(types)]
    dels = pd.concat(pd.read_csv(p, encoding="utf-8-sig") for p in (ROOT / "RESULTS" / "error_report").glob("*_Delineations.csv"))
    unseen = {Path(f).name.removesuffix(".nii.gz") for f in dels.loc[dels["Deleted by fix_problems.py"] == "yes", "File"]}
    out = run_dir / "images"
    n = 0
    for (typ, decision), g in items.groupby(["type", "decision"]):
        g = g.sort_values(["delineation", "label"])
        for k in range(0, len(g), ROWS):
            path = out / f"{typ}_{decision.replace(' ', '-')}_{k // ROWS + 1}.png"
            sheet(g.iloc[k:k + ROWS], path, unseen)
            n += 1
            print(f"   {path.relative_to(ROOT)}")
    print(f"{n} sheets in {out.relative_to(ROOT)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Contact sheets of the reviewer's decisions (files as reviewed).")
    parser.add_argument("run", nargs="?", help="benchmark run folder name (default: the latest)")
    parser.add_argument("--types", nargs="+", help="only these error types (stray gap volume incomplete ...)")
    parser.add_argument("--only", choices=["all", "missed", "wrong"], default="all",
                        help="every item, only the errors missed, or only the rejected items flagged anyway")
    args = parser.parse_args()
    main(args.run, args.types, args.only)
