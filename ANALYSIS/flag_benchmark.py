"""
flag_benchmark.py — Scores the automatic flagging of fix_problems.py against the manual review made in the viewer.

The reviewer's decisions are the reference (method: ANALYSIS/docs/flagging_improvement_plan.md):
  RESULTS/error_report/review_viewer_<date>_Delineations.csv and _Errors.csv (viewer exports saved as CSV),
  rater delineations only (STAPLE rows are ignored). A delineation reviewed in several exports: the newest counts.
  Decision 'confirmed' or 'added' = an error, 'rejected' = not an error, 'not decided' = ignored.
The data is the state the reviewer saw: DATA/DELINEATION_BEFORE_FIX/<scan>/<name>.nii.gz when a copy exists (the
file before fix_problems.py changed or deleted it), else DATA/DELINEATION_CLEAN/<scan>/<name>.nii.gz.
Those files are copied (reviewed scans only, or every scan with --scans all) into a temporary folder, where
fix_problems.main() runs exactly as a real run (every problem in order, with its fixes). DATA/ is never modified.

Each reviewer item is matched with the flags of the problems that should catch it (CATCHERS), at the level of the
label / side / slices when the fix text gives them. Scores:
  per error type   errors caught (recall, target >= 90 %), rejected items flagged anyway (target 0);
  per problem      its flags on reviewed delineations: on an error, on a rejected item, on a 'not decided' item,
                   on an abnormal volume the reviewer confirmed on the same label ('error (volume)': a swap or a
                   shift seen by the reviewer as abnormal volumes; counted as correct, in its own column),
                   on a delineation deleted before the review ('not seen'), or on nothing the reviewer marked
                   (the reviewer saw the whole delineation and did not add it). Precision leaves out 'not decided'
                   and 'not seen'.
Outputs, in RESULTS/flag_benchmark/:
  history.csv            one row per run and per error type / problem (appended, never rewritten)
  <run>/report.md        the scores, then every miss, every rejected item flagged, every flag on nothing marked
  <run>/items.csv        every reviewer item: decision, caught or not, by which problem, with which fix text
  <run>/flags.csv        delineations.csv of the temporary run (all flag / fix columns)
Usage: python ANALYSIS/flag_benchmark.py [--name LABEL] [--scans all]   (~2 min for the reviewed scans)
       python ANALYSIS/flag_benchmark.py --anatomy    prints fix_problems.ANATOMY recomputed from the files of
                                                      DATA/DELINEATION_CLEAN (to paste in fix_problems.py)
       python ANALYSIS/flag_benchmark.py --review-list RUN   writes RUN/to_review.csv (step 4 of the plan): the
              reviewed delineations where a flag lands on nothing the reviewer marked, and a sample of the other
              delineations per kind of flag (and not flagged at all), to check in the viewer. RUN: a run made
              with --scans all
"""

import argparse
import re
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fix_problems as fp  # noqa: E402

ROOT = HERE.parent
REVIEWS = ROOT / "RESULTS" / "error_report"
CLEAN = ROOT / "DATA" / "DELINEATION_CLEAN"
BEFORE = ROOT / "DATA" / "DELINEATION_BEFORE_FIX"
OUT = ROOT / "RESULTS" / "flag_benchmark"
BASE_COLUMNS = ["filepath", "scantype", "delineationID", "session", "raterID", "raw_filepath"]
HISTORY_COLUMNS = ["run", "kind", "name", "errors", "caught", "recall", "rejected", "rejected_flagged", "not_decided",
                   "flags", "on_error", "on_volume_error", "on_rejected", "on_not_decided", "on_not_seen", "on_nothing_marked", "precision"]

