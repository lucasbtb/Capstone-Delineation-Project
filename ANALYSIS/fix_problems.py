"""
fix_problems.py — Further problems of the cleaned delineations (analysis_instructions.md,
"Further problems and fix_problems.py").

Works on DATA/DELINEATION_CLEAN (output of build_clean_data.py) and its delineations.csv.

One function per problem, all with the same signature:
    problem(d, no_changes=False) -> (flag, fix)
  d           one delineation (class Delineation: its row, its file, its voxels, the other raters of its scan)
  flag        True if the delineation has the problem
  fix         standardised text of what was done ('' if nothing): e.g. 'deleted: missing 9',
              or 'not fixed (no_changes): missing 9' when no_changes=True
  no_changes  True: only flag, never touch the file. False: fix the file IN PLACE.

Before a fix changes or deletes a file for the first time, the file is copied to
DATA/DELINEATION_BEFORE_FIX/<scan>/<same name> (state written by build_clean_data.py). The copy is never
overwritten by a rerun, so it always holds the state before ANY fix; build_clean_data.py empties the folder.
The before / after page of the viewer (ANALYSIS/viewer/build_before_after.py) compares it with the clean file.

run_problem() applies one problem to every delineation (or to some of them) and writes the two columns
'<name>_flag' and '<name>_fix' into delineations.csv. The table is saved right after every file that a fix
changes (and at the end of each problem), so the files and the table never get out of sync. Delineations whose file was deleted by an earlier fix
are skipped (their columns keep the values that explain why they were deleted).

History is never lost on a rerun (merge_history): a '<name>_fix' cell keeps every earlier action
('fixed: ...', 'deleted: ...'), separated by ' | ', followed by the current status if the problem remains
('not fixed (...): ...'); '<name>_flag' stays True once the problem was fixed. A rerun that finds nothing new
leaves the table unchanged. Every action is also appended to RESULTS/fix_problems_log.csv
(time, problem, index, delineation, fix); build_clean_data.py resets that log with DELINEATION_CLEAN.
Check: python ANALYSIS/tests/test_rerun.py

Problems (PROBLEMS below, in their run order; swapped_labels first so that relabelled files are not deleted,
extra_nuclei before nuclei so that labels outside 1-9 are matched instead of the file being deleted):
  swapped_labels  4. swapped labels                                  -> implemented: labels renumbered
  extra_nuclei    1. more than 9 nuclei                              -> implemented: best 9 kept, the rest set to 0
  nuclei          2. fewer than 9 nuclei (or empty mask)             -> implemented: the file is deleted
  lr_flip            left-right orientation                          -> not implemented yet
  stray_points    3. stray points                                    -> implemented: stray voxels set to 0
  incomplete         incomplete delineation                          -> not implemented yet
  far_points      6. points placed far from the nuclei by mistake    -> not implemented yet
  stopped_halfway 7. rater stopped halfway through the delineation   -> not implemented yet
  missing_frames  8. missing frames (slices)                         -> implemented: flag only (no fix defined)
  shifted_scan    9. shifted delineation / wrong scan                -> not implemented yet

Usage:
  python ANALYSIS/fix_problems.py                                 # every implemented problem, fixing
  python ANALYSIS/fix_problems.py --no-changes                    # only flag, change no file
  python ANALYSIS/fix_problems.py --problem nuclei                # a single problem
  python ANALYSIS/fix_problems.py --delineation C_001_1_3_2       # a single delineation (name or index)
Rerunning build_clean_data.py restores DELINEATION_CLEAN and removes these columns.
"""

import argparse
import csv
import gzip
import os
import shutil
import sys
from datetime import datetime
from functools import cached_property
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd
from scipy import ndimage

from helpers import get_labels, load

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "DATA" / "DELINEATION_CLEAN"
TABLE = CLEAN / "delineations.csv"
BEFORE_NAME = "DELINEATION_BEFORE_FIX"  # next to CLEAN: copy of every file before its first fix
LOG = ROOT / "RESULTS" / "fix_problems_log.csv"  # every action that changed a file, appended run after run
LOG_FIELDS = ["time", "problem", "index", "delineation", "fix"]


