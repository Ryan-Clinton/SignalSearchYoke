"""The false candidates of the real Parkes cadences, before and after the checks (docs/parkes-comparison.md, step 1
and "What is reported"): every candidate of each cadence's whole sweep, at S/N 10 and 30, and what checks version 6
calls them, with the exact 95% Poisson interval a block. From a store alone, after
`negative_controls.py checks-here-context` has judged it.

    python tools/parkes_false.py [val|dev]     default val: data/parkes_val; writes STORE/analysis/parkes_false.json
"""
import os
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WHICH = (sys.argv[1:2] or ["val"])[0]
if WHICH not in ("val", "dev"):
    raise SystemExit(__doc__)
os.environ["SSY_DATA"] = str(ROOT / "data" / f"parkes_{WHICH}")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import matched  # noqa: E402
import measure  # noqa: E402
import negative_controls as nc  # noqa: E402
import store  # noqa: E402
import vetting  # noqa: E402
import yoke  # noqa: E402

CUTS = (10, 30)


def tables(db):
    verdicts = nc.candidate_verdicts(db, vetting.VERSION_6, vetting.N_CHECKS)
    out = {}
    for session, target in db.execute("SELECT cadence, target FROM cadences ORDER BY cadence").fetchall():
        blocks = db.execute("SELECT count(*), sum(hits > ?) FROM blocks WHERE session=? AND status='done'",
                            (matched.CROWDED_HITS, session)).fetchone()
        rec = {"target": target, "blocks": blocks[0], "crowded_blocks": blocks[1] or 0, "cuts": {}}
        for cut in CUTS:
            mine = [e for e in verdicts if e["session"] == session and e["snr"] >= cut]
            classes = Counter(nc.verdict_class(e["verdict"]) for e in mine)
            left = sum(v for k, v in classes.items() if k.startswith("unexplained"))
            lo, hi = measure.poisson_interval(left)
            rec["cuts"][str(cut)] = {
                "candidates": len(mine), "verdicts": dict(sorted(classes.items())), "unexplained": left,
                "unexplained_a_block": left / blocks[0] if blocks[0] else None,
                "interval_a_block": [lo / blocks[0], hi / blocks[0]] if blocks[0] else None,
                "left": [{k: e[k] for k in ("event_id", "block", "frequency_mhz", "drift_hz_s", "snr", "verdict")}
                         for e in mine if nc.verdict_class(e["verdict"]).startswith("unexplained")]}
        out[session] = rec
    return out


def main():
    db = store.connect_readonly()
    try:
        out = {"store": WHICH, "version": vetting.VERSION_6, "cadences": tables(db)}
    finally:
        db.close()
    yoke.write(yoke.DATA / "analysis" / "parkes_false.json", out, indent=1, stamp=True)
    for s, r in out["cadences"].items():
        for c, x in r["cuts"].items():
            print(f"{r['target']} {s}, S/N {c}: {x['candidates']} candidates, {x['unexplained']} unexplained in "
                  f"{r['blocks']} blocks, {x['interval_a_block']}")


if __name__ == "__main__":
    main()
