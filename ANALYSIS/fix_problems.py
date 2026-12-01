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
changes (and at the end of each problem), so the files and the table never get out of sync; every save also
copies the table to RESULTS/CLEAN_DELINEATION/delineations.csv. Delineations whose file was deleted by an earlier fix
are skipped (their columns keep the values that explain why they were deleted).

History is never lost on a rerun (merge_history): a '<name>_fix' cell keeps every earlier action
('fixed: ...', 'deleted: ...'), separated by ' | ', followed by the current status if the problem remains
('not fixed (...): ...'); '<name>_flag' stays True once the problem was fixed. A rerun that finds nothing new
leaves the table unchanged. Every action is also appended to RESULTS/fix_problems_log.csv
(time, problem, index, delineation, fix); build_clean_data.py resets that log with DELINEATION_CLEAN.
Check: python ANALYSIS/tests/test_rerun.py

Problems (PROBLEMS below, in their run order). Their rules were learnt from the manual review made in the viewer
(ANALYSIS/docs/flagging_improvement_plan.md) and are scored against it by ANALYSIS/flag_benchmark.py:
  shifted_scan    8. shifted delineation / wrong scan  -> flag only (whole mask vs the others: Dice < 0.3)
  swapped_labels  4. swapped labels                    -> labels renumbered (consensus of the others); with fewer
                                                          than 3 usable raters, flagged when the anatomy says so
  extra_nuclei    1. more than 9 nuclei                -> outlier labels removed; real extra nuclei flagged, with
                                                          the nucleus their position suggests
  missing_nuclei  2. fewer than 9 nuclei (in total)    -> the file is deleted (the missing nuclei are listed)
  far_points      -  points far from the nuclei        -> far pieces (> 10 mm) set to 0 (not in the instructions' list:
                                                          the viewer's 'outside the frame', reviewer's decision)
  stray_points    3. stray points                      -> isolated pieces (> 3 mm, outside the thalamus) set to 0
  missing_frames  5. missing frames (slices)           -> flag only (no fix defined)
  incomplete      6. incomplete delineation            -> flag only (nucleus on one side only; L3 drawn partially)
  lr_flip         -  left-right orientation            -> not implemented (old list of problems)
  stopped_halfway 7. rater stopped halfway             -> not implemented (no case in the review)
still_flagged(row) lists the problems of BLOCKING still present in a row: staple.py leaves those delineations out.

Usage:
  python ANALYSIS/fix_problems.py                                 # every implemented problem, fixing
  python ANALYSIS/fix_problems.py --no-changes                    # only flag, change no file
  python ANALYSIS/fix_problems.py --problem stray_points          # a single problem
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
from scipy.optimize import linear_sum_assignment
from scipy.spatial import cKDTree

from helpers import get_labels, load

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "DATA" / "DELINEATION_CLEAN"
TABLE = CLEAN / "delineations.csv"
BEFORE_NAME = "DELINEATION_BEFORE_FIX"  # next to CLEAN: copy of every file before its first fix
LOG = ROOT / "RESULTS" / "fix_problems_log.csv"  # every action that changed a file, appended run after run
LOG_FIELDS = ["time", "problem", "index", "delineation", "fix"]


# ================================================================ one delineation
_VOXELS = {}       # voxels of the files read recently, shared by the Delineation objects (the peers of a scan)
_PEER_INFO = {}    # per file version: (nuclei in total, labels the anatomy puts in each other's place)
VOXEL_CACHE = 24   # files kept (a scan has up to ~10 raters)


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

    @property
    def key(self):
        """Identifies the current version of the file (a fixed file gets a new key)."""
        stat = self.path.stat()
        return str(self.path), stat.st_mtime_ns, stat.st_size

    @cached_property
    def data(self):
        key = self.key
        if key not in _VOXELS:
            if len(_VOXELS) >= VOXEL_CACHE:
                _VOXELS.pop(next(iter(_VOXELS)))
            _VOXELS[key] = np.asarray(self.image.dataobj)
            _VOXELS[key].flags.writeable = False  # shared between Delineation objects: copy before changing
        return _VOXELS[key]

    def peers(self):
        """The other delineations of the same scan whose file still exists."""
        same = ((self.table.scantype == self.row["scantype"]) & (self.table.delineationID == self.row["delineationID"])
                & (self.table.session == self.row["session"]) & (self.table.index != self.index))
        return [d for d in (Delineation(self.table, i) for i in self.table.index[same]) if d.exists]

    def is_flagged(self, problem):
        """True if the table flags `problem` for this delineation (this run or an earlier one)."""
        column = f"{problem}_flag"
        return column in self.table and str(self.table.loc[self.index, column]) == "True"

    def usable_peers(self):
        """The other raters without those flagged shifted (their nuclei are drawn in another place)."""
        return [p for p in self.peers() if not p.is_flagged("shifted_scan")]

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
# Rules learnt from the manual review made in the viewer (ANALYSIS/docs/flagging_improvement_plan.md, sections 4 and
# 7). Their scores against that review: python ANALYSIS/flag_benchmark.py. Grid: 1 mm voxels (build_clean_data.py).
EXPECTED_LABELS = set(range(1, 10))  # 9 thalamic nuclei, 0 = background
CONNECTIVITY = np.ones((3, 3, 3), bool)  # 26-connectivity: voxels touching by a face, an edge or a corner
MIN_RATERS = 3  # a consensus of "the others" needs at least 2 of them (3 raters in total)