# ================================================================ one delineation
class Delineation:
    """One row of delineations.csv and its file. Voxels are read on first use."""

    def __init__(self, table, index):
        self.table, self.index = table, index
        self.row = table.loc[index]
        self.path = ROOT / self.row["filepath"]
        self.name = self.path.name.removesuffix(".nii.gz")  # e.g. 'C_001_1_3_2'

    @property
    def exists(self):
        return self.path.exists()

    @cached_property
    def image(self):
        img = load(self.path)[1]
        if img is None:
            raise ValueError(f"unreadable delineation: {self.path}")
        return img

    @cached_property
    def data(self):
        return np.asarray(self.image.dataobj)

    def peers(self):
        """The other delineations of the same scan whose file still exists."""
        same = ((self.table.scantype == self.row["scantype"]) & (self.table.delineationID == self.row["delineationID"])
                & (self.table.session == self.row["session"]) & (self.table.index != self.index))
        return [d for d in (Delineation(self.table, i) for i in self.table.index[same]) if d.exists]

    @property
    def before_path(self):
        """Where the file is copied before its first fix: DATA/DELINEATION_BEFORE_FIX/<scan>/<name>.nii.gz."""
        return CLEAN.parent / BEFORE_NAME / self.path.relative_to(CLEAN)

    def keep_original(self):
        """Copies the file to before_path, unless a copy exists (an earlier fix already made it: it is the
        state before any fix and must stay so)."""
        dst = self.before_path
        if dst.exists():
            return
        dst.parent.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_name(dst.name + ".part")  # copied then renamed: never a half-written copy
        shutil.copy2(self.path, tmp)
        os.replace(tmp, dst)

    def save(self, data):
        """Replaces the file IN PLACE with new voxels (same grid, header and data type).
        The file before its first fix is kept in DELINEATION_BEFORE_FIX (keep_original)."""
        self.keep_original()
        img = self.image.__class__(np.asarray(data).astype(self.image.get_data_dtype()),
                                   self.image.affine, self.image.header)
        tmp = self.path.with_name(self.path.name + ".part")  # written then renamed: never half-written
        tmp.write_bytes(gzip.compress(img.to_bytes(), compresslevel=6))
        os.replace(tmp, self.path)
        self.__dict__.pop("image", None)
        self.__dict__.pop("data", None)

    def delete(self):
        """Removes the file from DELINEATION_CLEAN (its row stays in delineations.csv).
        A copy is kept in DELINEATION_BEFORE_FIX (keep_original)."""
        self.keep_original()
        self.path.unlink()


# ================================================================ problems
EXPECTED_LABELS = set(range(1, 10))  # 9 thalamic nuclei, 0 = background


def nuclei(d, no_changes=False):
    """2. Fewer nuclei than labels 1-9 (missing label or empty mask). Fix: the file is deleted.
    Extra labels (more than 9 nuclei) are problem 1, `extra_nuclei`, which runs before."""
    labels = get_labels(d.data)
    missing = EXPECTED_LABELS - labels
    if not labels:
        detail = "empty mask"
    elif missing:
        detail = "missing " + " ".join(map(str, sorted(missing)))
    else:
        return False, ""
    if no_changes:
        return True, f"not fixed (no_changes): {detail}"
    d.delete()
    return True, f"deleted: {detail}"


def lr_flip(d, no_changes=False):
    """2. Left-right orientation of the mask compared with the other raters (d.peers())."""
    raise NotImplementedError


KEPT_PIECES = 2       # each nucleus is drawn in both hemispheres: its 2 largest pieces are the main structure
STRAY_MARGIN_MM = 5   # a piece closer than this to the main structure is kept: part of the nucleus cut by
                      # 1-4 empty slices (missing frames, problem 8), not a stray point (2 mm removed real pieces)
CONNECTIVITY = np.ones((3, 3, 3), bool)  # 26-connectivity: voxels touching by a face, an edge or a corner


