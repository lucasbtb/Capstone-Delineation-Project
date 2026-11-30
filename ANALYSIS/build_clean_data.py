"""
build_clean_data.py — Reorganises DATA/DELINEATION_DATA by scan into DATA/DELINEATION_CLEAN.

Spec (docs/analysis_instructions.md, "Initial problems and build_clean_data.py", plus instructions of 2026-11-15):
  - takes all the delineations in DELINEATION_DATA, plus the team's own delineations in
    DATA/completed_personal_delineation (flat folder, 'SUBC013_ses1_<firstname>_manual_seg.nii.gz'):
    same checks, raters of group 99 with fixed numbers (TEAM: eliott 99_1, hector 99_2, lucas 99_3,
    pia 99_4); a file with no known first name is not copied. Missing folder = no team delineations;
  - one folder per scan (C|G + ID + session), files renamed '{G|C}_<ID>_{1|2}_<rater>.nii.gz':
        DELINEATION_CLEAN/C_001_1/C_001_1_3_2.nii.gz
  - raters with no delineation (empty folder) are removed; the rater ID is '<group>_<number>': the group
    number is kept and the raters of each group are numbered 1, 2, 3... in their original letter order.
    If Group 3 has 3a (empty), 3b and 3d, they become 3_1 and 3_2;
  - subject and session read from the file name; known mistakes of some raters are corrected with
    NAME_FIXES (9b ses9, 6j: every file is ses1, 5f, 5a and 8b without C/G); a file still unreadable is not copied;
  - file type: checked from the content, not the extension. NIfTI files are written as real .nii.gz
    (.nii, .nii.gz.gz, .zip, uncompressed '.nii.gz' converted, NIfTI content unchanged);
    files that are not NIfTI are not copied. Both are reported;
  - MRIs (non-integer values instead of labels) are not copied;
  - orientation: a header that is not RAS is reoriented to RAS (same voxels, axes flipped / swapped);
    a file whose grid is still not 192x224x224 at 1 mm after that is not copied;
  - duplicates (same rater, same scan): exact copies (same voxels) -> one is copied;
    different content -> the most recently modified file is kept (earlier ones were unfinished saves);
  - a dataframe, saved next to the delineations: delineations.csv
    (index, filepath, scantype, delineationID, session, raterID, raw_filepath = the raw file it was made from,
    relative to the project root).

Outputs (DATA/DELINEATION_CLEAN/ is emptied and recreated on every run; DATA/DELINEATION_BEFORE_FIX/, the copies
made by fix_problems.py before its fixes, and RESULTS/fix_problems_log.csv are removed with it):
  DATA/DELINEATION_CLEAN/<scan>/<scan>_<rater>.nii.gz   the delineations
  DATA/DELINEATION_CLEAN/delineations.csv               the dataframe
  RESULTS/CLEAN_DELINEATION/delineations.csv            an identical copy of it (kept in sync by fix_problems.py)
  RESULTS/build_clean_data_report.csv                   every raw file that was not copied as it was, one row per issue:
                                 original_file, issue (wrong type, MRI, duplicate, name corrected,
                                 reoriented...), action, new_file (the delineation it became,
                                 empty if not copied). A delineation with no row was copied unchanged.
Never modifies DATA/DELINEATION_DATA nor DATA/completed_personal_delineation. Raw files are read in parallel (WORKERS processes, 8 at most):
a full run takes ~7 s.
Usage: python ANALYSIS/build_clean_data.py
"""

import gzip
import hashlib
import os
import re
import shutil
import zipfile
from concurrent.futures import ProcessPoolExecutor
from collections import defaultdict
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd

from helpers import fix_orientation, get_labels, scan_key, split_name

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "DATA" / "DELINEATION_DATA"
PERSONAL = ROOT / "DATA" / "completed_personal_delineation"  # the team's own delineations (flat folder)
OUT = ROOT / "DATA" / "DELINEATION_CLEAN"
REPORT = ROOT / "RESULTS" / "build_clean_data_report.csv"
TABLE_COPY = ROOT / "RESULTS" / "CLEAN_DELINEATION" / "delineations.csv"  # duplicate of OUT/delineations.csv
FIX_LOG = ROOT / "RESULTS" / "fix_problems_log.csv"  # written by fix_problems.py, reset with DELINEATION_CLEAN
BEFORE_FIX = ROOT / "DATA" / "DELINEATION_BEFORE_FIX"  # copies made by fix_problems.py, reset with DELINEATION_CLEAN
WORKERS = min(8, os.cpu_count() or 1)  # files read in parallel in pass 1
ACTIONS = {"wrong type": "converted to .nii.gz", "header": "reoriented", "name corrected": "placed with the corrected name"}


# The team's own delineations (DATA/completed_personal_delineation, files 'SUBC013_ses1_<firstname>_manual_seg...'):
# raters of group 99, fixed numbers so that adding a file never renumbers anyone.
TEAM_GROUP = 99
TEAM = {"eliott": 1, "hector": 2, "lucas": 3, "pia": 4}


def team_rater(filename):
    """'SUBC013_ses1_lucas_manual_seg.nii.gz' -> ('lucas', '99_3'), or (None, None) if no known first name."""
    words = set(re.split(r"[^a-z]+", filename.lower()))
    names = [n for n in TEAM if n in words]
    return (names[0], f"{TEAM_GROUP}_{TEAM[names[0]]}") if len(names) == 1 else (None, None)


def source_path(path):
    """Path shown in the report: relative to DELINEATION_DATA for the Drive files
    ('Group 15/Rater 15a/...'), relative to DATA for the team's files ('completed_personal_delineation/...')."""
    return (path.relative_to(RAW) if path.is_relative_to(RAW) else path.relative_to(RAW.parent)).as_posix()


def rater_order(folder):
    """'Rater 16i' -> (16, 'i'): Group 1 -> 16, then a -> k."""
    m = re.fullmatch(r"Rater (\d+)([a-z]+)", folder.name.strip())
    return (int(m.group(1)), m.group(2)) if m else (999, folder.name)


# ================================================================ names
# Name corrections given by the team (2026-11-15), keyed by the original rater folder.
# A correction only fills a part of the name that is missing or impossible (no C/G, session not 1-2),
# unless "always" is set: then it replaces that part in every file of the rater.
NAME_FIXES = {
    "9b": {"session": "1"},                     # SUBC009_ses9: meant ses1
    "6j": {"session": "1", "always": True},     # numbered their files ses1 ... ses7: all are ses1
    "5f": {"scantype": "C"},                    # SUBJEC35 ... SUBJEC37: no C/G, they are C
    "5a": {"scantype": "C", "session": "1"},    # 'Sub 32- Final': no type and no session
    "8b": {"scantype": "C"},                    # SUB008_ses2: no C/G, it is C
}


def read_scan(filename, original_rater):
    """(scantype, ID, session) read from the file name, with NAME_FIXES applied.
    Returns (parts or None if still unreadable, list of corrections made, what was read)."""
    read = scan_key(filename) or ""
    m = re.fullmatch(r"SUB([CG?])(\d{3})_ses(\d|\?)", read)
    if m:
        scantype, sid, session = m.groups()
    else:  # e.g. 'Sub 32- Final': only a number after 'sub'
        n = re.search(r"sub\D*(\d+)", filename, re.I)
        scantype, sid, session = "?", (f"{int(n.group(1)):03d}" if n else None), "?"
    fix, corrections = NAME_FIXES.get(original_rater, {}), []
    if "scantype" in fix and scantype != fix["scantype"] and (scantype not in ("C", "G") or fix.get("always")):
        corrections.append(f"type {scantype} -> {fix['scantype']}")
        scantype = fix["scantype"]
    if "session" in fix and session != fix["session"] and (session not in ("1", "2") or fix.get("always")):
        corrections.append(f"session {session} -> {fix['session']}")
        session = fix["session"]
    if sid and scantype in ("C", "G") and session in ("1", "2"):
        return (scantype, sid, session), corrections, read
    return None, corrections, read or "nothing"


