"""
flagging_report.py — PDF report of the problems of fix_problems.py: for each problem, how it is flagged, how it is
corrected, the numbers on the current data and on the manual review, and pictures of real cases (before / after).

Reads (never modifies): DATA/DELINEATION_CLEAN (+ its delineations.csv, after fix_problems.py),
DATA/DELINEATION_BEFORE_FIX (the files before their first fix), RESULTS/flag_benchmark/history.csv (scores against
the manual review, last run). Writes RESULTS/flagging_report.pdf.
Views: axial (anterior up) / coronal (superior up) slices; nucleus colours of the viewer, labels outside 1-9 in white;
"others" = the majority of the other raters of the scan (current files).
Usage: python ANALYSIS/flagging_report.py      (~1 min)
"""

import sys
import textwrap
from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from scipy import ndimage  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fix_problems as fp  # noqa: E402

ROOT = HERE.parent
CLEAN = ROOT / "DATA" / "DELINEATION_CLEAN"
BEFORE = ROOT / "DATA" / "DELINEATION_BEFORE_FIX"
OUT = ROOT / "RESULTS" / "flagging_report.pdf"
HISTORY = ROOT / "RESULTS" / "flag_benchmark" / "history.csv"
COLORS = ["#000000", "#40e0d0", "#ff69b4", "#ffd700", "#e32626", "#2eb82e", "#2a6fdb", "#8b5a2b", "#8e44ad",
          "#ff8c00", "#ffffff"]
LABELS = ListedColormap(COLORS)
A4 = (8.27, 11.69)
HALF = 26

TABLE = fp.read_table()
TABLE["name"] = TABLE.filepath.map(lambda f: Path(f).name.removesuffix(".nii.gz"))
TABLE["scan"] = TABLE.scantype + "_" + TABLE.delineationID + "_" + TABLE.session.astype(str)


# ================================================================ data
def load(path):
    return np.rint(fp.load(path)[2]).astype(np.int16) if path.exists() else None


def before_after(name):
    """(voxels before the first fix, voxels now (None if deleted))."""
    row = TABLE[TABLE.name == name].iloc[0]
    clean = ROOT / row.filepath
    copy = BEFORE / clean.relative_to(CLEAN)
    now = load(clean)
    return (load(copy) if copy.exists() else now), now


def others(name):
    row = TABLE[TABLE.name == name].iloc[0]
    rows = TABLE[(TABLE.scan == row.scan) & (TABLE.name != name)]
    return [v for v in (load(ROOT / f) for f in rows.filepath) if v is not None and v.any()]


def majority(vols):
    if not vols:
        return None
    votes = np.stack([np.stack([v == c for v in vols]).sum(0) for c in range(1, 10)])
    win = votes * 2 > len(vols)
    return np.where(win.any(0), win.argmax(0) + 1, 0)


def fix_text(name, problem):
    return str(TABLE.loc[TABLE.name == name, f"{problem}_fix"].iloc[0])


# ================================================================ drawing
def window(arr, axis, centre):
    sl = [slice(None)] * 3
    sl[axis] = int(np.clip(centre[axis], 0, arr.shape[axis] - 1))
    for a in (a for a in range(3) if a != axis):
        lo = max(int(centre[a]) - HALF, 0)
        sl[a] = slice(lo, lo + 2 * HALF)
    return arr[tuple(sl)]


def show_labels(ax, vol, axis, centre, title):
    img = np.where(vol > 9, 10, vol) if vol is not None else np.zeros((2 * HALF, 2 * HALF))
    if vol is not None:
        img = window(img, axis, centre)
    ax.imshow(img.T, origin="lower", cmap=LABELS, vmin=0, vmax=10, interpolation="nearest")
    ax.set_title(title, fontsize=7.5)
    ax.set_xticks([]), ax.set_yticks([])


def show_contour(ax, mask, freq, axis, centre, title, red=None):
    ax.imshow(window(freq, axis, centre).T, origin="lower", cmap="Greys", vmin=0, vmax=1, interpolation="nearest")
    m = window(mask, axis, centre)
    if m.any():
        ax.contour(m.T.astype(float), [0.5], colors="gold", linewidths=1.3)
    if red is not None:
        r = window(red, axis, centre)
        if r.any():
            ax.imshow(np.ma.masked_where(~r.T, r.T), origin="lower", cmap=ListedColormap(["red"]),
                      interpolation="nearest")
    ax.set_title(title, fontsize=7.5)
    ax.set_xticks([]), ax.set_yticks([])


