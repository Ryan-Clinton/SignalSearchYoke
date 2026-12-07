"""Parkes cadences searched by the search as it is, each in a data folder of its own, never the project's own store.

    python tools/parkes_sweep.py [COUNT]        the development cadence (docs/next-work.md, section 3, step 1),
                                                in data/parkes_dev; COUNT more blocks (default: the whole band)
    python tools/parkes_sweep.py val [COUNT]    the two validation cadences (docs/parkes-comparison.md, step 1),
                                                from data/analysis/parkes_selection/draw.json, in data/parkes_val

Each resumes. Six URLs a cadence; its session key is seti.parkes_session.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAL = sys.argv[1:2] == ["val"]
os.environ.setdefault("SSY_WAIT_FOR_NETWORK", "1")   # a long run waits out the archive's outages
os.environ.setdefault("SSY_DATA", str(ROOT / "data" / ("parkes_val" if VAL else "parkes_dev")))
sys.path.insert(0, str(ROOT))

import seti  # noqa: E402
import yoke  # noqa: E402

ANALYSIS = ROOT / "data" / "analysis"


def cadences():
    if not VAL:
        dev = json.loads((ANALYSIS / "parkes_development.json").read_text(encoding="utf-8"))
        return [(dev["star"], [x["url"] for x in dev["looks"]])]
    draw = json.loads((ANALYSIS / "parkes_selection" / "draw.json").read_text(encoding="utf-8"))
    return [(c["star"], c["looks"]) for c in draw["chosen"]]


def main(count):
    yoke.DATA.mkdir(parents=True, exist_ok=True)
    for star, urls in cadences():
        seti.sweep(star, count=count, files=(seti.parkes_session(urls), urls), wait=True)


if __name__ == "__main__":
    rest = sys.argv[2:] if VAL else sys.argv[1:]
    main(int(rest[0]) if rest else 10 ** 6)