def rater_key(rater_id):
    """'16_2' -> (16, 2), so that rater 2_1 comes before 10_1."""
    group, number = rater_id.split("_")
    return (int(group), int(number))


# ================================================================ file type
def is_nifti(b):
    return b[344:348] in (b"n+1\x00", b"ni1\x00") or b[4:8] in (b"n+2\x00", b"ni2\x00")


def unpack(path):
    """Reads the file whatever its extension. Returns (NIfTI bytes or None, container, description).
    container: list of layers around the NIfTI, e.g. ['gzip'] for a real .nii.gz, [] for a .nii."""
    raw, layers = path.read_bytes(), []
    if raw[:2] == b"PK":
        layers.append("zip")
        try:
            with zipfile.ZipFile(path) as z:
                members = [n for n in z.namelist() if ".nii" in n and not n.startswith("__MACOSX")]
                if len(members) != 1:
                    kind = "Word document" if "word/document.xml" in z.namelist() else "zip archive"
                    return None, layers, f"{kind}, no NIfTI inside"
                raw = z.read(members[0])
        except zipfile.BadZipFile:
            return None, layers, "damaged zip archive"
    while raw[:2] == b"\x1f\x8b":
        layers.append("gzip")
        try:
            raw = gzip.decompress(raw)
        except (OSError, EOFError):
            return None, layers, "damaged gzip file"
    if is_nifti(raw):
        return raw, layers, "NIfTI" + "".join(f" in {x}" for x in reversed(layers))
    if raw[4:8] == b"Bud1":
        return None, layers, "macOS .DS_Store (folder settings)"
    return None, layers, "unknown file type (not NIfTI)"


def read_image(nifti):
    cls = nib.Nifti2Image if nifti[4:8] in (b"n+2\x00", b"ni2\x00") else nib.Nifti1Image
    return cls.from_bytes(nifti)


def voxel_hash(data):
    """Fingerprint of the voxel values, independent of the storage type (uint8, float32...).
    Values are stored as uint8 when they fit (masks: 0-255), else int32, so that the same values
    always give the same bytes; uint8 makes the fingerprint 4x faster to compute."""
    values = np.round(data) if data.dtype.kind == "f" else data
    small = values.min() >= 0 and values.max() <= 255
    return hashlib.md5(np.ascontiguousarray(values.astype(np.uint8 if small else np.int32)).tobytes()
                       + str(data.shape).encode()).hexdigest()


def file_hash(f):
    """Voxel fingerprint of a candidate file, read again (only needed for the few duplicates)."""
    img = read_image(unpack(f["path"])[0])
    if f["reoriented"]:
        img = fix_orientation(img)
    return voxel_hash(np.asarray(img.dataobj))


def inspect_file(job):
    """Pass 1 for one raw file (run in a worker process).
    Returns ('not copied', issue) or ('candidate', (scantype, ID, session, rater), file info)."""
    path, original_rater, rater = job
    nifti, layers, kind = unpack(path)
    if nifti is None:
        return "not copied", f"wrong file type: {kind}"
    parts, corrections, read = read_scan(path.name, original_rater)
    if parts is None:
        return "not copied", f"subject or session unreadable in the name (read: {read})"
    img = read_image(nifti)
    data = np.asarray(img.dataobj)
    # an MRI has non-integer values, so only a float file can be one: integer files skip the test
    if data.dtype.kind == "f" and get_labels(data) is None:
        return "not copied", "MRI instead of a mask (non-integer values)"
    fixes = [f"name corrected ({c}, NAME_FIXES)" for c in corrections]
    if split_name(path.name)[1] != ".nii.gz" or layers != ["gzip"]:
        fixes.append(f"wrong type for its name: '{split_name(path.name)[1]}' is a {kind}")
    axes = "".join(nib.aff2axcodes(img.affine))
    reoriented = False
    if axes != "RAS":
        if fix_orientation(img) is None:
            return "not copied", f"header {axes}, grid {'x'.join(map(str, img.shape))} still wrong once reoriented"
        fixes.append(f"header {axes} reoriented to RAS")
        reoriented = True
    elif tuple(img.shape) != (192, 224, 224) or not np.allclose(img.header.get_zooms()[:3], 1, atol=0.01):
        return "not copied", f"wrong grid {'x'.join(map(str, img.shape))}"
    return "candidate", (*parts, rater), {"path": path, "layers": layers, "fixes": fixes, "reoriented": reoriented}