def _box(*arrays, margin=0):
    """Slices of the box around every non-zero voxel of the arrays (+ margin), None if they are all empty."""
    union = np.zeros(arrays[0].shape, bool)
    for a in arrays:
        union |= a != 0
    if not union.any():
        return None
    return tuple(slice(max(s.start - margin, 0), s.stop + margin)
                 for s in ndimage.find_objects(union.astype(np.int8))[0])


def _sides(array, cx=None):
    """Masks of the left and right halves, split at x = cx (default: the left-right centre of the non-zero voxels
    of `array`; RAS: small x = left)."""
    if cx is None:
        cx = np.argwhere(array).mean(0)[0]
    left = np.broadcast_to((np.arange(array.shape[0]) < cx)[:, None, None], array.shape)
    return {"L": left, "R": ~left}


def _majority(arrays, value=None, strict=True):
    """Voxels drawn by more than half of the arrays (strict=False: at least half). value None: any nucleus."""
    votes = np.zeros(arrays[0].shape, np.int16)
    for a in arrays:
        votes += (a != 0) if value is None else (a == value)
    return votes * 2 > len(arrays) if strict else votes * 2 >= len(arrays)


def _dice(overlap, size_a, size_b):
    return 2.0 * overlap / (size_a + size_b) if size_a + size_b else 0.0


def _peer_info(p):
    """(number of nuclei in total, anatomy_swaps) of a delineation, cached per version of its file."""
    key = p.key
    if key not in _PEER_INFO:
        labels = get_labels(p.data) or set()
        total = len(labels & EXPECTED_LABELS) + len(classify_extra(p.data)[1]) if labels else 0
        _PEER_INFO[key] = (total, anatomy_swaps(p.data))
    return _PEER_INFO[key]


def _peer_arrays(d, usable=True, swapped_too=True):
    """Voxels of the other raters of the scan, same grid, not empty, without those that missing_nuclei will delete
    (fewer than 9 nuclei in total). usable=True: also without those flagged shifted; swapped_too=False: also without
    those whose labels the anatomy puts in each other's place."""
    peers = d.usable_peers() if usable else d.peers()
    out = []
    for p in peers:
        if p.data.shape != d.data.shape or not p.data.any():
            continue
        total, swaps = _peer_info(p)
        if total >= len(EXPECTED_LABELS) and (swapped_too or not swaps):
            out.append(p.data)
    return out


# ---------------------------------------------------------------- 8. shifted delineation (runs first)
SHIFT_DICE = 0.3  # whole mask vs the others' region: the reviewer's 4 shifted ones 0.01-0.29, the others >= 0.6


def shifted_scan(d, no_changes=False):
    """8. Shifted delineation / wrong scan, flag only. The whole mask (every nucleus together) is
    compared with the region where at least half of the other raters of the scan draw a nucleus: a Dice below 0.3
    means the delineation was drawn in another place. With a single other rater a low Dice cannot tell which of the
    two is shifted (the position in the grid does not help: subjects differ by up to 27 mm): both are flagged, to be
    checked in the viewer. Runs first: the next problems leave flagged delineations out of the others' consensus."""
    data = d.data
    others = _peer_arrays(d, usable=False)
    if not data.any() or not others:
        return False, ""
    mine, region = data != 0, _majority(others, strict=False)
    dice = _dice((mine & region).sum(), mine.sum(), region.sum())
    if dice >= SHIFT_DICE:
        return False, ""
    if region.any():
        offset = np.argwhere(mine).mean(0) - np.argwhere(region).mean(0)
        where = ", ".join(f"{a} {v:+.0f}" for a, v in zip("xyz", offset))
    else:
        where = "? (the others do not overlap each other)"
    if len(others) == 1:
        return True, (f"flag only (only 2 raters, one of them is shifted: check in the viewer): Dice {dice:.2f} "
                      f"with the other rater, centre {where} voxels")
    return True, f"flag only: Dice {dice:.2f} with the others' region, centre {where} voxels"


# ---------------------------------------------------------------- anatomy (typical position of each nucleus)
# Median position of each label's centre relative to the centre of all the labelled voxels of its side, and its
# spread (standard deviation), in mm (x towards the midline, y anterior, z superior). Learnt on 2026-11-30 from the
# 425 delineations of DATA/DELINEATION_CLEAN (python ANALYSIS/flag_benchmark.py --anatomy recomputes it).
ANATOMY = {
    1: ((6.6, 10.2, 6.5), (1.4, 1.9, 1.5)),
    2: ((3.3, 12.4, 0.7), (1.1, 1.0, 1.5)),
    3: ((-0.6, 5.2, 3.0), (0.6, 0.9, 1.1)),
    4: ((-2.5, -7.5, -1.5), (0.8, 0.8, 0.9)),
    5: ((-9.5, -3.3, -11.0), (1.8, 2.3, 1.2)),
    6: ((-0.8, -5.3, -9.6), (1.0, 1.6, 1.2)),
    7: ((2.2, -0.5, -3.4), (2.0, 0.9, 1.2)),
    8: ((6.0, 2.0, 0.7), (1.6, 1.0, 1.1)),
    9: ((-4.6, -1.4, -0.9), (2.6, 1.0, 1.1)),
}
ANATOMY_MIN_VOXELS = 10  # a label with fewer voxels on a side has no position on that side
ANATOMY_GAIN = 3.0       # labels are in each other's place when the best assignment is closer by >= 3 (spread units):
                         # every swap of the reviewer >= 3.0


