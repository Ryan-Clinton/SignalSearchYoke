"""Where the project stands now, written from the records rather than copied by hand: docs/status.md.

    python tools/status.py                  writes docs/status.md
    python tools/status.py --print          prints it instead
    python tools/status.py --observing DIR  the shared observing folder (else SSY_OBSERVING): DIR/requests, DIR/results

Two parts, each from its own records:

- The Gaia stars that faded (data/analysis/gaia_overlap/fades/confidence.json, with ranked.json for which fades are short and
  which lasted over a day): how many have each grade, as tools/gaia_fades_confidence.py set them. The grades are grouped in the
  words of docs/stellar-workflow.md: firm, a joint fit, provisional, in conflict, not explained.
- The stars asked of the telescope (the shared folder's requests/ and results/, written by this project and by TelescopeYoke):
  each request's status, its next event, and the nights of usual brightness it has, counted by the rule the folder's README
  states and TelescopeYoke's askedfor.baseline_nights() applies. A good measurement is not by itself a night of usual brightness:
  it must also be outside the events, in the filter asked for, and have ENOUGH of the minutes asked for as good exposure.
  TelescopeYoke also requires a night to be comparable with the star's other nights (camera, exposure, gain, comparison stars);
  that is not checked here, so a night counted here may still not count there.

A part whose records are not on this machine says so, and the page says which parts it was made from.
"""
import argparse
import json
import os
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FADES = ROOT / "data" / "analysis" / "gaia_overlap" / "fades"
OUT = ROOT / "docs" / "status.md"
ENOUGH = 0.6            # share of a baseline visit's minutes that must be good exposure (TelescopeYoke askedfor.ENOUGH)
LONG = "a confirmed fade on visits over a day apart"

# confidence.json's levels, in the words of docs/stellar-workflow.md ("How sure: the words")
GROUPS = [
    ("firm: seen to repeat", ("repeating",)),
    ("firm: eclipses in TESS, the fade in one", ("eclipses in TESS", "eclipses in TESS, timed by Gaia's own")),
    ("joint fit: eclipses in TESS at a period that needed the fade", ("eclipses in TESS, period fitted with the fade",)),
    ("provisional: one survey", ("one survey",)),
    ("provisional: Gaia's orbit", ("orbit",)),
    ("provisional: possible", ("possible",)),
    ("in conflict with TESS", ("conflicted",)),
    ("not explained", ("not explained",)),
]