def stray_points(d, no_changes=False):
    """3. Stray points: for each label, its 2 largest connected pieces (left and right) are the main structure;
    any other piece farther than STRAY_MARGIN_MM from them is stray. Fix: the stray voxels are set to 0."""
    data = d.data
    if not data.any():
        return False, ""
    # all the work is done in the box around the delineation (+ margin): ~20x faster than the whole volume
    box = tuple(slice(max(s.start - STRAY_MARGIN_MM - 1, 0), s.stop + STRAY_MARGIN_MM + 1)
                for s in ndimage.find_objects((data != 0).astype(np.int8))[0])
    sub = data[box]
    spacing = d.image.header.get_zooms()[:3]
    stray = np.zeros(sub.shape, bool)
    details = []
    for label in sorted(get_labels(sub) or ()):
        pieces, n = ndimage.label(sub == label, CONNECTIVITY)
        if n <= KEPT_PIECES:
            continue
        sizes = np.bincount(pieces.ravel())
        sizes[0] = 0
        main_ids = np.argsort(sizes)[::-1][:KEPT_PIECES]
        dist = ndimage.distance_transform_edt(~np.isin(pieces, main_ids), sampling=spacing)
        # a piece is stray when all its voxels are farther than the margin from the main structure
        closest = ndimage.minimum(dist, pieces, index=np.arange(1, n + 1))
        stray_ids = [i + 1 for i, c in enumerate(closest) if c > STRAY_MARGIN_MM and i + 1 not in main_ids]
        if stray_ids:
            removed = np.isin(pieces, stray_ids)
            stray |= removed
            details.append(f"label {label}: {len(stray_ids)} pieces, {int(removed.sum())} voxels")
    if not details:
        return False, ""
    detail = f"{int(stray.sum())} voxels removed ({'; '.join(details)})"
    if no_changes:
        return True, f"not fixed (no_changes): {detail}"
    cleaned = data.copy()
    cleaned[box][stray] = 0
    d.save(cleaned)
    return True, f"fixed: {detail}"


def incomplete(d, no_changes=False):
    """4. Incomplete delineation."""
    raise NotImplementedError


MIN_RATERS = 3          # the consensus of "the others" needs at least 2 peers (3 raters in total)
DICE_RELABEL = 0.5      # a single label is relabelled when its Dice with the consensus nucleus is above this
FLAG_DICE = 0.2         # below this the delineation barely overlaps the consensus: not a label swap, not flagged
CYCLE_MEAN_DICE = 0.5   # labels that trade places (7<->9, 7->8->9->7...) are judged TOGETHER: relabelled when
CYCLE_MIN_DICE = 0.3    # their mean Dice is >= 0.5 and none is below 0.3


def _dice(overlap, size_a, size_b):
    return 2.0 * overlap / (size_a + size_b) if size_a + size_b else 0.0


def _consensus(peer_arrays, shape):
    """Majority vote of the peers over the nuclei 1-9: a voxel gets nucleus c when MORE than half of the
    peers say c (so with 2 peers both must agree). Labels outside 1-9 vote for nothing."""
    n = len(peer_arrays)
    votes = np.zeros((len(EXPECTED_LABELS) + 1,) + shape, np.uint8)
    for arr in peer_arrays:
        for c in EXPECTED_LABELS:
            votes[c] += (arr == c)
    win = votes[1:] * 2 > n
    return np.where(win.any(axis=0), win.argmax(axis=0) + 1, 0)


def _cycles(moved):
    """Groups of labels that trade places: following label -> its best nucleus comes back to the start."""
    cycles, seen = [], set()
    for start in moved:
        path, cur = [], start
        while cur in moved and cur not in path and cur not in seen:
            path.append(cur)
            cur = moved[cur][0]
        if cur in path:
            cycles.append(path[path.index(cur):])
        seen.update(path)
    return cycles