def label_positions(data):
    """{side: {label: position of its centre relative to the centre of the side}} (x towards the midline)."""
    box = _box(data)
    if box is None:
        return {}
    sub, out = data[box], {}
    for side, half in _sides(sub).items():
        m = (sub != 0) & half
        if not m.any():
            continue
        centre, pos = np.argwhere(m).mean(0), {}
        for label in np.unique(sub[m]):
            c = np.argwhere((sub == label) & half)
            if len(c) >= ANATOMY_MIN_VOXELS:
                rel = c.mean(0) - centre
                if side == "R":
                    rel[0] = -rel[0]  # the midline is on the left of the right side
                pos[int(label)] = rel
        out[side] = pos
    return out


def anatomy_assignment(data, only_1_9=True):
    """Best one-to-one assignment of the labels to the nuclei 1-9 by position, per side:
    {side: ({label: nucleus} for the labels assigned to another nucleus, gain)}. gain = how much closer (spread units)
    the labels 1-9 that move are to their new nucleus than to their own. only_1_9: labels outside 1-9 left out."""
    nuclei = sorted(ANATOMY)
    mu = np.array([ANATOMY[n][0] for n in nuclei])
    sd = np.array([ANATOMY[n][1] for n in nuclei])
    out = {}
    for side, pos in label_positions(data).items():
        labels = sorted(l for l in pos if l in ANATOMY or not only_1_9)
        if not labels:
            continue
        cost = np.array([np.sqrt((((pos[l] - mu) / sd) ** 2).sum(1)) for l in labels])
        moved, gain = {}, 0.0
        for i, j in zip(*linear_sum_assignment(cost)):
            label, nucleus = labels[i], nuclei[j]
            if label != nucleus:
                moved[label] = nucleus
                if label in ANATOMY:
                    gain += cost[i, nuclei.index(label)] - cost[i, j]
        out[side] = (moved, gain)
    return out


def anatomy_swaps(data):
    """Labels 1-9 that their position puts in another nucleus's place: {side: {label: nucleus}} (sides whose gain
    reaches ANATOMY_GAIN only)."""
    return {side: moved for side, (moved, gain) in anatomy_assignment(data).items() if moved and gain >= ANATOMY_GAIN}


def _sides_text(per_side):
    """{side: text} -> 'text (both sides)' or 'text (left); text (right)'."""
    if len(per_side) == 2 and per_side["L"] == per_side["R"]:
        return f"{per_side['L']} (both sides)"
    return "; ".join(f"{t} ({'left' if s == 'L' else 'right'})" for s, t in sorted(per_side.items()))


# ---------------------------------------------------------------- 4. swapped labels
DICE_RELABEL = 0.5      # a single label is relabelled when its Dice with the consensus nucleus is above this
FLAG_DICE = 0.2         # below this the delineation barely overlaps the consensus: not a label swap, not flagged
CYCLE_MEAN_DICE = 0.5   # labels that trade places (7<->9, 7->8->9->7...) are judged TOGETHER: relabelled when
CYCLE_MIN_DICE = 0.3    # their mean Dice is >= 0.5 and none is below 0.3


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


def _groups(moved):
    """Labels that move together: a label and the label whose nucleus it takes are in the same group."""
    groups, seen = [], set()
    for start in moved:
        if start in seen:
            continue
        group, todo = set(), [start]
        while todo:
            label = todo.pop()
            if label in group:
                continue
            group.add(label)
            todo += [l for l, v in moved.items() if v[0] == label or l == moved[label][0]]
        seen |= group
        groups.append(sorted(group))
    return groups