# Error names of the viewer export -> error type of the benchmark
TYPES = {
    "isolated fragment (viewer)": "stray", "stray points": "stray",
    "voxels outside the frame (viewer)": "far", "points far from the nuclei": "far",
    "gap between slices (viewer)": "gap", "missing frames (slices)": "gap",
    "abnormal volume (viewer)": "volume",
    "more or fewer nuclei than 1–9": "nuclei", "more than 9 nuclei": "nuclei", "less than 9 nuclei": "nuclei",
    "incomplete delineation": "incomplete", "rater stopped halfway": "incomplete",
    "swapped labels": "swapped", "shifted delineation / wrong scan": "shifted",
    "left-right orientation": "lr_flip", "other": "other",
}
# Problems of fix_problems.py whose flags can catch each error type ('volume': any problem naming the label,
# reported as "explained" only: an abnormal volume is a symptom, not a problem of the instructions)
CATCHERS = {
    "stray": ["stray_points", "far_points"], "far": ["far_points", "stray_points"], "gap": ["missing_frames"],
    "incomplete": ["incomplete"], "swapped": ["swapped_labels"], "shifted": ["shifted_scan"],
    "nuclei": ["missing_nuclei", "extra_nuclei", "nuclei"], "lr_flip": ["lr_flip"], "other": [], "volume": [],
}
# Items read differently from their export, on the reviewer's own comment or answer (plan, sections 0 and 4):
# (delineation, type) -> new values. type None = not an error (left out of the scores); decision = new decision.
RETYPE = {
    ("C_001_2_7_2", "nuclei"): {"type": "incomplete", "label": 3, "why": "comment 'L3 incomplete delineation'"},
    ("C_031_2_11_7", "incomplete"): {"label": 6, "side": "R", "why": "comment 'Pas de L6 droit' (right L6 not drawn)"},
    ("C_035_1_5_5", "swapped"): {"type": None, "why": "comment: not an error, a remark on the shape of L3"},
    ("C_001_2_1_1", "nuclei"): {"type": "shifted", "why": "reviewer's answer 2026-11-30: the whole mask is shifted"},
    ("C_017_1_3_3", "swapped"): {"type": None, "why": "reviewer's answer 2026-11-30: not swapped (anatomy: 8, 9 in place)"},
    ("C_027_2_11_3", "nuclei"): {"decision": "confirmed",
                                 "why": "reviewer's answer 2026-11-30: empty mask, to delete (rejected unseen)"},
}
# Errors the reviewer saw without an item of that type (answers of 2026-11-30): (delineation, type, why).
IMPLIED = [(name, "swapped", "swap confirmed as abnormal volumes of both labels of the pair (answer 2026-11-30)")
           for name in ("C_017_2_9_4", "C_021_1_3_4", "C_023_2_10_2", "C_025_2_10_2", "C_027_1_4_1", "C_027_2_11_5")]
IMPLIED += [("C_009_1_9_1", "shifted", "reviewer's answer 2026-11-30: shifted (abnormal volumes confirmed)")]
# Problems that concern the whole delineation: one flag per delineation (not one per label named in the text)
WHOLE = {"swapped_labels", "nuclei", "extra_nuclei", "missing_nuclei", "shifted_scan"}
SIDES = {"left": "L", "right": "R"}
SPOT = re.compile(r"label (\d+)(?: ([LR]))?(?:: ([xyz]) (\d+)(?:-(\d+))?)?")  # 'label 4 R: z 87-88', 'label 4: ...'


