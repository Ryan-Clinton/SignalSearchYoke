"""Where the project stands now, written from the records rather than copied by hand: docs/status.md.

    python tools/status.py                  writes docs/status.md
    python tools/status.py --print          prints it instead
    python tools/status.py --observing DIR  the shared observing folder (else SSY_OBSERVING): DIR/requests, DIR/results
    python tools/status.py --partial        writes it even where records the page was last made from are missing here

Each part from its own records, each group of stars apart (no star is in two of them; the page checks):

- The Gaia stars with a confirmed fade (fades/confidence.json, with ranked.json for which fades are short and which lasted over a day; a
  star ranked.json does not have is counted as of unknown kind, not guessed): how many have each grade, as gaia_fades_confidence.py set
  them, in the words of docs/stellar-workflow.md.
- The stars whose every fade Gaia measured once (fades/single.json): what other surveys saw at the moment; those seen or faint then, graded
  (confidence_single.json); and those no other survey measured and all of Gaia's bands support, graded by the dips search's periods
  (confidence_alone.json) beside the control with each fade moved 3 to 50 days (confidence_alone_moved.json), which says how many grades
  luck earns.
- The stars asked of the telescope (the shared folder's requests/ and results/). Whether a run is a night of usual brightness is
  TelescopeYoke's to say (askedfor.baseline_nights(): outside the events as the request now stands, judged good, in the filter wanted, ENOUGH
  of the minutes asked for as good exposure, and comparable with the star's other nights in camera, exposure, gain and comparison stars).
  Where a result carries TelescopeYoke's verdict ("baseline": {"counts", "why"}) the page uses it. Where it does not, the page applies
  every part of the rule it can from the shared files (the events as they stand now, the filter wanted, L where none is asked, as
  TelescopeYoke's askedfor.band_of() takes it) and says "at most": comparability needs TelescopeYoke's own records.

The page ends with what it was made from: each record's checksum and when it last changed, the commit of this repository's code and of the
shared folder, and the search rules in force (fades/rules.json). tests/test_status_current.py fails when a record on the machine no longer matches
the checksum written, so the page cannot quietly go stale where the records are.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FADES = ROOT / "data" / "analysis" / "gaia_overlap" / "fades"
OUT = ROOT / "docs" / "status.md"
ENOUGH = 0.6            # share of a baseline visit's minutes that must be good exposure (TelescopeYoke askedfor.ENOUGH)
DEFAULT_FILTER = "L"    # the filter TelescopeYoke uses where a request names none (askedfor.band_of)
LONG = "a confirmed fade on visits over a day apart"
RECORDS = ("confidence.json", "ranked.json", "single.json", "confidence_single.json", "dips_alone.json", "confidence_alone.json",
           "confidence_alone_moved.json", "rules.json")
SOURCES = re.compile(r"<!-- sources: (\{.*\}) -->")

# confidence.json's levels, in the words of docs/stellar-workflow.md ("How sure: the words")
GROUPS = [
    ("firm: seen to repeat", ("repeating",)),
    ("firm: eclipses in TESS, the fade in one", ("eclipses in TESS", "eclipses in TESS, timed by Gaia's own")),
    ("joint fit: eclipses in TESS at a period that needed the fade", ("eclipses in TESS, period fitted with the fade",)),
    ("provisional: one survey", ("one survey",)),
    ("provisional: Gaia's orbit", ("orbit",)),
    ("provisional: possible", ("possible",)),
    ("in conflict with TESS", ("conflicted",)),
    ("a companion in Gaia's window", ("a companion in Gaia's window",)),
    ("not explained", ("not explained",)),
    ("no period found", ("no period",)),
]


def when(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def grades(conf, kinds):
    """{"short"|"long"|"unknown": Counter of levels}, a fade's kind from ranked.json; a star it does not have is of unknown kind."""
    out = {"short": Counter(), "long": Counter(), "unknown": Counter()}
    for star, v in conf.items():
        kind = kinds.get(star)
        out["unknown" if kind is None else "long" if kind == LONG else "short"][v["level"]] += 1
    return out


def grade_rows(counts):
    rows, seen = [], set()
    for name, levels in GROUPS:
        n = sum(counts.get(x, 0) for x in levels)
        rows.append((name, n))
        seen.update(levels)
    other = sum(n for level, n in counts.items() if level not in seen)
    if other:
        rows.append(("other (a level this page does not know)", other))
    return rows