def swapped_labels(d, no_changes=False):
    """4. Swapped labels. The consensus = majority vote of the OTHER raters of the scan, without those flagged shifted
    and those whose labels the anatomy puts in each other's place (C_017_1, C_011_2: swapped or shifted others made
    the consensus wrong). With at least 2 such raters, the labels of the delineation (also 10-13, 35...) are assigned
    one-to-one to the consensus nuclei (best total Dice); a label assigned to another nucleus than its own, with a
    Dice >= 0.2 and better than its own, has moved. Moved labels are relabelled (instructions: Dice > 0.5; labels that
    trade places together: mean >= 0.5, none < 0.3), otherwise only flagged. With fewer usable raters, the anatomy
    decides (reviewer, 2026-11-30): flagged when the positions of the labels say they are swapped. The anatomy
    relabels by itself only when it is CLEAR (reviewer, step 4): the same relabelling on both sides (gain >= 3 on
    each) — with fewer usable raters, or when the consensus points the same way but its Dice is too low / would merge
    labels (never against the consensus). Otherwise flagged with the suggested relabelling. A shifted delineation is
    not checked (position problem). Must run BEFORE extra_nuclei / missing_nuclei, which count the nuclei."""
    data = d.data
    if not data.any() or d.is_flagged("shifted_scan"):
        return False, ""
    peers = _peer_arrays(d, swapped_too=False)
    box = _box(data, *peers)
    consensus = _consensus([p[box] for p in peers], data[box].shape) if len(peers) + 1 >= MIN_RATERS else None
    if consensus is None or not consensus.any():
        swaps = anatomy_swaps(data)
        if not swaps:
            return False, ""
        why = (f"only {len(peers) + 1} usable rater{'s' if peers else ''}, < {MIN_RATERS}" if consensus is None
               else "empty consensus of the other raters")
        clear = clear_anatomy(data)
        if clear:
            return _relabel(d, clear, f"(anatomy, both sides; {why})", no_changes)
        text = _sides_text({s: ", ".join(f"{l}->{n}" for l, n in sorted(m.items())) for s, m in swaps.items()})
        return True, f"not fixed ({why}): anatomy suggests {text}"

    sub = data[box]
    nuclei = sorted(EXPECTED_LABELS)
    labels = [int(l) for l in np.unique(sub[sub != 0])]
    cons_size = np.bincount(consensus.ravel(), minlength=len(nuclei) + 1)
    dice = np.zeros((len(labels), len(nuclei)))
    for i, label in enumerate(labels):
        mask = sub == label
        overlap = np.bincount(consensus[mask], minlength=len(nuclei) + 1)
        dice[i] = [_dice(overlap[c], mask.sum(), cons_size[c]) for c in nuclei]
    moved = {}  # label -> (nucleus, its Dice, Dice of the label with its own nucleus)
    for i, j in zip(*linear_sum_assignment(-dice)):
        label, nucleus = labels[i], nuclei[j]
        own = dice[i, nuclei.index(label)] if label in EXPECTED_LABELS else 0.0
        if nucleus != label and dice[i, j] >= FLAG_DICE and dice[i, j] > own:
            moved[label] = (nucleus, dice[i, j], own)
    if not moved:
        return False, ""

    relabel = {}
    for group in _groups(moved):
        dices = [moved[l][1] for l in group]
        if (len(group) == 1 and dices[0] > DICE_RELABEL) or \
                (len(group) > 1 and np.mean(dices) >= CYCLE_MEAN_DICE and min(dices) >= CYCLE_MIN_DICE):
            relabel.update({l: moved[l][0] for l in group})
    text = lambda items: ", ".join(f"{l}->{v[0]} (Dice {v[1]:.2f})" for l, v in items)
    final = [relabel.get(l, l) for l in labels]
    merge = relabel and len(set(final)) < len(final)  # two labels would end up with the same nucleus
    if merge or not relabel:
        clear = clear_anatomy(data)  # the consensus points the same way: a clear anatomy decides
        if clear and any(l in clear for l in moved) and all(clear[l] == v[0] for l, v in moved.items() if l in clear):
            why = "relabelling would merge labels" if merge else "Dice too low to relabel"
            return _relabel(d, clear, f"(anatomy, both sides; consensus agrees: {text(moved.items())}, {why})",
                            no_changes)
    if merge:
        return True, f"not fixed (relabelling would merge labels): {text(moved.items())}"
    if not relabel:
        return True, f"not fixed (Dice too low to relabel): {text(moved.items())}"
    detail = text((l, moved[l]) for l in relabel)
    left = {l: v for l, v in moved.items() if l not in relabel}
    status = f"not fixed (Dice too low to relabel): {text(left.items())}" if left else ""
    if no_changes:
        return True, f"not fixed (no_changes): {detail}" + (f"; flagged only: {text(left.items())}" if left else "")
    fixed = data.copy()
    for label, c in relabel.items():
        fixed[data == label] = c  # compared with the ORIGINAL voxels: simultaneous, no label is relabelled twice
    d.save(fixed)
    # the labels left are still swapped: action and status in one text, as a rerun will write them (merge_history)
    return True, f"fixed: relabelled {detail}" + (f"{SEP}{status}" if status else "")


def clear_anatomy(data):
    """The relabelling the anatomy gives when it is clear: the same on both sides (each with a gain >= ANATOMY_GAIN),
    one-to-one and not merging two labels; None otherwise."""
    swaps = anatomy_swaps(data)
    if set(swaps) != {"L", "R"} or swaps["L"] != swaps["R"]:
        return None
    mapping, labels = swaps["L"], get_labels(data) or set()
    final = [mapping.get(l, l) for l in labels]
    return mapping if len(set(final)) == len(final) else None


def _relabel(d, mapping, why, no_changes):
    """Relabels the delineation with `mapping` (simultaneously) and returns (flag, fix text)."""
    detail = ", ".join(f"{l}->{n}" for l, n in sorted(mapping.items())) + f" {why}"
    if no_changes:
        return True, f"not fixed (no_changes): {detail}"
    data, fixed = d.data, d.data.copy()
    for label, n in mapping.items():
        fixed[data == label] = n
    d.save(fixed)
    return True, f"fixed: relabelled {detail}"


# ---------------------------------------------------------------- 1. more than 9 nuclei, 2. fewer than 9 nuclei
OUTLIER_VOXELS = 50  # an extra label is an outlier with fewer voxels (the 2 specks: 5 and 11; real nuclei: 190-2,300)
OUTLIER_MM = 5       # ... or when every piece of it is farther than this from the nuclei 1-9