# ================================================================ reviewer items
def read_reviews():
    """Every reviewer item of the newest export reviewing each delineation (STAPLE rows ignored)."""
    pairs = sorted(REVIEWS.glob("review_viewer_*_Errors.csv"))
    if not pairs:
        sys.exit(f"No review export in {REVIEWS.relative_to(ROOT)}")
    latest, unseen, frames = {}, {}, []
    for path in pairs:  # names sort by date: a later export replaces the review of the same delineation
        dels = pd.read_csv(path.with_name(path.name.replace("_Errors", "_Delineations")), encoding="utf-8-sig")
        for _, d in dels[(dels.Rater != "STAPLE") & (dels.Reviewed == "yes")].iterrows():
            latest[d.File] = path.name
            # already deleted by fix_problems.py when reviewed: the reviewer could not see the file
            unseen[d.File] = d["Deleted by fix_problems.py"] == "yes"
        errors = pd.read_csv(path, encoding="utf-8-sig", keep_default_na=False)
        frames.append(errors[errors.Rater != "STAPLE"].assign(export=path.name))
    errors = pd.concat(frames)
    errors = errors[errors.apply(lambda r: latest.get(r.File) == r.export, axis=1)]
    items = []
    for _, r in errors.iterrows():
        name = Path(r.File).name.removesuffix(".nii.gz")
        typ = TYPES.get(r.Error, "other")
        label = int(r.Label[1:]) if re.fullmatch(r"L\d+", str(r.Label)) else None
        if label is None and typ in ("incomplete", "volume"):  # label written in the comment only ('L3 incomplete')
            m = re.search(r"\bL(\d)\b", r.Comment)
            label = int(m.group(1)) if m else None
        item = {"delineation": name, "scan": r.Scan, "rater": r.Rater, "origin": r.Origin.split(":")[0],
                "error": r.Error, "type": typ, "label": label, "side": SIDES.get(r.Side, ""),
                "position": r["Position (x, y, z)"], "detail": r.Detail, "decision": r.Decision,
                "comment": r.Comment, "retyped": "", "file": r.File}
        fix = RETYPE.get((name, typ))
        if fix:
            item.update({k: v for k, v in fix.items() if k != "why"}, retyped=fix["why"])
        if item["type"] is None:
            continue
        item["truth"] = {"confirmed": True, "added": True, "rejected": False}.get(item["decision"])  # None: not decided
        items.append(item)
    for name, typ, why in IMPLIED:
        f = next((f for f in latest if Path(f).name.removesuffix(".nii.gz") == name), None)
        if f is not None:  # only for delineations that are in the review
            scan, rater = Path(f).parent.name, name[len(Path(f).parent.name) + 1:]
            items.append({"delineation": name, "scan": scan, "rater": rater, "origin": "implied", "error": typ,
                          "type": typ, "label": None, "side": "", "position": "", "detail": "", "decision": "added",
                          "comment": "", "retyped": why, "file": f, "truth": True})
    unseen = {Path(f).name.removesuffix(".nii.gz") for f, u in unseen.items() if u}
    return pd.DataFrame(items), sorted(latest), unseen


# ================================================================ temporary run of fix_problems.py
def reviewed_path(filepath):
    """The file as the reviewer saw it: the copy made before the first fix, else the clean file."""
    clean = ROOT / filepath
    before = BEFORE / clean.relative_to(CLEAN)
    return before if before.exists() else clean