def swapped_labels(d, no_changes=False):
    """5. Swapped labels: each label of the delineation (also 10-13, 35...) is matched to the nucleus of the
    consensus of the OTHER raters of the same scan (majority vote, without the delineation itself) that it
    overlaps most. A label whose best match is not itself is relabelled when its Dice with that nucleus is
    > 0.5 (and better than the identity's), or when it belongs to a group of labels that trade places and the
    group as a whole is good (mean Dice >= 0.5, none below 0.3). Relabelling is simultaneous (real swaps work).
    Otherwise it is only flagged; matches with a Dice < 0.2 are ignored (not a label problem: shifted scan...).
    Scans with fewer than 3 raters are only flagged (check in the viewer).
    Must run BEFORE `nuclei`, which would delete the delineation for its labels outside 1-9."""
    data = d.data
    if not data.any():
        return False, ""
    peers = [p for p in d.peers() if p.data.shape == data.shape]
    if len(peers) + 1 < MIN_RATERS:
        n = len(peers) + 1
        return True, f"not fixed (only {n} rater{'s' if n != 1 else ''}, < {MIN_RATERS}): check manually in the viewer"

    # work in the box around everything that is labelled (delineation + peers)
    union = data != 0
    for p in peers:
        union |= p.data != 0
    box = ndimage.find_objects(union.astype(np.int8))[0]
    sub = data[box]
    consensus = _consensus([p.data[box] for p in peers], sub.shape)
    if not consensus.any():
        return True, "not fixed (empty consensus of the other raters): check manually in the viewer"

    cons_size = np.bincount(consensus.ravel(), minlength=len(EXPECTED_LABELS) + 1)
    labels = [int(l) for l in np.unique(sub[sub != 0])]
    best = {}  # label -> (best nucleus, its Dice, Dice of the identity)
    for label in labels:
        mask = sub == label
        overlap = np.bincount(consensus[mask], minlength=len(EXPECTED_LABELS) + 1)
        overlap[0] = 0  # background of the consensus is not a nucleus
        if not overlap.any():
            continue  # touches no consensus nucleus: nothing to match (extra labels are problem `nuclei`)
        c = int(overlap.argmax())
        identity = _dice(overlap[label], mask.sum(), cons_size[label]) if label in EXPECTED_LABELS else 0.0
        best[label] = (c, _dice(overlap[c], mask.sum(), cons_size[c]), identity)

    # best match is not the identity, and the overlap is big enough to be about labels (not about position)
    moved = {l: v for l, v in best.items() if v[0] != l and v[1] >= FLAG_DICE}
    if not moved:
        return False, ""

    relabel = {l: v[0] for l, v in moved.items() if v[1] > DICE_RELABEL and v[1] > v[2]}
    for cycle in _cycles(moved):
        dices = [moved[l][1] for l in cycle]
        if len(cycle) > 1 and np.mean(dices) >= CYCLE_MEAN_DICE and min(dices) >= CYCLE_MIN_DICE:
            relabel.update({l: moved[l][0] for l in cycle})

    final = [relabel.get(l, l) for l in labels]
    text = lambda items: ", ".join(f"{l}->{v[0]} (Dice {v[1]:.2f})" for l, v in items)
    if relabel and len(set(final)) < len(final):  # two labels would end up with the same nucleus
        return True, f"not fixed (relabelling would merge labels): {text(moved.items())}"
    if not relabel:
        return True, f"not fixed (Dice too low to relabel): {text(moved.items())}"

    detail = text((l, moved[l]) for l in relabel)
    left = {l: v for l, v in moved.items() if l not in relabel}
    if left:
        detail += f"; flagged only: {text(left.items())}"
    if no_changes:
        return True, f"not fixed (no_changes): {detail}"
    fixed = data.copy()
    for label, c in relabel.items():
        fixed[data == label] = c  # compared with the ORIGINAL voxels: simultaneous, no label is relabelled twice
    d.save(fixed)
    return True, f"fixed: relabelled {detail}"