def classify_extra(data):
    """Labels outside 1-9: (outliers {label: (voxels, reason)}, real nuclei {label: voxels})."""
    extra = sorted((get_labels(data) or set()) - EXPECTED_LABELS)
    if not extra:
        return {}, {}
    sub = data[_box(data, margin=OUTLIER_MM + 1)]
    nuclei = np.isin(sub, list(EXPECTED_LABELS))
    dist = ndimage.distance_transform_edt(~nuclei) if nuclei.any() else np.full(sub.shape, np.inf)
    outliers, real = {}, {}
    for label in extra:
        mask = sub == label
        n = int(mask.sum())
        pieces, k = ndimage.label(mask, CONNECTIVITY)
        closest = ndimage.minimum(dist, pieces, index=np.arange(1, k + 1))
        if n < OUTLIER_VOXELS:
            outliers[label] = (n, f"< {OUTLIER_VOXELS} voxels")
        elif np.min(closest) > OUTLIER_MM:
            outliers[label] = (n, f"> {OUTLIER_MM} mm from the nuclei")
        else:
            real[label] = n
    return outliers, real


def extra_targets(data, labels):
    """Nucleus that the position of each label suggests on each side (anatomy, one-to-one with the other labels):
    {label: {side: nucleus}}."""
    per_side = {s: moved for s, (moved, _) in anatomy_assignment(data, only_1_9=False).items()}
    return {label: {s: m[label] for s, m in per_side.items() if label in m} for label in labels}


def suggest_nuclei(data, labels):
    """Nucleus that the position of each label suggests, as text: {label: '8', '8 (left); 9 (right)' or 'none'}."""
    present = get_labels(data) or set()
    out = {}
    for label, by_side in extra_targets(data, labels).items():
        if not by_side:
            out[label] = "none"
            continue
        texts = {s: f"{n}{'' if n in present else ' (missing)'}" for s, n in by_side.items()}
        out[label] = (_sides_text(texts) if len(texts) == 2 else
                      f"{next(iter(texts.values()))} ({'left' if 'L' in texts else 'right'} only)")
    return out


def extra_nuclei(d, no_changes=False):
    """1. More than 9 nuclei: labels outside 1-9 still there after swapped_labels. An outlier (fewer than 50 voxels,
    or every piece farther than 5 mm from the nuclei 1-9) is removed (set to 0) and the delineation goes on through
    the pipeline. A real nucleus is renumbered when its position is unambiguous (reviewer, step 4): the same nucleus
    on both sides, and that nucleus is missing from the file; otherwise it is flagged, with the nucleus its position
    suggests, to be checked by hand. Never removed."""
    data = d.data
    outliers, real = classify_extra(data)
    if not outliers and not real:
        return False, ""
    cleaned = data.copy()
    if outliers:
        cleaned[np.isin(cleaned, list(outliers))] = 0
    present = get_labels(cleaned) or set()
    renumber = {}
    for label, by_side in extra_targets(cleaned, real).items():
        targets = set(by_side.values())
        if set(by_side) == {"L", "R"} and len(targets) == 1 and next(iter(targets)) not in present:
            renumber[label] = next(iter(targets))
    if len(set(renumber.values())) < len(renumber):
        renumber = {}  # two labels for the same nucleus: ambiguous
    left = {l: n for l, n in real.items() if l not in renumber}
    real_text = ""
    if left:
        sugg = suggest_nuclei(cleaned, left)
        real_text = "not fixed (real nucleus, check by hand): " + "; ".join(
            f"label {l} ({n} vox) suggested {sugg[l]}" for l, n in left.items())
    actions = []
    if outliers:
        actions.append("removed outlier " + ", ".join(f"label {l} ({n} vox, {why})" for l, (n, why) in outliers.items()))
    if renumber:
        actions.append("renumbered " + ", ".join(f"label {l} ({real[l]} vox) -> {n} (anatomy, both sides; {n} was "
                                                 f"missing)" for l, n in renumber.items()))
    if not actions:
        return True, real_text
    if no_changes:
        return True, f"not fixed (no_changes): {'; '.join(actions)}" + (f"; {real_text}" if real_text else "")
    for label, n in renumber.items():
        cleaned[data == label] = n
    d.save(cleaned)
    # action and status in one text, as a rerun will write them (merge_history): idempotent
    return True, f"fixed: {'; '.join(actions)}" + (f"{SEP}{real_text}" if real_text else "")


def missing_nuclei(d, no_changes=False):
    """2. Fewer than 9 nuclei IN TOTAL: the nuclei 1-9 drawn + the real nuclei numbered outside 1-9 (extra_nuclei).
    Fewer than 9: the file is deleted, the text lists the missing nuclei. 9 or more, but some of 1-9 missing (they
    are numbered differently): flag only (see extra_nuclei)."""
    data = d.data
    labels = get_labels(data) or set()
    missing = EXPECTED_LABELS - labels
    if not missing:
        return False, ""
    _, real = classify_extra(data)
    total = len(labels & EXPECTED_LABELS) + len(real)
    if not labels:
        detail = "empty mask"
    else:
        detail = (f"missing {' '.join(map(str, sorted(missing)))}"
                  + (f"; extra {' '.join(map(str, sorted(real)))}" if real else "") + f" ({total} nuclei)")
    if total >= len(EXPECTED_LABELS):
        return True, f"not fixed ({total} nuclei, some numbered outside 1-9: see extra_nuclei): {detail}"
    if no_changes:
        return True, f"not fixed (no_changes): {detail}"
    d.delete()
    return True, f"deleted: {detail}"


def lr_flip(d, no_changes=False):
    """Left-right orientation of the mask compared with the other raters (old list of problems, not implemented)."""
    raise NotImplementedError


# ---------------------------------------------------------------- far points, 3. stray points
FAR_MM = 10  # a piece farther than this from the main structure is far (the viewer's 'outside the frame': 12 voxels)


