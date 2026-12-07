"""The Parkes comparison's runner tried on the development cadence (docs/parkes-comparison.md, "What is fixed
already": everything is tried on it first, and it is never part of the result). Its store is data/parkes_dev; its
records go to data/parkes_dev/analysis/parkes_comparison/, apart from the validation run's.

    python tools/parkes_comparison_trial.py [BLOCK ...]     default: 10 (quiet)
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ["SSY_DATA"] = str(ROOT / "data" / "parkes_dev")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import parkes_comparison as pc  # noqa: E402
import seti  # noqa: E402


def main(blocks):
    assert pc.OUT.is_relative_to(ROOT / "data" / "parkes_dev"), pc.OUT
    dev = json.loads((ROOT / "data" / "analysis" / "parkes_development.json").read_text(encoding="utf-8"))
    urls = [x["url"] for x in dev["looks"]]
    db = __import__("store").connect_readonly()
    try:
        hits = dict(db.execute("SELECT block_idx, hits FROM blocks WHERE session=?",
                               (seti.parkes_session(urls),)).fetchall())
    finally:
        db.close()
    todo = [(b, "crowded" if hits[b] > __import__("matched").CROWDED_HITS else "clean") for b in blocks]
    pc.run_cadence(dev["star"], seti.parkes_session(urls), urls, todo)
    for b, _ in todo:
        rec = json.loads((pc.OUT / f"{dev['star']}_{b:03d}.json").read_text(encoding="utf-8"))
        print(f"block {b}: seconds {json.dumps(rec.get('seconds'))}", flush=True)


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]] or [10])