def centre_of(*masks):
    for m in masks:
        if m is not None and m.any():
            return np.argwhere(m).mean(0)
    return np.array([96, 112, 112])


def legend(fig, y, text):
    fig.text(0.07, y, "\n".join(textwrap.wrap(text, 125)), fontsize=7.5, style="italic", color="#444444", va="top")


# ================================================================ pages
def text_page(pdf, title, blocks, figure=None, height=0.42):
    """A page: title, text blocks (heading, paragraph), then a figure drawn by `figure(fig, bottom, height)`."""
    fig = plt.figure(figsize=A4)
    fig.text(0.07, 0.955, title, fontsize=16, weight="bold", va="top")
    y = 0.915
    for heading, para in blocks:
        if heading:
            fig.text(0.07, y, heading, fontsize=10.5, weight="bold", va="top")
            y -= 0.022
        for line in para.split("\n"):
            wrapped = textwrap.wrap(line, 105) or [""]
            for w in wrapped:
                fig.text(0.07, y, w, fontsize=8.8, va="top")
                y -= 0.0155
        y -= 0.008
    if figure:
        h = min(height, y - 0.07)
        figure(fig, y - 0.01 - h, h)  # right below the text
    pdf.savefig(fig)
    plt.close(fig)


def grid(fig, bottom, height, rows, cols):
    axes = []
    w, h = 0.86 / cols, height / rows
    for r in range(rows):
        axes.append([fig.add_axes([0.07 + c * w + 0.01, bottom + (rows - 1 - r) * h + 0.02, w - 0.02, h - 0.045])
                     for c in range(cols)])
    return axes


def fig_labels_before_after(name, labels_of_interest, caption):
    """Rows: axial, coronal; columns: before, after, others (labels)."""
    def draw(fig, bottom, height):
        before, after = before_after(name)
        cons = majority(others(name))
        centre = centre_of(np.isin(before, labels_of_interest), before > 0)
        axes = grid(fig, bottom + 0.03, height - 0.03, 2, 3)
        for row, (axis, plane) in zip(axes, [(2, "axial"), (1, "coronal")]):
            show_labels(row[0], before, axis, centre, f"{name} before ({plane})")
            show_labels(row[1], after, axis, centre, "after" + (" (file deleted)" if after is None else ""))
            show_labels(row[2], cons, axis, centre, "others (majority)")
        legend(fig, bottom + 0.025, caption)
    return draw


def fig_contour(cases, caption):
    """One row per case (name, label, side, title): the rater's nucleus (gold) over how often the others draw it."""
    def draw(fig, bottom, height):
        axes = grid(fig, bottom + 0.03, height - 0.03, len(cases), 3)
        for row, (name, label, side, title) in zip(axes, cases):
            _, now = before_after(name)
            freq = np.mean([o == label for o in others(name)], 0)
            mine = now == label
            half = fp._sides(now)[side] if side else np.ones(now.shape, bool)
            ref_half = fp._sides(np.where(freq > 0.5, label, 0))[side] if side else half
            centre = centre_of(mine & half, (freq > 0.5) & ref_half)
            for ax, (axis, plane) in zip(row, [(2, "axial"), (1, "coronal"), (0, "sagittal")]):
                show_contour(ax, mine, freq, axis, centre, f"{title} ({plane})" if plane == "axial" else plane)
        legend(fig, bottom + 0.025, caption)
    return draw


def fig_removed(name, caption, projection=False):
    """Before with the removed voxels in red, and after."""
    def draw(fig, bottom, height):
        before, after = before_after(name)
        removed = (before > 0) & (after == 0)
        freq = np.mean([o > 0 for o in others(name)], 0)
        pieces, n = ndimage.label(removed, np.ones((3, 3, 3), bool))
        if n:  # the removed piece closest to what is kept (a stray piece; far pieces are elsewhere)
            dist = ndimage.distance_transform_edt(after == 0) if after is not None and after.any() else None
            score = ndimage.minimum(dist, pieces, range(1, n + 1)) if dist is not None else [0] * n
            largest = pieces == int(np.argmin(score)) + 1
        else:
            largest = removed
        axes = grid(fig, bottom + 0.03, height - 0.03, 1, 3) if projection else grid(fig, bottom + 0.03, height - 0.03, 2, 3)
        if projection:
            for ax, (axis, plane) in zip(axes[0], [(2, "top view"), (1, "front view"), (0, "side view")]):
                ax.imshow(freq.max(axis).T, origin="lower", cmap="Greys", vmin=0, vmax=1)
                keep = (after > 0).max(axis)
                ax.imshow(np.ma.masked_where(~keep.T, keep.T), origin="lower", cmap=ListedColormap(["gold"]))
                r = removed.max(axis)
                ys, xs = np.nonzero(r.T)
                ax.scatter(xs, ys, s=14, c="red", marker="o")
                ax.set_title(f"{name}: {plane}", fontsize=7.5)
                ax.set_xticks([]), ax.set_yticks([])
        else:
            centre = centre_of(largest)
            for row, mask, what in zip(axes, [before > 0, after > 0], ["before", "after"]):
                for ax, (axis, plane) in zip(row, [(2, "axial"), (1, "coronal"), (0, "sagittal")]):
                    show_contour(ax, mask, freq, axis, centre, f"{name} {what} ({plane})",
                                 red=removed if what == "before" else None)
        legend(fig, bottom + 0.025, caption)
    return draw