def far_points(d, no_changes=False):
    """Points placed far from the nuclei by mistake (old list of problems; reviewer's decision 2026-11-30) (the viewer's 'voxels outside the frame', all confirmed by the
    reviewer). The main structure starts with the largest connected piece of the whole mask (every nucleus together),
    and the largest piece of the other side when it is a hemisphere (at least a quarter of it), and takes in, again and again, every piece within 10 mm of it (nuclei that do not touch
    each other); the pieces left are farther than 10 mm from everything: removed (set to 0). Runs before
    stray_points, which handles the closer pieces."""
    data = d.data
    mask = data != 0
    pieces, n = ndimage.label(mask, CONNECTIVITY)
    if n <= 1:
        return False, ""
    sizes = np.bincount(pieces.ravel())
    sizes[0] = 0
    spacing = np.array(d.image.header.get_zooms()[:3])
    pts = np.argwhere(mask)
    ids = pieces[tuple(pts.T)]
    centres = ndimage.center_of_mass(mask, pieces, range(1, n + 1))
    cx = pts[:, 0].mean()
    largest = int(np.argmax(sizes))
    other_side = [i for i in range(1, n + 1) if (centres[i - 1][0] < cx) != (centres[largest - 1][0] < cx)]
    main = {largest}  # + the largest piece of the other side when it is a hemisphere (>= 1/4 of the largest)
    if other_side and sizes[max(other_side, key=lambda i: sizes[i])] * 4 >= sizes[largest]:
        main.add(max(other_side, key=lambda i: sizes[i]))
    while True:
        inside = np.isin(ids, list(main))
        rest = np.unique(ids[~inside])
        if not len(rest):
            return False, ""
        dist = cKDTree(pts[inside] * spacing).query(pts[~inside] * spacing)[0]
        near = set(np.unique(ids[~inside][dist <= FAR_MM]).tolist())
        if not near:
            break
        main |= near
    far_ids = rest.tolist()
    far = np.isin(pieces, far_ids)
    ids = ids[~inside]  # the far voxels, in the order of `dist` (distance to the main structure)
    details = []
    for label in sorted(np.unique(data[far])):
        lab = far & (data == label)
        for side, half in _sides(data, cx).items():
            m = lab & half
            if m.any():
                k = len(np.unique(pieces[m]))
                d_max = dist[np.isin(ids, np.unique(pieces[m]))].max()
                details.append(f"label {int(label)} {side}: {k} piece{'s' if k > 1 else ''}, {int(m.sum())} voxels, "
                               f"up to {d_max:.0f} mm")
    detail = f"{int(far.sum())} voxels removed ({'; '.join(details)})"
    if no_changes:
        return True, f"not fixed (no_changes): {detail}"
    cleaned = data.copy()
    cleaned[far] = 0
    d.save(cleaned)
    return True, f"fixed: {detail}"


STRAY_MM = 3          # a piece farther than this from the main block of its nucleus (same side) is isolated (viewer)
KEEP_INSIDE = 0.5     # ... but kept when at least half of it lies where most other raters draw a nucleus (reviewer)
KEEP_LARGE = (50, 5)  # ... or when it has >= 50 voxels within 5 mm: a part of the nucleus cut by a gap (problem 8)


def stray_points(d, no_changes=False):
    """3. Stray points. For each label and each side (side of a piece = side of its centre), the largest piece is
    the main block; another piece is stray when it is farther than 3 mm from that block, unless it lies inside the
    thalamus drawn by the others (at least half of its voxels where more than half of the other raters, without the
    shifted ones, draw a nucleus) or it is large (>= 50 voxels) and within 5 mm. Learnt from the reviewer's decisions
    on the viewer's isolated fragments. Fix: the stray voxels are set to 0."""
    data = d.data
    if not data.any():
        return False, ""
    box = _box(data, margin=KEEP_LARGE[1] + 1)
    sub = data[box]
    others = _peer_arrays(d)
    inside = _majority([o[box] for o in others]) if others else None
    spacing = d.image.header.get_zooms()[:3]
    cx = np.argwhere(sub).mean(0)[0]
    stray = np.zeros(sub.shape, bool)
    details = []
    for label in sorted(get_labels(sub) or ()):
        pieces, n = ndimage.label(sub == label, CONNECTIVITY)
        if n <= 1:
            continue
        ids = np.arange(1, n + 1)
        sizes = np.bincount(pieces.ravel(), minlength=n + 1)[1:]
        centres = ndimage.center_of_mass(pieces > 0, pieces, ids)
        for side in ("L", "R"):
            members = [i for i, c in zip(ids, centres) if (c[0] < cx) == (side == "L")]
            if len(members) <= 1:
                continue
            main = max(members, key=lambda i: sizes[i - 1])
            others_ids = [i for i in members if i != main]
            dist = ndimage.distance_transform_edt(pieces != main, sampling=spacing)
            closest = ndimage.minimum(dist, pieces, index=others_ids)
            removed = []
            for i, c in zip(others_ids, closest):
                if c <= STRAY_MM or (sizes[i - 1] >= KEEP_LARGE[0] and c <= KEEP_LARGE[1]):
                    continue
                if inside is not None and inside[pieces == i].mean() >= KEEP_INSIDE:
                    continue
                removed.append(i)
            if removed:
                m = np.isin(pieces, removed)
                stray |= m
                details.append(f"label {label} {side}: {len(removed)} piece{'s' if len(removed) > 1 else ''}, "
                               f"{int(m.sum())} voxels")
    if not details:
        return False, ""
    detail = f"{int(stray.sum())} voxels removed ({'; '.join(details)})"
    if no_changes:
        return True, f"not fixed (no_changes): {detail}"
    cleaned = data.copy()
    cleaned[box][stray] = 0
    d.save(cleaned)
    return True, f"fixed: {detail}"