def good_minutes(run):
    """Minutes of good exposure: points judged good times the exposure, as TelescopeYoke's askedfor.sessions() counts them."""
    points = run.get("points")
    good = sum(1 for p in points if p.get("quality") == "good") if isinstance(points, list) else (points or 0)
    return good * run["exposure_s"] / 60


def events_in(request, start, end):
    """The request's events, as it stands now, that any of start..end fell in, the middle's error allowed for (askedfor.events_in)."""
    out = []
    for e in request.get("events", []):
        spare = timedelta(minutes=e.get("error_minutes", 0) if e.get("middle") else 0)
        if start <= when(e["end"]) + spare and end >= when(e["start"]) - spare:
            out.append(e)
    return out


def baseline_verdict(request, run):
    """(counts, why, by): TelescopeYoke's verdict where the result carries one; else what the shared files can settle, by "here",
    which is an upper bound: comparability with the star's other nights needs TelescopeYoke's records."""
    said = run.get("baseline")
    if isinstance(said, dict) and isinstance(said.get("counts"), bool):
        return said["counts"], said.get("why") or "", "TelescopeYoke"
    asked = (request.get("baseline") or {}).get("minutes", 0)
    need, have = ENOUGH * asked, good_minutes(run)
    if events_in(request, when(run["start"]), when(run.get("end") or run["start"])):
        return False, "inside an event as the request now stands", "here"
    if run.get("quality") != "good":
        return False, f"run judged {run.get('quality')}", "here"
    band = request.get("filter") or DEFAULT_FILTER
    if run.get("filter") != band:
        return False, f"filter {run.get('filter')}, {band} wanted", "here"
    if have < need:
        return False, f"{have:.1f} of the {need:.0f} good minutes needed", "here"
    return True, f"{have:.1f} good minutes of {need:.0f} needed; comparability not judged here", "here"


def night_of(run):
    return (when(run["start"]) - timedelta(hours=12)).date()


def observing_rows(folder, now):
    rows = []
    for path in sorted((folder / "requests").glob("ssy-*.json")):
        r = json.loads(path.read_text(encoding="utf-8"))
        result = folder / "results" / path.name
        runs = json.loads(result.read_text(encoding="utf-8"))["runs"] if result.exists() else []
        ahead = sorted((e for e in r.get("events", []) if when(e["end"]) > now), key=lambda e: e["start"])
        wanted = (r.get("baseline") or {}).get("nights", 0)
        counted, unsure, notes = set(), False, []
        for run in runs:
            ok, why, by = baseline_verdict(r, run)
            if ok:
                counted.add(night_of(run))
                unsure |= by != "TelescopeYoke"
            notes.append(f"{night_of(run):%d %b %Y}: {run.get('quality')}, {'counts' if ok else 'does not count'} ({why}; by {by})")
        rows.append({"star": r["id"].removeprefix("ssy-"), "status": r.get("status", "open"),
                     "next": f"{ahead[0]['start'][:16].replace('T', ' ')}: {ahead[0]['what']}" if ahead else "none listed",
                     "events": len(ahead),
                     "baseline": f"{'at most ' if unsure else ''}{len(counted)} of {wanted}" if wanted else "none asked",
                     "runs": "; ".join(notes) or "none"})
    return rows