def fig_gap(name, label, side, axis_name, slice_, caption):
    def draw(fig, bottom, height):
        _, now = before_after(name)
        freq = np.mean([o == label for o in others(name)], 0)
        mine = (now == label) & fp._sides(now)[side]
        axis = "xyz".index(axis_name)
        centre = centre_of(mine)
        centre[axis] = slice_
        axes = grid(fig, bottom + 0.03, height - 0.03, 1, 3)
        for ax, (a, plane) in zip(axes[0], [(2, "axial"), (1, "coronal"), (0, "sagittal")]):
            c = centre.copy()
            if a == axis:
                c[a] = slice_ - 1  # the slice before the gap
            show_contour(ax, mine, freq, a, c, f"{name} L{label} {side} ({plane})")
            others_axes = [x for x in range(3) if x != a]
            if axis in others_axes:
                k = others_axes.index(axis)
                lo = max(int(c[axis]) - HALF, 0)
                (ax.axvline if k == 0 else ax.axhline)(slice_ - lo, color="#1f77ff", lw=1, ls="--")
        legend(fig, bottom + 0.025, caption)
    return draw


# ================================================================ content
def counts():
    """Delineations flagged / fixed / deleted per problem on the current data."""
    out = {}
    for p in fp.PROBLEMS:
        if f"{p}_flag" not in TABLE:
            continue
        fl = TABLE[TABLE[f"{p}_flag"].astype(str) == "True"]
        fixes = fl[f"{p}_fix"].astype(str)
        out[p] = {"flagged": len(fl), "fixed": int(fixes.str.contains("fixed:").sum()),
                  "deleted": int(fixes.str.contains("deleted:").sum()),
                  "still": int(sum(bool(fp.still_flagged(r, (p,))) for _, r in fl.iterrows()))}
    return out


def review_scores():
    if not HISTORY.exists():
        return {}
    h = pd.read_csv(HISTORY, encoding="utf-8-sig")
    last = h[h.run == h.run.iloc[-1]]
    t = last[last.kind == "type"].set_index("name")
    return {k: f"{int(r.caught)}/{int(r.errors)}" + (f" ({int(r.rejected_flagged)}/{int(r.rejected)} rejected flagged)"
                                                     if r.rejected else "") for k, r in t.iterrows()}, h.run.iloc[-1]