# ---------------------------------------------------------------- 6. incomplete delineation
L3 = 3                 # the nucleus the reviewer checked for partial drawing (yellow)
COVER_MIN = 0.65       # L3 side covering less than this of the others' L3 is incomplete (0.65: all 10 reviewer cases,
                       # 66 delineations flagged on the whole data; 0.70: same 10, 80 flagged) ...
COVER_POSITION = 0.20  # ... unless it covers less than this: drawn elsewhere (shifted_scan / swapped_labels)
BOTTOM_SLICES = 3      # ... or when its lowest slice is >= 3 slices above the others' (the inferior part missing)
BOTTOM_ALONE = 2       # without others: lowest slice >= 2 above the lowest slices of L2 and L8 (normally level)
ONE_SIDE_VOXELS = 10   # a nucleus with fewer voxels on one side is not drawn on that side
L3_SMALL = 0.5         # an L3 side smaller than half of the reference size is incomplete (reviewer, step 4: C_001_1_1_2,
                       # 239 voxels against ~1,000), the reference being the median of the others on that side, or
L3_TYPICAL_VOXELS = 990  # without others the typical L3 side (median of the 790 sides of the data, 2026-11-30)


def _bottom(mask):
    """Lowest slice (z) of a mask, ignoring 2 % of its voxels (a few stray voxels)."""
    return np.percentile(np.nonzero(mask)[2], 2)


def incomplete(d, no_changes=False):
    """6. Incomplete delineation, flag only. (a) A nucleus drawn on one side only (reviewer: right L6
    of C_031_2_11_7). (b) L3 drawn partially (reviewer: its inferior part missing, 9 of 11 cases): with at least 2
    other raters (without the shifted ones), per side, L3 covers less than 65 % (and at least 20 %) of the region where
    more than half of them draw L3, or its lowest slice is >= 3 slices above theirs; without, its lowest slice is >= 2
    slices above those of L2 and L8 of the same delineation. (c) L3 much too small: an L3 side smaller than half of the
    median of the others on that side (with at least 1 other), or of the typical L3 side without others (works even
    when there are not enough raters to compare)."""
    data = d.data
    labels = get_labels(data)
    if not labels:
        return False, ""
    sub = data[_box(data)]
    found = []
    halves = _sides(sub)
    for label in sorted(labels & EXPECTED_LABELS):
        n = {s: int(((sub == label) & h).sum()) for s, h in halves.items()}
        for s, other in (("L", "R"), ("R", "L")):
            if n[s] < ONE_SIDE_VOXELS <= n[other]:
                found.append(f"label {label} {s}: not drawn ({n[s]} voxels, {n[other]} on the other side)")
    if L3 in labels:
        others = _peer_arrays(d)
        small = set()
        for s, h in halves.items():  # (c) much too small, against the others or the typical size
            mine = int(((sub == L3) & h).sum())
            if mine < ONE_SIDE_VOXELS:
                continue  # not drawn on that side: (a)
            if others:
                ref = float(np.median([((o == L3) & _sides(o)[s]).sum() for o in others]))
                what = f"median of the {len(others)} other{'s' if len(others) > 1 else ''}"
            else:
                ref, what = float(L3_TYPICAL_VOXELS), "typical L3 side"
            if ref and mine < L3_SMALL * ref:
                small.add(s)
                found.append(f"label 3 {s}: too small ({mine} voxels, {what}: {ref:.0f})")
        if len(others) + 1 >= MIN_RATERS:
            box = _box(data, *others)
            mine_all, subs = data[box], [o[box] for o in others]
            union = np.zeros(mine_all.shape, bool)
            for o in subs:
                union |= o != 0
            ref_all = _majority(subs, value=L3)
            for s, h in _sides(union).items():
                ref, mine = ref_all & h, (mine_all == L3) & h
                if ref.sum() < 20 or mine.sum() < ONE_SIDE_VOXELS:
                    continue
                cover = (mine & ref).sum() / ref.sum()
                bottom = _bottom(mine) - _bottom(ref)
                if s in small or (cover < COVER_POSITION and d.is_flagged("shifted_scan")):
                    continue  # already flagged too small / drawn elsewhere (a position problem: shifted_scan)
                if cover < COVER_MIN or bottom >= BOTTOM_SLICES:
                    found.append(f"label 3 {s}: covers {cover:.0%} of the others' L3, lowest slice {bottom:+.0f} "
                                 f"vs theirs")
        else:
            for s, h in halves.items():
                if s in small:
                    continue
                masks = {l: (sub == l) & h for l in (L3, 2, 8)}
                if any(m.sum() < ONE_SIDE_VOXELS for m in masks.values()):
                    continue
                above = {l: _bottom(masks[L3]) - _bottom(masks[l]) for l in (2, 8)}
                if min(above.values()) >= BOTTOM_ALONE:
                    found.append(f"label 3 {s}: lowest slice {above[2]:+.0f} vs L2, {above[8]:+.0f} vs L8 "
                                 f"(fewer than {MIN_RATERS} raters to compare)")
    if not found:
        return False, ""
    return True, f"flag only: {'; '.join(found)}"


