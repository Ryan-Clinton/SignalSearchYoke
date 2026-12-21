"""Forget what the steps kept of some stars, so that running the steps again works them out afresh.

    python tools/gaia_forget.py STAR ...                   their answers in every record that keeps answers star by star
    python tools/gaia_forget.py STAR ... --measurements    and the ASAS-SN and ZTF measurements kept of them, which are then asked again
    python tools/gaia_forget.py STAR ... --in RECORD ...   only in those records (e.g. dips_single.json), keeping the steps above them
    python tools/gaia_forget.py STAR ... --dry-run         says what would go, and changes nothing

The steps that ask surveys or search keep each star's answer and pass over a star they have, so that a run cut short resumes where it
stopped (docs/stellar-workflow.md, "Running steps again"). A kept answer is set aside by itself only when the step's own rules change
(RULES in the tool) or, for the period search, when the star's fade in ranked.json is no longer the one it was timed from. When anything
else a step reads has changed for some stars (new measurements, a hand correction, a step above them run again), forget those stars here
and run the steps from the one that changed down to the grades. Forget them only from the records of the steps below what changed
(`--in`): an answer above it still stands, and forgetting it costs the surveys' time. Records that are written whole each time (the grades, bands, TESS's) need
no forgetting: running them again remakes them.
"""
import argparse
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap"
HERE = OUT / "fades"
KEPT = ("single.json", "neighbours.json", "periods.json", "periods_single.json", "dips.json", "dips_single.json", "dips_alone.json",
        "events.json", "ground.json")                  # each {star: answer}, and its step passes over a star it has


def forget(stars, measurements=False, dry=False, here=HERE, out=OUT, only=None):
    """[(what, star)] removed; `only`: the records to forget them in (all of KEPT if None)."""
    stars, gone = [str(s) for s in stars], []
    unknown = set(only or ()) - set(KEPT)
    if unknown:
        raise SystemExit(f"not a record that keeps answers star by star: {', '.join(sorted(unknown))} (they are: {', '.join(KEPT)})")
    for name in (n for n in KEPT if only is None or n in only):
        path = here / name
        if not path.exists():
            continue
        kept = json.loads(path.read_text(encoding="utf-8"))
        hit = [s for s in stars if s in kept]
        if hit and not dry:
            path.write_text(json.dumps({k: v for k, v in kept.items() if k not in hit}, indent=1), encoding="utf-8")
        gone += [(name, s) for s in hit]
    if measurements:
        for s in stars:
            for path in (out / "ground" / f"{s}.csv", out / "ground" / f"ztf-{s}.csv"):
                if path.exists():
                    if not dry:
                        path.unlink()
                    gone.append((f"ground/{path.name}", s))
    return gone


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("stars", nargs="+")
    ap.add_argument("--measurements", action="store_true", help="the ASAS-SN and ZTF measurements kept of them too")
    ap.add_argument("--in", dest="only", nargs="+", metavar="RECORD", help="only these records")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    gone = forget(a.stars, a.measurements, a.dry_run, only=a.only)
    for what, star in gone:
        print(f"{'would forget' if a.dry_run else 'forgot'} {star} in {what}")
    print(f"{len(gone)} kept answers {'would go' if a.dry_run else 'gone'}; run the steps from the one that changed down to the grades")


if __name__ == "__main__":
    main()