def main():
    c = counts()
    scores, run = review_scores()
    n_del = len(TABLE)
    alive = TABLE[[(ROOT / f).exists() for f in TABLE.filepath]]
    clean = alive[[not fp.still_flagged(r) for _, r in alive.iterrows()]]
    n_staple = int((clean.groupby("scan").size() >= 3).sum())
    num = lambda p: (f"Current data: {c[p]['flagged']} delineations flagged"
                     + (f", {c[p]['fixed']} fixed" if c[p]["fixed"] else "")
                     + (f", {c[p]['deleted']} deleted" if c[p]["deleted"] else "")
                     + (f", {c[p]['still']} still flagged (left out of STAPLE)" if c[p]["still"] else "") + ".")

    with PdfPages(OUT) as pdf:
        # ---- overview
        rows = [
            ("shifted_scan", "8. Shifted delineation", "whole mask vs others: Dice < 0.3", "flag only", "shifted"),
            ("swapped_labels", "4. Swapped labels", "consensus Dice + anatomy", "relabelled", "swapped"),
            ("extra_nuclei", "1. More than 9 nuclei", "labels outside 1-9", "removed / renumbered", "nuclei"),
            ("missing_nuclei", "2. Fewer than 9 nuclei", "< 9 nuclei in total", "file deleted", "nuclei"),
            ("far_points", "(old list) Far points", "piece > 10 mm from the thalamus", "removed", "far"),
            ("stray_points", "3. Stray points", "piece > 3 mm, outside the thalamus", "removed", "stray"),
            ("missing_frames", "5. Missing frames", "empty slice, both parts >= 3 voxels", "flag only", "gap"),
            ("incomplete", "6. Incomplete", "L3 partial / too small; one side", "flag only", "incomplete"),
        ]

        def overview(fig, bottom, height):
            ax = fig.add_axes([0.05, bottom, 0.9, height])
            ax.axis("off")
            cells = [[name, rule, fix, f"{c[p]['flagged']}" + (f" ({c[p]['fixed'] + c[p]['deleted']} corrected)"
                                                          if c[p]["fixed"] + c[p]["deleted"] else ""),
                      scores.get(t, "–")] for p, name, rule, fix, t in rows]
            tab = ax.table(cellText=cells, colLabels=["Problem (instructions)", "How it is flagged", "Correction",
                                                      f"Flagged / {n_del}", "Caught on the review"],
                           loc="upper center", cellLoc="left", colWidths=[0.19, 0.29, 0.15, 0.15, 0.22])
            tab.auto_set_font_size(False)
            tab.set_fontsize(6.8)
            tab.scale(1, 1.9)
            for (r, _), cell in tab.get_celld().items():
                if r == 0:
                    cell.set_text_props(weight="bold")
                    cell.set_facecolor("#e8eef7")

        text_page(pdf, "Flagging and correction of the delineations", [
            ("", f"Capstone delineation project — report generated on {date.today().isoformat()} from DATA/DELINEATION_CLEAN "
                 f"after fix_problems.py ({n_del} delineations, {TABLE.scan.nunique()} scans)."),
            ("What changed", "The rules of fix_problems.py were learnt from a manual review of 129 delineations (34 scans) "
             "made in the viewer: every decision of the reviewer was looked at (contact sheets), turned into a rule, and "
             "scored with ANALYSIS/flag_benchmark.py. Disagreements were sent back to the reviewer. Then every flag that "
             "can be corrected without a manual step was given an automatic correction; the others stay flag only "
             "(nothing is drawn or moved in the rater's place)."),
            ("How it runs", "python ANALYSIS/build_clean_data.py -> fix_problems.py -> staple.py -> viewer/build_viewer.py. "
             "Problems run in this order: shifted_scan, swapped_labels, extra_nuclei, missing_nuclei, far_points, "
             "stray_points, missing_frames, incomplete. 'The others' = the other raters of the scan, without the shifted "
             "ones and those with fewer than 9 nuclei. Scans where a file changed are run again until nothing changes "
             "(a second run changes nothing). Every corrected file is copied first to DATA/DELINEATION_BEFORE_FIX "
             "(before / after page of the viewer)."),
            ("STAPLE", f"A reference is computed only from scans with at least 3 clean delineations (no problem still "
                       f"flagged): {n_staple} scans. Median agreement of a rater with the reference: Dice 0.84 "
                       f"(0.79 when every delineation was used), no mask below 0.5."),
            ("Summary", f"Scores on the manual review: run {run} (errors caught / errors; rejected items still flagged)."),
        ], overview, height=0.33)

        # ---- one page per problem
        text_page(pdf, "8. Shifted delineation / wrong scan  (shifted_scan)", [
            ("How it is flagged", "The whole mask (all nuclei together) is compared with the region where at least half "
             "of the other raters draw a nucleus. Dice < 0.3 = drawn in another place (the reviewer's shifted cases: "
             "0.01-0.29; normal delineations >= 0.6). With a single other rater both are flagged (which one is shifted "
             "cannot be told). Runs first: the shifted delineations are left out of the others' consensus."),
            ("How it is corrected", "Not corrected (flag only): it may be a wrong scan, the mask is not moved. Left out "
             "of STAPLE until corrected by hand."),
            ("Numbers", num("shifted_scan") + f" Review: {scores.get('shifted', '–')}."),
            ("Example", fix_text("C_003_2_16_2", "shifted_scan")),
        ], fig_contour([("C_003_2_16_2", 3, "L", "C_003_2_16_2 L3 left")],
                       "Gold: rater's L3. Grey: how often the other raters draw L3 (black = all). The rater's L3 is "
                       "below the others'."), height=0.27)

        text_page(pdf, "4. Swapped labels  (swapped_labels)", [
            ("How it is flagged", "Consensus = majority of the other raters (without shifted ones and those the anatomy "
             "says are swapped). Each label is assigned one-to-one to a consensus nucleus (best total Dice); a label "
             "assigned to another nucleus with Dice >= 0.2 and better than its own has moved. Anatomy = typical position "
             "of each label relative to the centre of its side, learnt from the whole data (ANATOMY in fix_problems.py); "
             "labels whose positions fit another nucleus better (both sides) are swapped."),
            ("How it is corrected", "Relabelled when the consensus is clear (Dice > 0.5, or labels trading places "
             "together: mean >= 0.5, none < 0.3), or when the anatomy gives the same relabelling on both sides (with "
             "fewer than 3 usable raters, or when the consensus agrees but is too weak; never against it). "
             "Otherwise flag only, with the suggested relabelling."),
            ("Numbers", num("swapped_labels") + f" Review: {scores.get('swapped', '–')}."),
            ("Example (consensus)", "C_020_1_3_4: " + fix_text("C_020_1_3_4", "swapped_labels")),
        ], fig_labels_before_after("C_020_1_3_4", [7, 8, 9],
                                   "Brown = 7, purple = 8, orange = 9. Before: 7 and 9 in each other's place; after: "
                                   "same colours as the others."), height=0.42)
        text_page(pdf, "4. Swapped labels — from the anatomy", [
            ("Example (only 1 other rater)", "C_003_1_1_3: " + fix_text("C_003_1_1_3", "swapped_labels")),
            ("Why", "No consensus is possible with a single other rater; the positions of labels 7, 8, 9 fit 9, 7, 8 "
             "on both sides (and the volumes agree: its 'L9' had 1,412 voxels, a usual L8 ~1,800)."),
        ], fig_labels_before_after("C_003_1_1_3", [7, 8, 9], "Before / after; 'others' = the single other rater."),
            height=0.6)

        text_page(pdf, "1. More than 9 nuclei  (extra_nuclei)", [
            ("How it is flagged", "Labels outside 1-9 left after swapped_labels. Outlier: fewer than 50 voxels, or every "
             "piece more than 5 mm from the nuclei 1-9 (the 2 specks of the data: 5 and 11 voxels). Otherwise a real "
             "nucleus (190-2,300 voxels, both sides, next to the others: a nucleus with a wrong number)."),
            ("How it is corrected", "Outlier: removed. Real nucleus: renumbered when its position gives the same nucleus "
             "on both sides and that nucleus is missing from the file; otherwise flag only with the suggestion."),
            ("Numbers", num("extra_nuclei")),
            ("Example", "C_022_1_3_4: " + fix_text("C_022_1_3_4", "extra_nuclei")),
        ], fig_labels_before_after("C_022_1_3_4", [10, 11],
                                   "White = labels 10, 11 before; after: renumbered 7 and 9, as the others."),
            height=0.5)

        text_page(pdf, "2. Fewer than 9 nuclei  (missing_nuclei)", [
            ("How it is flagged", "Nuclei counted in total: labels 1-9 drawn + real extra nuclei. A file with missing "
             "numbers but 9 nuclei in total (numbered outside 1-9) is kept and flagged."),
            ("How it is corrected", "Fewer than 9 nuclei: the file is deleted (its row stays, with the missing nuclei); "
             "a copy is kept in DATA/DELINEATION_BEFORE_FIX."),
            ("Numbers", num("missing_nuclei") + f" Review: deletions {scores.get('nuclei', '–')}."),
            ("Example", "C_004_2_8_5: " + fix_text("C_004_2_8_5", "missing_nuclei")),
        ], fig_labels_before_after("C_004_2_8_5", [7, 8], "Nuclei 7 (brown) and 8 (purple) not drawn; file deleted."),
            height=0.5)

        text_page(pdf, "Points far from the nuclei  (far_points)", [
            ("How it is flagged", "The main structure grows from the largest piece of the whole mask (and the largest "
             "of the other side), taking every piece within 10 mm; what is left is far (the viewer's 'outside the "
             "frame', every one confirmed by the reviewer)."),
            ("How it is corrected", "The far voxels are removed (set to 0)."),
            ("Numbers", num("far_points") + f" Review: {scores.get('far', '–')}."),
            ("Example", "C_012_2_9_3: " + fix_text("C_012_2_9_3", "far_points")),
        ], fig_removed("C_012_2_9_3", "Projections of the whole volume. Gold: the delineation kept; red: removed; "
                                      "grey: the others.", projection=True), height=0.3)

        text_page(pdf, "3. Stray points  (stray_points)", [
            ("How it is flagged", "For each label and side, the largest piece is the block; another piece more than 3 mm "
             "from it is stray, unless at least half of it lies where most other raters draw a nucleus (inside the "
             "thalamus: rejected by the reviewer) or it has >= 50 voxels within 5 mm (a nucleus cut by a gap)."),
            ("How it is corrected", "The stray voxels are removed (set to 0)."),
            ("Numbers", num("stray_points") + f" Review: {scores.get('stray', '–')}."),
            ("Example", "C_015_2_9_3: " + fix_text("C_015_2_9_3", "stray_points")
             + " (fragments confirmed by the reviewer)"),
        ], fig_removed("C_015_2_9_3", "Top row: before (removed voxels in red); bottom row: after. Gold contour: the "
                                      "whole delineation; grey: the others."), height=0.5)

        gap = fix_text("C_011_2_9_3", "missing_frames")
        text_page(pdf, "5. Missing frames  (missing_frames)", [
            ("How it is flagged", "Per label and side, an empty slice (or run of slices) along x, y or z between drawn "
             "slices, both parts having >= 3 voxels (reviewer's choice: every gap with a 1-voxel part was rejected)."),
            ("How it is corrected", "Not corrected (flag only, reviewer's decision): no slice is invented."),
            ("Numbers", num("missing_frames") + f" Review: {scores.get('gap', '–')}."),
            ("Example", "C_011_2_9_3: " + gap),
        ], fig_gap("C_011_2_9_3", 8, "R", "z", 134, "Dashed blue line: the empty slice z = 134 of L8 right (gold); "
                                                    "grey: the others' L8."), height=0.3)

        text_page(pdf, "6. Incomplete delineation  (incomplete)", [
            ("How it is flagged", "(a) A nucleus drawn on one side only. (b) L3 drawn partially (the reviewer's cases: its "
             "inferior part missing): with >= 2 other raters, L3 covers < 65 % of their L3, or its lowest slice is >= 3 "
             "slices above theirs; without, its lowest slice is >= 2 slices above those of L2 and L8. (c) L3 much too "
             "small: under half of the others' median (or of the typical 990 voxels per side)."),
            ("How it is corrected", "Not corrected (flag only): nothing is drawn for the rater."),
            ("Numbers", num("incomplete") + f" Review: {scores.get('incomplete', '–')}."),
            ("Examples", "C_007_2_8_7: " + fix_text("C_007_2_8_7", "incomplete")[:150] + "\nC_001_1_1_2: "
             + fix_text("C_001_1_1_2", "incomplete") + "\nC_031_2_11_7: " + fix_text("C_031_2_11_7", "incomplete")[:150]),
        ], fig_contour([("C_007_2_8_7", 3, "L", "C_007_2_8_7 L3 left"), ("C_001_1_1_2", 3, "L", "C_001_1_1_2 L3 left"),
                        ("C_031_2_11_7", 6, "R", "C_031_2_11_7 L6 right")],
                       "Gold: the rater's nucleus; grey: how often the others draw it. Row 1: inferior part missing; "
                       "row 2: far too small; row 3: not drawn on the right."), height=0.6)

        text_page(pdf, "How to check it", [
            ("Viewer", "RESULTS/viewer/index.html: per delineation, every problem flagged with what was done; confirm / "
             "reject / add errors and export the review (CSV) into RESULTS/error_report/. RESULTS/viewer/before_after.html: "
             "every corrected file before and after."),
            ("Scores", "python ANALYSIS/flag_benchmark.py --name <label> compares the flagging with every review exported "
             "(report in RESULTS/flag_benchmark/<run>/report.md: errors missed, rejected items still flagged, flags on "
             "nothing marked). A list of 53 delineations to check first: "
             "RESULTS/flag_benchmark/2026-11-30_2039_step3-final-all-scans/to_review.csv."),
            ("Limits", "Rules learnt from one reviewer on 34 C scans. The gap rule also flags 10 of the 22 gaps the "
             "reviewer rejected; the L3 coverage threshold is close to normal variation. Label names (L3 = yellow) are "
             "an assumption (colors.md). Details: ANALYSIS/docs/analysis_output.md and flagging_improvement_plan.md."),
        ])
    print(f"Report: {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