def stopped_halfway(d, no_changes=False):
    """7. The rater stopped halfway through the delineation."""
    raise NotImplementedError


# ---------------------------------------------------------------- 5. missing frames
AXIS_NAMES = "xyz"  # RAS grid: x = sagittal slices (left-right), y = coronal, z = axial
MIN_PART_VOXELS = 3  # both parts around a gap must have at least this many voxels (reviewer, 2026-11-30: every gap
                     # with a 1-voxel part was rejected; >= 3 voxels on any axis catches 27/29 confirmed gaps)


def missing_frames(d, no_changes=False):
    """5. Missing frames. The delineation is read as 2D slices along each of the 3 axes: for each
    label and each side (left / right nucleus), a slice that is empty while slices before and after it are drawn is a
    missing frame (runs of several empty slices are reported as one gap), if the parts before and after the gap both
    have at least MIN_PART_VOXELS voxels. Flag only: the instructions define no fix. The fix column lists the spots,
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


# Run order (learnt rules, plan section 4): shifted_scan first (the next problems leave shifted raters out of the
# consensus), swapped_labels before the nuclei count (instructions: relabelled delineations are not deleted),
# extra_nuclei (outliers removed) before missing_nuclei (count in total), far_points before stray_points.
PROBLEMS = {f.__name__: f for f in (shifted_scan, swapped_labels, extra_nuclei, missing_nuclei, far_points,
                                    stray_points, missing_frames, incomplete, lr_flip, stopped_halfway)}
# Problems that keep a delineation out of STAPLE while they are still flagged (not fixed) (instructions, STAPLE).
BLOCKING = ("shifted_scan", "swapped_labels", "extra_nuclei", "missing_nuclei", "missing_frames", "incomplete")


# ================================================================ table and runner
def read_table():
    return pd.read_csv(TABLE, index_col="index", dtype={"delineationID": str, "raterID": str},
                       keep_default_na=False)


def save_table(table):
    tmp = TABLE.with_name(TABLE.name + ".part")
    table.to_csv(tmp, encoding="utf-8-sig")
    os.replace(tmp, TABLE)
    copy = ROOT / "RESULTS" / "CLEAN_DELINEATION" / TABLE.name  # identical copy, kept in sync with the table
    copy.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(TABLE, copy)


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


def still_flagged(row, problems=BLOCKING):
    """The problems among `problems` still present in a row of the table: flagged, and their fix text has a current
    status ('not fixed (...)', 'flag only: ...'), not only earlier actions ('fixed: ...', 'deleted: ...')."""
    out = []
    for p in problems:
        fix = str(row.get(f"{p}_fix", ""))
        if str(row.get(f"{p}_flag", "")) == "True" and any(e and not e.startswith(ACTIONS) for e in fix.split(SEP)):
            out.append(p)
    return out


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


def run_problem(name, table, indices=None, no_changes=False, files_changed=None):
    """Applies problem `name` to the delineations `indices` (default: all) and fills
    '<name>_flag' / '<name>_fix', keeping what earlier runs recorded (merge_history). Every action that
    changes a file is also appended to RESULTS/fix_problems_log.csv, and its index added to `files_changed` (a set).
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
            if files_changed is not None:
                files_changed.add(index)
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


MAX_PASSES = 3  # passes of main(): a fix can change what the next problems see in the OTHER files of its scan


def main(problems=None, delineation=None, no_changes=False):
    """Runs every problem (or `problems`) on every delineation (or only `delineation`). The problems use the other
    raters of the scan, which a later problem of the same pass may fix or delete: the scans where a file changed are
    run again (every problem, on all their delineations) until nothing changes, so that a rerun of main() changes
    nothing (instructions: idempotent). At most MAX_PASSES passes."""
    if not TABLE.exists():
        sys.exit(f"Missing {TABLE.relative_to(ROOT)}: run build_clean_data.py first")
    table = read_table()
    indices = None if delineation is None else [find(table, delineation)]
    print(f"{'Flagging only (no_changes)' if no_changes else 'Flagging and fixing'} "
          f"{'every delineation' if indices is None else table.loc[indices[0], 'filepath']}")
    scan = table.scantype + "_" + table.delineationID + "_" + table.session.astype(str)
    for n_pass in range(1, MAX_PASSES + 1):
        files_changed = set()
        if n_pass > 1:
            print(f"Pass {n_pass}: the {len(indices)} delineations of the scans where a file changed")
        for name in problems or PROBLEMS:
            result = run_problem(name, table, indices, no_changes, files_changed)
            if result is None:
                print(f"   {name:16s} not implemented yet")
            else:
                print(f"   {name:16s} {result[0]:3d} flagged / {result[1]} checked")
        if no_changes or not files_changed or delineation is not None:
            break
        indices = list(table.index[scan.isin(set(scan[list(files_changed)]))])
    print(f"Table: {TABLE.relative_to(ROOT)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Flag and fix the further problems of DELINEATION_CLEAN.")
    parser.add_argument("--no-changes", action="store_true", help="only flag, do not modify any file")
    parser.add_argument("--problem", choices=list(PROBLEMS), action="append", help="run only this problem (repeatable)")
    parser.add_argument("--delineation", help="run only on this delineation (index or name, e.g. C_001_1_3_2)")
    args = parser.parse_args()
    main(args.problem, args.delineation, args.no_changes)
