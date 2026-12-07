"""turboSETI 2.3.2 and this search side by side on blocks of the Parkes development cadence (docs/next-work.md,
section 3), by turbo_checks.block as the Green Bank comparison ran it: does turboSETI take an upward band, and does
it recover planted signals there with the right drift? Development data only; records in data/parkes_dev.

    python tools/parkes_turbo_trial.py [BLOCK ...]     default: 10 (quiet) and 66 (crowded)

Each block gets matched.tones (seed [12, block]) planted; turbo_checks.block writes its record, and this sums, at
each cut, the planted signals each pipeline recovered in all three ON looks, and the false candidates of the 19
wrong choices. data/parkes_dev/analysis/parkes_turbo_trial.json.
"""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.environ["SSY_DATA"] = str(ROOT / "data" / "parkes_dev")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import numpy as np  # noqa: E402

import matched  # noqa: E402
import seti  # noqa: E402
import turbo_checks as tc  # noqa: E402
import yoke  # noqa: E402

CLASSES = {10: "clean", 66: "crowded"}


def main(blocks):
    dev = json.loads((ROOT / "data" / "analysis" / "parkes_development.json").read_text(encoding="utf-8"))
    urls = [x["url"] for x in dev["looks"]]
    session = seti.parkes_session(urls)
    block_list = seti.blocks(seti.reading.prepare(urls[:1])[0])
    base = yoke.DATA / "analysis" / "parkes_turbo_trial"
    base.mkdir(parents=True, exist_ok=True)
    out = {"star": dev["star"], "blocks": {}}
    for b in blocks:
        cad = matched._cadence(seti.read_looks(urls, *block_list[b]), urls)
        ts = matched.tones(cad, np.random.default_rng([12, b]))
        yoke.write(base / f"block_{b:03d}.json", {"tstarts": [c["s"]["tstart"] for c in cad], "tones": ts}, indent=1)
        del cad
        rec = tc.block(dev["star"], session, urls, base, b, CLASSES.get(b, "?"), block_list)
        found = {v: {str(c): sum(c in r["found"][v] for r in rec["rows"]) for c in tc.CUTS}
                 for v in ("ours", "turbo", "turbo_zero")}
        out["blocks"][str(b)] = {"class": CLASSES.get(b, "?"), "signals": len(rec["rows"]), "found": found,
                                 "false": rec["false"]}
        print(f"block {b}: of {len(rec['rows'])}, at 30 ours {found['ours'].get('30')}, turbo "
              f"{found['turbo'].get('30')}; false at 30 ours {rec['false']['ours'].get('30')}, turbo "
              f"{rec['false']['turbo'].get('30')}", flush=True)
    yoke.write(base / "summary.json", out, indent=1, stamp=True)


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1:]] or sorted(CLASSES))