def extra_nuclei(d, no_changes=False):
    """1. More than 9 nuclei (more than 9 different labels). The delineation is flagged for review, then
    only the 9 labels that best match the nuclei of the other delineations of the scan are kept.
    The other delineations = consensus of the OTHER raters of the same scan (majority vote, as in
    swapped_labels). Matching is greedy, one pair at a time: the (label, consensus nucleus) pair with the
    highest Dice is assigned (the label takes that nucleus's number), both are removed from consideration,
    and so on until the 9 nuclei are assigned or no label overlaps a free nucleus. Unassigned labels are set
    to 0. If fewer than 9 nuclei could be assigned, problem 2 (`nuclei`) deletes the file afterwards.
    Scans with fewer than 3 raters (no reliable consensus) are only flagged.
    Idempotent: a fixed file has at most 9 labels and is not flagged again."""
    data = d.data
    labels = sorted(get_labels(data) or ())
    if len(labels) <= len(EXPECTED_LABELS):
        return False, ""
    count = f"{len(labels)} labels ({' '.join(map(str, labels))})"
    peers = [p for p in d.peers() if p.data.shape == data.shape]
    if len(peers) + 1 < MIN_RATERS:
        n = len(peers) + 1
        return True, f"not fixed (only {n} rater{'s' if n != 1 else ''}, < {MIN_RATERS}): {count}, check manually in the viewer"

    # work in the box around everything that is labelled (delineation + peers)
    union = data != 0
    for p in peers:
        union |= p.data != 0
    box = ndimage.find_objects(union.astype(np.int8))[0]
    sub = data[box]
    consensus = _consensus([p.data[box] for p in peers], sub.shape)
    if not consensus.any():
        return True, f"not fixed (empty consensus of the other raters): {count}, check manually in the viewer"

    # Dice of every (label, consensus nucleus) pair that overlaps
    cons_size = np.bincount(consensus.ravel(), minlength=len(EXPECTED_LABELS) + 1)
    pairs = []
    for label in labels:
        mask = sub == label
        overlap = np.bincount(consensus[mask], minlength=len(EXPECTED_LABELS) + 1)
        for c in EXPECTED_LABELS:
            if overlap[c]:
                pairs.append((_dice(overlap[c], mask.sum(), cons_size[c]), label, c))

    # greedy: strongest match first; ties broken by label then nucleus number, so the result is reproducible
    assigned, taken = {}, set()  # label -> (nucleus, Dice); nuclei already given to a label
    for dice_lc, label, c in sorted(pairs, key=lambda t: (-t[0], t[1], t[2])):
        if label not in assigned and c not in taken:
            assigned[label] = (c, dice_lc)
            taken.add(c)
            if len(assigned) == len(EXPECTED_LABELS):
                break

    discarded = [l for l in labels if l not in assigned]
    voxels = {l: int((data == l).sum()) for l in discarded}
    parts = [f"{count}; kept " + ", ".join(
        f"{l}" + (f"->{c}" if c != l else "") + f" (Dice {v:.2f})" for l, (c, v) in sorted(assigned.items()))]
    parts.append("discarded " + ", ".join(f"{l} ({voxels[l]} voxels)" for l in discarded))
    unassigned = sorted(EXPECTED_LABELS - {c for c, _ in assigned.values()})
    if unassigned:
        parts.append("nuclei not matched: " + " ".join(map(str, unassigned)))
    detail = "; ".join(parts)
    if no_changes:
        return True, f"not fixed (no_changes): {detail}"
    fixed = np.zeros_like(data)
    for label, (c, _) in assigned.items():
        fixed[data == label] = c  # compared with the ORIGINAL voxels: simultaneous, no label is relabelled twice
    d.save(fixed)
    return True, f"fixed: {detail}"


def far_points(d, no_changes=False):
    """6. Points placed far from the nuclei by mistake."""
    raise NotImplementedError


def stopped_halfway(d, no_changes=False):
    """7. The rater stopped halfway through the delineation."""
    raise NotImplementedError


AXIS_NAMES = "xyz"  # RAS grid: x = sagittal slices (left-right), y = coronal, z = axial
MIN_PART_VOXELS = 20  # both parts around a gap must have at least this many voxels: a forgotten slice cuts a
                      # nucleus in two real blocks; with any size, 138 of 385 files were flagged, half of the gaps
                      # having <= 3 voxels on one side (specks next to the nucleus). With 20: 25 files