# ================================================================ main
def main(workers=WORKERS):
    report = []  # one row per raw file not copied as it was

    def note(path, issue, action):
        report.append({"original_file": source_path(path), "issue": issue, "action": action})

    # raters: non-empty folders; within each group numbered 1, 2, 3... -> ID '<group>_<number>'
    folders = [d for g in RAW.iterdir() if g.is_dir() for d in g.iterdir() if d.is_dir()]
    raters = sorted((d for d in folders if any(p.is_file() for p in d.rglob("*"))), key=rater_order)
    new_id, letters_used = {}, defaultdict(int)
    for folder in raters:
        group = rater_order(folder)[0]
        letters_used[group] += 1
        new_id[folder] = f"{group}_{letters_used[group]}"

    # pass 1: read every file (in parallel), decide what to copy; results come back in file order
    jobs = [(path, folder.name.strip().replace("Rater ", ""), new_id[folder])
            for folder in raters for path in sorted(p for p in folder.rglob("*") if p.is_file())]
    # the team's own delineations: same checks, rater '99_<n>' read from the first name in the file name
    personal = sorted(p for p in PERSONAL.rglob("*") if p.is_file()) if PERSONAL.is_dir() else []
    for path in personal:
        name, rater = team_rater(path.name)
        if rater is None:
            note(path, f"no team first name in the name (expected one of: {', '.join(TEAM)})", "not copied")
        else:
            jobs.append((path, name, rater))
    candidates = defaultdict(list)  # (scantype, ID, session, rater) -> readable masks
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for path, outcome in zip((j[0] for j in jobs), pool.map(inspect_file, jobs, chunksize=8)):
            if outcome[0] == "not copied":
                note(path, outcome[1], "not copied")
            else:
                candidates[outcome[1]].append(outcome[2])

    # duplicates: same rater, same scan
    kept = {}
    for key, files in candidates.items():
        for f in files:  # fingerprint only when there is a duplicate to compare with
            f["hash"] = file_hash(f) if len(files) > 1 else None
        if len({f["hash"] for f in files}) > 1:
            # different content: keep the most recently modified file (earlier ones are unfinished saves)
            best, *older = sorted(files, key=lambda f: -f["path"].stat().st_mtime)
            for o in older:
                if o["hash"] == best["hash"]:
                    note(o["path"], f"duplicate: exact copy of {source_path(best['path'])}", "not copied")
                else:
                    note(o["path"], f"duplicate: older version of {source_path(best['path'])} "
                                    f"(different content)", "not copied (the latest file is kept)")
            kept[key] = best
            for fix in best["fixes"]:
                note(best["path"], fix, next(a for k, a in ACTIONS.items() if fix.startswith(k)))
            continue
        best, *copies = sorted(files, key=lambda f: (f["layers"] != ["gzip"], str(f["path"])))
        for c in copies:
            note(c["path"], f"duplicate: exact copy of {source_path(best['path'])}", "not copied")
        kept[key] = best
        for fix in best["fixes"]:
            note(best["path"], fix, next(a for k, a in ACTIONS.items() if fix.startswith(k)))

    # pass 2: write
    if OUT.exists():
        assert OUT.name == "DELINEATION_CLEAN" and OUT.parent.name == "DATA"
        shutil.rmtree(OUT)  # generated folder: recreated on every run
    FIX_LOG.unlink(missing_ok=True)  # the fix_problems.py log described files that no longer exist
    if BEFORE_FIX.exists():  # copies before the fixes of the previous DELINEATION_CLEAN: no longer "before"
        assert BEFORE_FIX.name == "DELINEATION_BEFORE_FIX" and BEFORE_FIX.parent.name == "DATA"
        shutil.rmtree(BEFORE_FIX)
    rows, new_file = [], {}  # new_file: raw file -> the delineation it became
    for (scantype, sid, session, rater), f in sorted(kept.items(), key=lambda kv: (kv[0][:3], rater_key(kv[0][3]))):
        scan = f"{scantype}_{sid}_{session}"
        dst = OUT / scan / f"{scan}_{rater}.nii.gz"
        dst.parent.mkdir(parents=True, exist_ok=True)
        if f["layers"] == ["gzip"] and not f["reoriented"]:
            shutil.copy2(f["path"], dst)  # already a real .nii.gz: identical copy
        else:
            nifti = unpack(f["path"])[0]
            if f["reoriented"]:
                nifti = fix_orientation(read_image(nifti)).to_bytes()
            dst.write_bytes(gzip.compress(nifti, compresslevel=6))
        new_file[source_path(f["path"])] = dst.relative_to(ROOT).as_posix()
        rows.append({"filepath": dst.relative_to(ROOT).as_posix(), "scantype": scantype,
                     "delineationID": sid, "session": int(session), "raterID": rater,
                     "raw_filepath": f["path"].relative_to(ROOT).as_posix()})

    # dataframe, next to the delineations
    delineations = pd.DataFrame(rows)
    delineations.index.name = "index"
    for r in report:  # copied with a change: name the delineation it became
        r["new_file"] = "" if r["action"].startswith("not copied") else new_file[r["original_file"]]
    report_df = (pd.DataFrame(report, columns=["original_file", "issue", "action", "new_file"])
                 .sort_values("original_file"))
    delineations.to_csv(OUT / "delineations.csv", encoding="utf-8-sig")
    TABLE_COPY.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(OUT / "delineations.csv", TABLE_COPY)  # same file, also kept in RESULTS
    REPORT.parent.mkdir(exist_ok=True)
    report_df.to_csv(REPORT, index=False, encoding="utf-8-sig")

    # summary
    n_raw = sum(1 for d in raters for p in d.rglob("*") if p.is_file())
    n_team = delineations.raterID.str.startswith(f"{TEAM_GROUP}_").sum()
    print(f"{len(delineations)} delineations written to {OUT.relative_to(ROOT)}/ from {n_raw} raw files "
          f"+ {len(personal)} team files: "
          f"{delineations.filepath.str.split('/').str[2].nunique()} scans, "
          f"{len(delineations[['scantype', 'delineationID']].drop_duplicates())} subjects")
    print(f"{len(raters)} raters kept, numbered <group>_<n> within each group "
          f"({len(folders) - len(raters)} empty folders removed)")
    if PERSONAL.is_dir():
        print(f"Team (group {TEAM_GROUP}, {PERSONAL.relative_to(ROOT)}): {n_team} delineations")
    else:
        print(f"Team folder {PERSONAL.relative_to(ROOT)} not found: no team delineations")
    print(f"Report ({REPORT.relative_to(ROOT)}):")
    summary = report_df.assign(issue=report_df.issue.str.replace(r"[:(].*", "", regex=True).str.strip())
    for (issue, action), k in summary.groupby(["issue", "action"]).size().sort_values(ascending=False).items():
        print(f"   {k:3d}  {issue} -> {action}")
    for _, r in report_df[report_df.action.str.startswith("not copied")].iterrows():
        print(f"      not copied: {r.original_file}  ({r.issue})")


if __name__ == "__main__":
    main()