def checksum(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def changed(path):
    return f"{datetime.fromtimestamp(path.stat().st_mtime, timezone.utc):%Y-%m-%d %H:%M}"


def commit(folder):
    try:
        return subprocess.run(["git", "-c", "safe.directory=*", "-C", str(folder), "log", "-1", "--format=%h %cs"],
                              capture_output=True, text=True, timeout=30).stdout.strip() or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def observing_files(folder):
    return sorted([*(folder / "requests").glob("ssy-*.json"), *(folder / "results").glob("ssy-*.json")])


def observing_checksum(folder):
    h = hashlib.sha256()
    for f in observing_files(folder):
        h.update(f"{f.parent.name}/{f.name}".encode() + f.read_bytes())
    return h.hexdigest()[:16]


def sources(records, folder):
    """{name: checksum} of what the page is made from: the records found and the observing folder's files together."""
    out = {name: checksum(FADES / name) for name in RECORDS if name in records}
    if folder is not None:
        out["observing"] = observing_checksum(folder)
    return out


def level_table(columns):
    """Rows of grades for {column title: Counter}."""
    rows = {title: dict(grade_rows(c)) for title, c in columns.items()}
    names = [n for n in dict.fromkeys(n for r in rows.values() for n in r) if any(r.get(n) for r in rows.values())]
    lines = ["| Grade | " + " | ".join(columns) + " |", "|---|" + "---|" * len(columns)]
    lines += [f"| {n} | " + " | ".join(str(rows[t].get(n, 0)) for t in columns) + " |" for n in names]
    lines.append("| **all** | " + " | ".join(f"**{sum(c.values())}**" for c in columns.values()) + " |")
    return lines


def confirmed_part(records):
    conf, ranked = records.get("confidence.json"), records.get("ranked.json")
    lines = ["## Gaia stars with a confirmed fade and no known reason", ""]
    if conf is None:
        return lines + ["The record (`fades/confidence.json`) is not on the machine this was made on.", ""]
    kinds = {str(s["source_id"]): s.get("kind") for s in (ranked or {}).get("stars", [])}
    g = grades(conf, kinds)
    columns = {"Short fades": g["short"], "Long fades": g["long"]}
    if g["unknown"]:
        columns["Kind not known (not in ranked.json)"] = g["unknown"]
    return lines + [f"From `confidence.json` ({len(conf)} stars) as `tools/gaia_fades_confidence.py` last graded them. A short fade is one "
                    "Gaia saw within a day; a long one was faint again on a visit over a day later. These grades say what explains a fade, "
                    "not whether the star is new: that is asked separately (`tools/gaia_known.py`).", "", *level_table(columns), ""]


def once_part(records):
    single, graded = records.get("single.json"), records.get("confidence_single.json")
    alone, alone_graded, moved = records.get("dips_alone.json"), records.get("confidence_alone.json"), records.get("confidence_alone_moved.json")
    lines = ["## Gaia stars whose every fade was measured once", ""]
    if single is None:
        return lines + ["The record (`fades/single.json`) is not on the machine this was made on.", ""]
    standing = Counter(v.get("standing") for v in single.values())
    lines += [f"From `single.json` ({len(single)} stars, none in the group above): one measurement may be a fault, so these are kept apart. "
              "What another survey (ASAS-SN, ZTF) saw at the moment of the fade, by `tools/gaia_fades_single.py`:", "",
              "| Another survey at the moment | Stars |", "|---|---|", *(f"| {k} | {n} |" for k, n in standing.most_common()), ""]
    if graded is not None:
        by = {}
        for v in graded.values():
            by.setdefault(v.get("another survey then") or "unknown", Counter())[v["level"]] += 1
        lines += [f"**Seen, or faint within a day, in another survey** (`confidence_single.json`, {len(graded)} stars with a period search): "
                  "graded as the group above is. Faint within a day says the star varies then, not that the fade was the same.", "",
                  *level_table(by), ""]
    if alone_graded is not None:
        columns = {"The fades as measured": Counter(v["level"] for v in alone_graded.values())}
        if moved is not None:
            columns["Control: each fade moved 3 to 50 days"] = Counter(v["level"] for v in moved.values())
        lines += [f"**No other survey measured them, and all of Gaia's bands support the fade** (`dips_alone.json`, "
                  f"{len(alone or alone_graded)} stars; graded in `confidence_alone.json` by the periods of the dips search, each timed from its "
                  "deepest fade). Nothing else saw the fade, so a grade says the star eclipses then, not that another survey saw it; the control "
                  "says how many of each grade luck earns.", "", *level_table(columns), ""]
    return lines


def overlap(records):
    groups = {"confidence.json": records.get("confidence.json"), "single.json": records.get("single.json")}
    sets = {k: set(v) for k, v in groups.items() if v}
    names = list(sets)
    return [(a, b, len(sets[a] & sets[b])) for i, a in enumerate(names) for b in names[i + 1:] if sets[a] & sets[b]]


def observing_part(folder, now):
    lines = ["## Stars asked of the telescope", ""]
    if folder is None:
        return lines + ["The shared observing folder (`--observing` or `SSY_OBSERVING`) was not found on the machine this was made on.", ""]
    lines += ["From the shared folder's `requests/` and `results/`. A request is a suggestion: TelescopeYoke weighs it with its own "
              "programmes, and Ryan agrees each night's plan at the start of the night. Nothing here schedules anything.", "",
              "*Nights of usual brightness* are TelescopeYoke's to count: outside the events as the request now stands, judged good, in the "
              f"filter wanted ({DEFAULT_FILTER} where none is named), at least {ENOUGH:.0%} of the minutes asked for as good exposure, and "
              "taken as the star's other nights are (camera, exposure, gain, comparison stars). Where a result carries TelescopeYoke's "
              "verdict it is used (\"by TelescopeYoke\"). Where it does not, every part but the last is applied here (\"by here\"), and the "
              "count is \"at most\". A good measurement that is too short is still a measurement; it is not a night of usual brightness.", "",
              "| Star (Gaia DR4) | Request | Next event | Events listed ahead | Nights of usual brightness | Runs measured |",
              "|---|---|---|---|---|---|"]
    for r in sorted(observing_rows(folder, now), key=lambda r: r["status"] != "open"):
        if r["status"] != "open":
            r["baseline"] = r["next"] = r["events"] = "-"
        lines.append(f"| {r['star']} | {r['status']} | {r['next']} | {r['events']} | {r['baseline']} | {r['runs']} |")
    return lines + [""]


def made_from(records, folder):
    lines = ["## What this page was made from", "",
             f"This repository's code at {commit(ROOT)}; the search rules in force (`fades/rules.json`): "
             + (", ".join(f"{k} {v}" for k, v in records["rules.json"].items()) if records.get("rules.json") else "not on this machine") + ".", "",
             "| Record | Checksum (SHA-256, first 16) | Last changed (UTC) |", "|---|---|---|"]
    for name in RECORDS:
        if name in records:
            lines.append(f"| `fades/{name}` | {checksum(FADES / name)} | {changed(FADES / name)} |")
        else:
            lines.append(f"| `fades/{name}` | not on this machine | - |")
    if folder is not None:
        files = observing_files(folder)
        last = max((changed(f) for f in files), default="-")
        lines.append(f"| shared `observing/` ({len(files)} files, at commit {commit(folder)}) | {observing_checksum(folder)} | {last} |")
    else:
        lines.append("| shared `observing/` | not on this machine | - |")
    clash = overlap(records)
    if clash:
        lines += ["", "**Stars in two groups:** " + "; ".join(f"{a} and {b} share {n}" for a, b, n in clash) + ". The groups above overlap there."]
    return lines + ["", f"<!-- sources: {json.dumps(sources(records, folder), sort_keys=True)} -->", ""]


def page(now, records, folder):
    lines = ["# Where things stand: stellar anomaly grades and follow-up observations", "",
             f"Written by `tools/status.py` on {now:%d %B %Y, %H:%M} UTC from the records named at the end, each with when it last changed; "
             "do not edit by hand. What each number means, and the words for how sure each is, are in [stellar-workflow.md](stellar-workflow.md). "
             "The radio results are in the [report](report/report.md) and [docs/results/](results/); the plan is "
             "[next-work.md](next-work.md); the reports and where each is published are in [publishing.md](publishing.md).", ""]
    return "\n".join(lines + confirmed_part(records) + once_part(records) + observing_part(folder, now) + made_from(records, folder))


def load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def written_from(text):
    """{source: checksum} a page says it was made from, or {}."""
    m = SOURCES.search(text or "")
    return json.loads(m.group(1)) if m else {}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--observing", default=os.environ.get("SSY_OBSERVING"))
    ap.add_argument("--print", action="store_true")
    ap.add_argument("--partial", action="store_true", help="write even where records the page was last made from are missing here")
    a = ap.parse_args(argv)
    records = {name: got for name in RECORDS if (got := load(FADES / name)) is not None}
    folder = Path(a.observing) if a.observing and (Path(a.observing) / "requests").is_dir() else None
    text = page(datetime.now(timezone.utc), records, folder)
    if a.print:
        sys.stdout.write(text)
        return
    lost = set(written_from(OUT.read_text(encoding="utf-8") if OUT.exists() else "")) - set(sources(records, folder))
    if lost and not a.partial:
        raise SystemExit(f"not written: {OUT.relative_to(ROOT)} was made from {', '.join(sorted(lost))}, which this machine does not have "
                         "(set --observing or SSY_OBSERVING for the shared folder); --partial writes it without them")
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