def when(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def grades(conf, kinds):
    """{"short"|"long": Counter of levels}, a fade's kind from ranked.json."""
    out = {"short": Counter(), "long": Counter()}
    for star, v in conf.items():
        out["long" if kinds.get(star) == LONG else "short"][v["level"]] += 1
    return out


def grade_rows(counts):
    rows, seen = [], set()
    for name, levels in GROUPS:
        rows.append((name, sum(counts.get(x, 0) for x in levels)))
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


def baseline_verdict(request, run):
    """(counts, why) for one measured run, by the folder's rule; comparability is TelescopeYoke's to judge."""
    asked = (request.get("baseline") or {}).get("minutes", 0)
    need, have = ENOUGH * asked, good_minutes(run)
    if run.get("in_event"):
        return False, "inside an event"
    if run.get("quality") != "good":
        return False, f"run judged {run.get('quality')}"
    if request.get("filter") and run.get("filter") != request["filter"]:
        return False, f"filter {run.get('filter')}, {request['filter']} asked"
    if have < need:
        return False, f"{have:.1f} of the {need:.0f} good minutes needed"
    return True, f"{have:.1f} good minutes of {need:.0f} needed"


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
        counted, notes = set(), []
        for run in runs:
            ok, why = baseline_verdict(r, run)
            if ok:
                counted.add(night_of(run))
            notes.append(f"{night_of(run):%d %b %Y}: {run.get('quality')}, {'counts' if ok else 'does not count'} ({why})")
        rows.append({"star": r["id"].removeprefix("ssy-"), "status": r.get("status", "open"),
                     "next": f"{ahead[0]['start'][:16].replace('T', ' ')}: {ahead[0]['what']}" if ahead else "none listed",
                     "events": len(ahead), "baseline": f"{len(counted)} of {wanted}" if wanted else "none asked",
                     "runs": "; ".join(notes) or "none"})
    return rows


def page(now, conf, kinds, folder):
    lines = ["# Where things stand", "",
             f"Written by `tools/status.py` on {now:%d %B %Y, %H:%M} UTC from the records named below; do not edit by hand. "
             "What each number means, and the words for how sure each is, are in [stellar-workflow.md](stellar-workflow.md). "
             "The radio results are in the [report](report/report.md) and [docs/results/](results/); the plan is "
             "[next-work.md](next-work.md); the reports and where each is published are in [publishing.md](publishing.md).", ""]
    lines += ["## Gaia stars that faded with no known reason", ""]
    if conf is None:
        lines += ["The records (`data/analysis/gaia_overlap/fades/confidence.json`) are not on the machine this was made on.", ""]
    else:
        g = grades(conf, kinds)
        lines += [f"From `confidence.json` ({len(conf)} stars) as `tools/gaia_fades_confidence.py` last graded them. A short fade is one "
                  "Gaia saw within a day; a long one was faint again on a visit over a day later. These grades say what explains a fade, "
                  "not whether the star is new: that is asked separately (`tools/gaia_known.py`).", "",
                  "| Grade | Short fades | Long fades |", "|---|---|---|"]
        short, long_ = dict(grade_rows(g["short"])), dict(grade_rows(g["long"]))
        for name in dict.fromkeys([*short, *long_]):
            lines.append(f"| {name} | {short.get(name, 0)} | {long_.get(name, 0)} |")
        lines += [f"| **all** | **{sum(g['short'].values())}** | **{sum(g['long'].values())}** |", ""]
    lines += ["## Stars asked of the telescope", ""]
    if folder is None:
        lines += ["The shared observing folder (`--observing` or `SSY_OBSERVING`) was not found on the machine this was made on.", ""]
    else:
        lines += ["From the shared folder's `requests/` and `results/`. A request is a suggestion: TelescopeYoke weighs it with its own "
                  "programmes, and Ryan agrees each night's plan at the start of the night. Nothing here schedules anything.", "",
                  f"*Nights of usual brightness* counts a measured run only if it was judged good, outside the events, in the filter asked "
                  f"for, and has at least {ENOUGH:.0%} of the minutes asked for as good exposure (frames judged good times their exposure). "
                  "TelescopeYoke also requires it to match the star's other nights in camera, exposure, gain and comparison stars, "
                  "which is not checked here. A good measurement that is too short is still a measurement; it is not a night of usual "
                  "brightness.", "",
                  "| Star (Gaia DR4) | Request | Next event | Events listed ahead | Nights of usual brightness | Runs measured |",
                  "|---|---|---|---|---|---|"]
        for r in sorted(observing_rows(folder, now), key=lambda r: r["status"] != "open"):
            if r["status"] != "open":
                r["baseline"] = r["next"] = r["events"] = "-"
            lines.append(f"| {r['star']} | {r['status']} | {r['next']} | {r['events']} | {r['baseline']} | {r['runs']} |")
        lines.append("")
    return "\n".join(lines)


def load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--observing", default=os.environ.get("SSY_OBSERVING"))
    ap.add_argument("--print", action="store_true")
    a = ap.parse_args(argv)
    conf = load(FADES / "confidence.json")
    ranked = load(FADES / "ranked.json")
    kinds = {str(s["source_id"]): s.get("kind") for s in (ranked or {}).get("stars", [])}
    folder = Path(a.observing) if a.observing and (Path(a.observing) / "requests").is_dir() else None
    text = page(datetime.now(timezone.utc), conf, kinds, folder)
    if a.print:
        sys.stdout.write(text)
    else:
        OUT.write_text(text, encoding="utf-8")
        print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