def missing_frames(d, no_changes=False):
    """8. Missing frames (instructions: problem 6). The delineation is read as 2D slices along each of the 3 axes:
    for each label and each side (left / right nucleus), a slice that is empty while slices before and after it
    are drawn is a missing frame (runs of several empty slices are reported as one gap), if the parts before and
    after the gap both have at least MIN_PART_VOXELS voxels (a nucleus cut in two, not a speck). Flag only: the
    instructions define no fix, so no file is changed (no_changes does not matter). The fix column lists the spots,
    in voxel coordinates of the volume: e.g. 'flag only: 2 gaps (label 4 R: z 87; label 7 L: y 120-121)'."""
    data = d.data
    if not data.any():
        return False, ""
    coords = np.argwhere(data)
    lo, hi = coords.min(0), coords.max(0) + 1
    crop = data[lo[0]:hi[0], lo[1]:hi[1], lo[2]:hi[2]]
    cx = coords[:, 0].mean() - lo[0]  # left-right centre of the delineation (RAS: small x = left)
    gaps = []
    for label in sorted(get_labels(crop) or ()):
        pieces, n = ndimage.label(crop == label, CONNECTIVITY)
        centres = ndimage.center_of_mass(pieces > 0, pieces, range(1, n + 1))
        # side of each piece = side of its centre (as in the viewer): a gap cutting a nucleus in two
        # leaves both halves on the same side, while the left and right nuclei are never compared
        for side, on_side in (("L", lambda c: c[0] < cx), ("R", lambda c: c[0] >= cx)):
            ids = [i + 1 for i, c in enumerate(centres) if on_side(c)]
            if not ids:
                continue
            mask = np.isin(pieces, ids)
            for axis in range(3):
                per_slice = mask.sum(axis=tuple(a for a in range(3) if a != axis))  # voxels in each slice
                drawn = np.nonzero(per_slice)[0]
                for i in np.nonzero(np.diff(drawn) > 1)[0]:
                    before, after = per_slice[:drawn[i] + 1].sum(), per_slice[drawn[i + 1]:].sum()
                    if min(before, after) < MIN_PART_VOXELS:
                        continue  # a speck next to the nucleus, not a nucleus cut in two by a forgotten slice
                    first, last = drawn[i] + 1 + lo[axis], drawn[i + 1] - 1 + lo[axis]
                    where = f"{first}" if first == last else f"{first}-{last}"
                    gaps.append(f"label {label} {side}: {AXIS_NAMES[axis]} {where}")
    if not gaps:
        return False, ""
    return True, f"flag only: {len(gaps)} gap{'s' if len(gaps) > 1 else ''} ({'; '.join(gaps)})"


def shifted_scan(d, no_changes=False):
    """9. Shifted delineation / wrong scan (compare with d.peers())."""
    raise NotImplementedError


# Run order: swapped_labels FIRST (instructions: before problems 1-2), so that a delineation whose nuclei are
# only numbered differently (e.g. 9 drawn as 35) is relabelled instead of being deleted by `nuclei`; then
# extra_nuclei before nuclei, so that labels outside 1-9 are matched instead of the file being deleted.
PROBLEMS = {f.__name__: f for f in (swapped_labels, extra_nuclei, nuclei, lr_flip, stray_points, incomplete,
                                    far_points, stopped_halfway, missing_frames, shifted_scan)}


# ================================================================ table and runner
def read_table():
    return pd.read_csv(TABLE, index_col="index", dtype={"delineationID": str, "raterID": str},
                       keep_default_na=False)


def save_table(table):
    tmp = TABLE.with_name(TABLE.name + ".part")
    table.to_csv(tmp, encoding="utf-8-sig")
    os.replace(tmp, TABLE)


ACTIONS = ("fixed", "deleted")  # fix texts that record a change of the file: never lost on a rerun
SEP = " | "                     # separates the successive entries of a _fix cell


def merge_history(previous, flag, fix):
    """Combines what an earlier run recorded with the result of this run, so that a rerun never erases a fix.
    previous: the current '<name>_fix' text ('' if none). Keeps every earlier action ('fixed: ...',
    'deleted: ...'), adds this run's action if it made one, and adds this run's status otherwise
    ('not fixed (...): ...'), which replaces the status of the previous run (a status describes the file now).
    Returns (flag, fix): flag stays True once the problem was fixed, even if the file has nothing left to fix.
    Idempotent: a rerun that finds nothing new returns exactly `previous`."""
    actions = [s for s in str(previous).split(SEP) if s.startswith(ACTIONS)]
    if fix.startswith(ACTIONS):
        actions.append(fix)
    elif fix:
        return True, SEP.join(actions + [fix])
    return bool(actions) or bool(flag), SEP.join(actions)