def run_pipeline(table):
    """Copies the reviewed state of `table` into a temporary DELINEATION_CLEAN and runs fix_problems.main() there.
    Returns the resulting table (flags and fix texts) and which files the run deleted."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        clean = tmp / "DATA" / "DELINEATION_CLEAN"
        for filepath in table.filepath:
            src = reviewed_path(filepath)
            if not src.exists():
                print(f"   ⚠ no file for {filepath}: left out")
                continue
            dst = tmp / filepath
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        table[BASE_COLUMNS].to_csv(clean / "delineations.csv", encoding="utf-8-sig")
        fp.ROOT, fp.CLEAN, fp.TABLE = tmp, clean, clean / "delineations.csv"
        fp.LOG = tmp / "RESULTS" / "fix_problems_log.csv"
        fp.main()
        result = fp.read_table()
        result["deleted"] = [not (tmp / f).exists() for f in result.filepath]
    return result


# ================================================================ matching
def spots(problem, text):
    """What a fix text names: [(label, side, axis, first slice, last slice)] (None when not given)."""
    text = str(text)
    if problem == "swapped_labels":
        return [(int(a), None, None, None, None) for pair in re.findall(r"(\d+)->(\d+)", text) for a in pair]
    if problem in ("nuclei", "extra_nuclei", "missing_nuclei"):
        part = re.findall(r"(?:missing|extra|label)((?: \d+)+)", text)
        return [(int(n), None, None, None, None) for p in part for n in p.split()]
    out = []
    for label, side, axis, first, last in SPOT.findall(text):
        out.append((int(label), side or None, axis or None, int(first) if first else None,
                    int(last or first) if first else None))
    return out


def item_gaps(detail):
    """'z = 151–152, y = 3 empty' -> [('z', 151, 152), ('y', 3, 3)]."""
    return [(a, int(f), int(l or f)) for a, f, l in re.findall(r"([xyz]) = (\d+)(?:–(\d+))?", str(detail))]


def matches(item, problem, spot):
    """Does this spot of `problem` correspond to the reviewer item?"""
    label, side, axis, first, last = spot
    if item["type"] in ("far", "swapped", "shifted", "nuclei", "lr_flip"):
        return True  # named at the level of the delineation
    if item["label"] is not None and label != item["label"]:
        return False
    if item["side"] and side and side != item["side"]:
        return False
    if item["type"] == "gap":
        return axis is not None and any(a == axis and f <= last and first <= l for a, f, l in item_gaps(item["detail"]))
    return True


def flag_spots(row, problem, labels=False):
    """Spots of a flagged problem in a row of the result: one per label / side / gap named in its fix text, or one
    for the whole delineation (WHOLE problems, or nothing named). labels=True: the labels named, for every problem."""
    if f"{problem}_flag" not in row or str(row[f"{problem}_flag"]) != "True":
        return []
    found = spots(problem, row[f"{problem}_fix"])
    if problem in WHOLE and not labels:
        found = []
    return found or [(None, None, None, None, None)]


def score(items, result, unseen=()):
    """Marks every item caught or not; lists every flag with what it matched."""
    rows = result.assign(name=result.filepath.map(lambda f: Path(f).name.removesuffix(".nii.gz"))).set_index("name")
    problems = [c.removesuffix("_flag") for c in result.columns if c.endswith("_flag")]
    flags = [(name, p, s) for name in rows.index for p in problems for s in flag_spots(rows.loc[name], p)]
    used = {}
    caught_by, texts = [], []
    for _, it in items.iterrows():
        row = rows.loc[it.delineation] if it.delineation in rows.index else None
        hits = []
        if row is not None and it.type == "nuclei":
            # reviewer's decision is about the deletion: an error = must be deleted, rejected = must be kept
            if row["deleted"]:
                hits = [(p, s) for p in CATCHERS["nuclei"] for s in flag_spots(row, p) if "deleted" in str(row[f"{p}_fix"])]
                hits = hits or [("deleted", (None,) * 5)]
        elif row is not None and it.type == "volume":  # explained by a flag naming the label, or by a shift
            hits = [(p, s) for p in problems for s in flag_spots(row, p, labels=True)
                    if s[0] == it.label or p == "shifted_scan"]
        elif row is not None:
            hits = [(p, s) for p in CATCHERS.get(it.type, []) for s in flag_spots(row, p) if matches(it, p, s)]
        for p, s in hits:
            if it.type != "volume":
                used.setdefault((it.delineation, p, s), []).append(it.truth)
        caught_by.append(", ".join(sorted({p for p, _ in hits})))
        texts.append(" || ".join(sorted({f"{p}: {row[f'{p}_fix']}" for p, _ in hits if f"{p}_fix" in row})) if row is not None else "")
    items = items.assign(caught=[bool(c) for c in caught_by], caught_by=caught_by, flag_text=texts)
    # abnormal volumes the reviewer confirmed, per delineation: a flag naming that label (or a shift) agrees with them
    volumes = items[(items.type == "volume") & (items.truth == True)].groupby("delineation").label.apply(set)  # noqa: E712
    flag_rows = []
    for name, p, s in flags:
        truths = used.get((name, p, s), [])
        named = {s[0]} if s[0] is not None else {sp[0] for sp in spots(p, rows.loc[name, f"{p}_fix"])}
        confirmed_volume = volumes.get(name, set())
        on_volume = bool(confirmed_volume) and (p == "shifted_scan" or bool(named & confirmed_volume))
        on = ("error" if True in truths else "rejected" if False in truths else "not decided" if truths
              else "error (volume)" if on_volume else "not seen" if name in unseen else "nothing marked")
        flag_rows.append({"delineation": name, "problem": p, "label": s[0], "side": s[1], "axis": s[2],
                          "slices": f"{s[3]}-{s[4]}" if s[3] is not None else "", "on": on,
                          "fix": rows.loc[name, f"{p}_fix"]})
    return items, pd.DataFrame(flag_rows, columns=["delineation", "problem", "label", "side", "axis", "slices", "on", "fix"])


# ================================================================ report
def pct(a, b):
    return f"{100 * a / b:.0f} %" if b else "–"


def tables(items, flags, reviewed):
    by_type = []
    for typ, g in items.groupby("type"):
        err, rej = g[g.truth == True], g[g.truth == False]  # noqa: E712 (None = not decided)
        by_type.append({"type": typ, "catchers": ", ".join(CATCHERS.get(typ, [])) or "any problem naming the label",
                        "errors": len(err), "caught": int(err.caught.sum()), "recall": pct(err.caught.sum(), len(err)),
                        "rejected": len(rej), "rejected_flagged": int(rej.caught.sum()),
                        "not_decided": int(g.truth.isna().sum())})
    by_problem = []
    on_reviewed = flags[flags.delineation.isin(reviewed)]
    for p, g in on_reviewed.groupby("problem"):
        n = g.on.value_counts()
        decided = len(g) - n.get("not decided", 0) - n.get("not seen", 0)
        by_problem.append({"problem": p, "flags": len(g), "on_error": int(n.get("error", 0)),
                           "on_volume_error": int(n.get("error (volume)", 0)),
                           "on_rejected": int(n.get("rejected", 0)), "on_not_decided": int(n.get("not decided", 0)),
                           "on_not_seen": int(n.get("not seen", 0)), "on_nothing_marked": int(n.get("nothing marked", 0)),
                           "precision": pct(n.get("error", 0) + n.get("error (volume)", 0), decided)})
    return pd.DataFrame(by_type), pd.DataFrame(by_problem)


def md(df):
    if df.empty:
        return "_none_\n"
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        lines.append("| " + " | ".join(str(r[c]).replace("|", "/").replace("\n", " ") for c in cols) + " |")
    return "\n".join(lines) + "\n"


def write_report(run_dir, run, items, flags, by_type, by_problem, n_dels, n_scans, reviewed=()):
    show = ["delineation", "type", "label", "side", "detail", "decision", "comment", "caught_by", "flag_text"]
    missed = items[(items.truth == True) & ~items.caught & (items.type != "volume")]  # noqa: E712
    wrong = items[(items.truth == False) & items.caught & (items.type != "volume")]  # noqa: E712
    nothing = flags[(flags.on == "nothing marked") & flags.delineation.isin(reviewed)]  # reviewed delineations only
    text = [f"# Flagging benchmark — {run}\n",
            f"Reviewed state of {n_dels} delineations ({n_scans} scans) run through `fix_problems.py`; reference = "
            f"the reviewer's decisions. Targets: recall >= 90 %, no rejected item flagged.\n",
            "## Per error type (reviewer items)\n", md(by_type),
            "\n## Per problem (flags on reviewed delineations)\n", md(by_problem),
            f"\n## Errors missed ({len(missed)})\n", md(missed[show]),
            f"\n## Rejected items flagged anyway ({len(wrong)})\n", md(wrong[show]),
            f"\n## Flags on nothing the reviewer marked ({len(nothing)})\n", md(nothing),
            "\n## Abnormal volumes confirmed and not explained by any flag on that label\n",
            md(items[(items.type == "volume") & (items.truth == True) & ~items.caught][show[:-2]])]  # noqa: E712
    (run_dir / "report.md").write_text("\n".join(text), encoding="utf-8")


def main(name="", scans="reviewed", rescore=None):
    """Runs fix_problems.py on the reviewed state and scores it; rescore=RUN: scores again the flags.csv of an
    earlier run (new reviews or new scoring rules), written in a new run folder."""
    items, reviewed_files, unseen = read_reviews()
    reviewed = sorted({Path(f).name.removesuffix(".nii.gz") for f in reviewed_files})
    reviewed_scans = {Path(f).parent.name for f in reviewed_files}
    if rescore:
        result = pd.read_csv(OUT / rescore / "flags.csv", index_col="index", encoding="utf-8-sig",
                             dtype={"delineationID": str, "raterID": str}, keep_default_na=False)
        result["deleted"] = result.deleted.astype(str) == "True"
        table = result.assign(scan=result.scantype + "_" + result.delineationID + "_" + result.session.astype(str))
        name = name or f"rescore-{rescore}"
        print(f"Scoring again {OUT.name}/{rescore}/flags.csv ({len(table)} delineations)")
        return finish(name, items, unseen, reviewed, result, table)
    table = pd.read_csv(fp.TABLE, index_col="index", dtype={"delineationID": str, "raterID": str},
                        keep_default_na=False)
    table["scan"] = table.scantype + "_" + table.delineationID + "_" + table.session.astype(str)
    if scans == "reviewed":
        table = table[table.scan.isin(reviewed_scans)]
    print(f"Benchmark: {len(items)} reviewer items on {len(reviewed)} delineations; "
          f"running fix_problems.py on {len(table)} delineations ({table.scan.nunique()} scans)")
    result = run_pipeline(table.drop(columns="scan"))
    return finish(name, items, unseen, reviewed, result, table)


def finish(name, items, unseen, reviewed, result, table):
    """Scores the result, writes the run folder and appends to history.csv."""
    items, flags = score(items, result, unseen)
    by_type, by_problem = tables(items, flags, reviewed)

    run = datetime.now().strftime("%Y-%m-%d_%H%M") + (f"_{name}" if name else "")
    k = 2
    while (OUT / run).exists():  # never write into an earlier run (two runs in the same minute)
        run = f"{run.split('~')[0]}~{k}"
        k += 1
    run_dir = OUT / run
    run_dir.mkdir(parents=True, exist_ok=True)
    items.to_csv(run_dir / "items.csv", index=False, encoding="utf-8-sig")
    result.to_csv(run_dir / "flags.csv", encoding="utf-8-sig")
    write_report(run_dir, run, items, flags, by_type, by_problem, len(table), table.scan.nunique(), reviewed)
    history = pd.concat([by_type.assign(kind="type", name=by_type.type),
                         by_problem.assign(kind="problem", name=by_problem.problem)]).assign(run=run)
    history = history.reindex(columns=HISTORY_COLUMNS)
    hist = OUT / "history.csv"
    if hist.exists():  # older runs kept; columns added since then are left empty for them
        history = pd.concat([pd.read_csv(hist, encoding="utf-8-sig"), history]).reindex(columns=HISTORY_COLUMNS)
    history.to_csv(hist, index=False, encoding="utf-8-sig")
    print("\nPer error type:\n" + by_type.drop(columns="catchers").to_string(index=False))
    print("\nPer problem:\n" + by_problem.to_string(index=False))
    print(f"\nReport: {(run_dir / 'report.md').relative_to(ROOT)}")


REVIEW_SAMPLE = [  # (category, problem, pattern of its fix text, how many): one delineation per scan, by name order
    ("shifted", "shifted_scan", "", 6),
    ("swap from anatomy only", "swapped_labels", "anatomy suggests", 5),
    ("swap not fixed (Dice)", "swapped_labels", "Dice too low|would merge", 3),
    ("swap fixed (check the relabelling)", "swapped_labels", "^fixed", 3),
    ("real extra nucleus", "extra_nuclei", "real nucleus", 6),
    ("deleted (< 9 nuclei)", "missing_nuclei", "deleted", 3),
    ("incomplete L3", "incomplete", "label 3", 5),
    ("nucleus on one side only", "incomplete", "not drawn", 3),
    ("missing frames", "missing_frames", "", 3),
    ("far points removed", "far_points", "", 2),
    ("stray points removed", "stray_points", "", 2),
]


def review_list(run):
    """RUN/to_review.csv: what the reviewer should check in the viewer (step 4)."""
    run_dir = OUT / run
    flags = pd.read_csv(run_dir / "flags.csv", encoding="utf-8-sig", dtype=str, keep_default_na=False)
    flags["delineation"] = flags.filepath.map(lambda f: Path(f).name.removesuffix(".nii.gz"))
    flags["scan"] = flags.scantype + "_" + flags.delineationID + "_" + flags.session
    _, reviewed_files, unseen = read_reviews()
    reviewed = {Path(f).name.removesuffix(".nii.gz") for f in reviewed_files} - unseen
    problems = [c.removesuffix("_flag") for c in flags.columns if c.endswith("_flag")]
    text = lambda r: " || ".join(f"{p}: {r[f'{p}_fix']}" for p in problems if r[f"{p}_flag"] == "True")
    rows = []
    report = run_dir / "report.md"  # reviewed delineations: flags on nothing the reviewer marked
    if report.exists():
        part = report.read_text(encoding="utf-8").split("## Flags on nothing the reviewer marked")[1].split("\n## ")[0]
        for name, problem in sorted({tuple(l.split("|")[1:3]) for l in part.splitlines()[4:] if l.startswith("| ")}):
            name, problem = name.strip(), problem.strip()
            if name not in reviewed:
                continue
            row = flags[flags.delineation == name].iloc[0]
            rows.append({"category": f"reviewed, {problem} flags nothing you marked", "delineation": name,
                         "scan": row.scan, "rater": row.raterID, "flags": text(row)})
    others = flags[~flags.delineation.isin(reviewed) & ~flags.delineation.isin(unseen)]
    for category, problem, pattern, n in REVIEW_SAMPLE:
        if f"{problem}_flag" not in others:
            continue
        hit = others[(others[f"{problem}_flag"] == "True") & others[f"{problem}_fix"].str.contains(pattern)]
        hit = hit.sort_values("delineation").drop_duplicates("scan").head(n)
        rows += [{"category": category, "delineation": r.delineation, "scan": r.scan, "rater": r.raterID,
                  "flags": text(r)} for _, r in hit.iterrows()]
    clean = others[(others[[f"{p}_flag" for p in problems]] != "True").all(axis=1)]
    clean = clean.sort_values("delineation").drop_duplicates("scan")
    rows += [{"category": "not flagged at all (look for a miss)", "delineation": r.delineation, "scan": r.scan,
              "rater": r.raterID, "flags": ""} for _, r in clean.iloc[::max(len(clean) // 5, 1)].head(5).iterrows()]
    out = pd.DataFrame(rows, columns=["category", "delineation", "scan", "rater", "flags"]).assign(
        your_decision="", comment="")
    out.to_csv(run_dir / "to_review.csv", index=False, encoding="utf-8-sig")
    print(out.groupby("category", sort=False).size().to_string())
    print(f"{len(out)} delineations: {(run_dir / 'to_review.csv').relative_to(ROOT)}")


def learn_anatomy():
    """Median position (and spread) of each label 1-9 relative to the centre of its side, over every delineation of
    DATA/DELINEATION_CLEAN: the ANATOMY table of fix_problems.py."""
    table = pd.read_csv(fp.TABLE, index_col="index", keep_default_na=False)
    rows = []
    for f in table.filepath:
        if (ROOT / f).exists():
            data = fp.load(ROOT / f)[2]
            for side, pos in fp.label_positions(data).items():
                rows += [(label, *xyz) for label, xyz in pos.items() if label in fp.EXPECTED_LABELS]
    df = pd.DataFrame(rows, columns=["label", "x", "y", "z"])
    med, sd = df.groupby("label").median(), df.groupby("label").std()
    print(f"ANATOMY = {{  # from {table.filepath.map(lambda f: (ROOT / f).exists()).sum()} delineations")
    for label in med.index:
        m, s_ = tuple(round(v, 1) for v in med.loc[label]), tuple(round(v, 1) for v in sd.loc[label])
        print(f"    {label}: ({m}, {s_}),")
    print("}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Score fix_problems.py against the manual review of the viewer.")
    parser.add_argument("--name", default="", help="label added to the run folder (e.g. 'baseline')")
    parser.add_argument("--scans", choices=["reviewed", "all"], default="reviewed",
                        help="run on the reviewed scans only (default) or on every scan (flags.csv for all)")
    parser.add_argument("--anatomy", action="store_true", help="print the ANATOMY table recomputed from the data")
    parser.add_argument("--review-list", metavar="RUN", help="write RUN/to_review.csv (step 4 of the plan)")
    parser.add_argument("--rescore", metavar="RUN", help="score again the flags.csv of an earlier run (no rerun)")
    args = parser.parse_args()
    if args.anatomy:
        learn_anatomy()
    elif args.review_list:
        review_list(args.review_list)
    else:
        main(args.name, args.scans, args.rescore)
