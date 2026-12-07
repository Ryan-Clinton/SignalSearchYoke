"""The Parkes development cadence searched by the search as it is, in a data folder of its own (data/parkes_dev,
never the project's own store): docs/next-work.md, section 3, step 1. Its six URLs come from
data/analysis/parkes_development.json; its session key is seti.parkes_session.

    python tools/parkes_sweep.py [COUNT]     COUNT more blocks (default: the whole band); resumes
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault("SSY_DATA", str(ROOT / "data" / "parkes_dev"))
sys.path.insert(0, str(ROOT))

import seti  # noqa: E402
import yoke  # noqa: E402


def main(count):
    dev = json.loads((ROOT / "data" / "analysis" / "parkes_development.json").read_text(encoding="utf-8"))
    urls = [x["url"] for x in dev["looks"]]
    yoke.DATA.mkdir(parents=True, exist_ok=True)
    return seti.sweep(dev["star"], count=count, files=(seti.parkes_session(urls), urls), wait=True)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 6)