def log_actions(rows):
    """Appends the actions of a run to RESULTS/fix_problems_log.csv (never rewritten; reset by build_clean_data.py)."""
    if not rows:
        return
    LOG.parent.mkdir(exist_ok=True)
    new = not LOG.exists()
    with open(LOG, "a", newline="", encoding="utf-8-sig" if new else "utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=LOG_FIELDS)
        if new:
            writer.writeheader()
        writer.writerows(rows)


def run_problem(name, table, indices=None, no_changes=False):
    """Applies problem `name` to the delineations `indices` (default: all) and fills
    '<name>_flag' / '<name>_fix', keeping what earlier runs recorded (merge_history). Every action that
    changes a file is also appended to RESULTS/fix_problems_log.csv.
    Returns (nb flagged, nb checked), or None if not implemented yet."""
    func, flag_col, fix_col = PROBLEMS[name], f"{name}_flag", f"{name}_fix"
    flagged = checked = 0
    now = datetime.now().isoformat(timespec="seconds")
    for index in (table.index if indices is None else indices):
        d = Delineation(table, index)
        if not d.exists:
            continue  # deleted by an earlier fix: keep the columns that explain why
        try:
            flag, fix = func(d, no_changes=no_changes)
        except NotImplementedError:
            return None
        if fix.startswith(ACTIONS):
            log_actions([{"time": now, "problem": name, "index": index, "delineation": d.name, "fix": fix}])
        previous = table.loc[index, fix_col] if fix_col in table else ""
        flag, fix = merge_history(previous, flag, fix)
        if flag_col not in table:
            table[flag_col] = pd.Series("", index=table.index, dtype=object)
            table[fix_col] = pd.Series("", index=table.index, dtype=object)
        elif table[flag_col].dtype != object:
            # read back from the CSV, a column with empty cells is typed 'str' (pandas 3) and refuses booleans
            table[flag_col] = table[flag_col].astype(object)
            table[fix_col] = table[fix_col].astype(object)
        changed = fix != previous
        table.loc[index, flag_col], table.loc[index, fix_col] = bool(flag), fix
        if changed and not no_changes:
            save_table(table)  # the file may have just changed: save the table now, so both stay in sync
        flagged += bool(flag)
        checked += 1
    if checked:
        save_table(table)
    return flagged, checked


def find(table, delineation):
    """Index of a delineation given by its index or its name ('C_001_1_3_2')."""
    if delineation.isdigit() and int(delineation) in table.index:
        return int(delineation)
    match = table.index[table.filepath.str.endswith(f"/{delineation}.nii.gz")]
    if not len(match):
        sys.exit(f"Unknown delineation: {delineation}")
    return match[0]


def main(problems=None, delineation=None, no_changes=False):
    """Runs every problem (or `problems`) on every delineation (or only `delineation`)."""
    if not TABLE.exists():
        sys.exit(f"Missing {TABLE.relative_to(ROOT)}: run build_clean_data.py first")
    table = read_table()
    indices = None if delineation is None else [find(table, delineation)]
    print(f"{'Flagging only (no_changes)' if no_changes else 'Flagging and fixing'} "
          f"{'every delineation' if indices is None else table.loc[indices[0], 'filepath']}")
    for name in problems or PROBLEMS:
        result = run_problem(name, table, indices, no_changes)
        if result is None:
            print(f"   {name:16s} not implemented yet")
        else:
            print(f"   {name:16s} {result[0]:3d} flagged / {result[1]} checked")
    print(f"Table: {TABLE.relative_to(ROOT)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Flag and fix the further problems of DELINEATION_CLEAN.")
    parser.add_argument("--no-changes", action="store_true", help="only flag, do not modify any file")
    parser.add_argument("--problem", choices=list(PROBLEMS), action="append", help="run only this problem (repeatable)")
    parser.add_argument("--delineation", help="run only on this delineation (index or name, e.g. C_001_1_3_2)")
    args = parser.parse_args()
    main(args.problem, args.delineation, args.no_changes)
