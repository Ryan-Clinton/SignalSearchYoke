"""Does TESS bear out Gaia's eclipse period for every unlisted eclipsing pair, north and south? (queue item 8's release)

    .venv-gaia\\Scripts\\python tools/gaia_unlisted_tess.py        HERE/unlisted_tess.json (HERE north/, or south/ with SSY_SKY=south); light kept in HERE/tess/

The pairs are `gaia_unlisted_catalogues.py`'s (1,694 north, 1,898 south). The test, fixed 23 December 2026 before any of these stars' light was read
for it (346 of them, those whose orbit from velocities disagreed, were tested before against their orbit's period by `gaia_pairs_periods.py`):

- **Dips**, as `gaia_pairs_periods.py` finds them (its `dips`, unchanged): MIT's quick-look light (QLP) of each sector in hourly medians; a dip is
  2 hours or more in a row more than 5 times the hour-to-hour scatter and 0.02 mag below the usual. At least 4 dips are needed.
- **Keeps**, its `keeps`, unchanged: every dip within 0.02 of phase 0 or of one other phase.
- **The control.** The same with Gaia's period 3% shorter and 3% longer. A test that cannot tell Gaia's period from one 3% off says nothing.
- **Verdicts.** P = Gaia's eclipse period. **Borne out**: P or 2P keeps the dips, and none of 0.97P, 1.03P, 1.94P or 2.06P does. **Not borne out**:
  neither P nor 2P keeps them. **Not settled**: P or 2P keeps them and a control does too. **Not testable**: fewer than 4 dips, or no light.
  A star MAST will not give is said ("not read"), not dropped.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import gaia_north
import gaia_triples
import gaia_unlisted_catalogues as guc
from gaia_pairs_periods import FEWEST, dips, keeps

HERE = gaia_north.HERE
OFF = 0.03
WORKERS = 4


def one(x):
    period = 1 / x["eclipse"]["frequency"]
    try:
        times = dips(gaia_triples.light(x))
    except Exception as e:                      # noqa: BLE001 (a star MAST will not give is said, not dropped)
        return x["source_id"], {"eclipse period": period, "verdict": f"not read: {e}"[:80]}
    out = {"eclipse period": period, "dips": len(times)}
    if len(times) < FEWEST:
        return x["source_id"], out | {"verdict": "not testable"}
    gaia = keeps(times, period) or keeps(times, 2 * period)
    control = any(keeps(times, f * period) for f in (1 - OFF, 1 + OFF, 2 * (1 - OFF), 2 * (1 + OFF)))
    verdict = "not borne out" if not gaia else "not settled" if control else "borne out"
    return x["source_id"], out | {"gaia keeps": gaia, "a control keeps": control, "verdict": verdict}


def main(argv):
    gaia_triples.HERE = HERE                    # light() keeps the sectors in HERE/tess
    stars = guc.pairs()
    print(len(stars), "stars", flush=True)
    done = {}
    with ThreadPoolExecutor(WORKERS) as pool:
        for k, (s, v) in enumerate(pool.map(one, stars)):
            done[s] = v
            if (k + 1) % 50 == 0:
                print(f"{k + 1} of {len(stars)} stars", flush=True)
    tally = {}
    for v in done.values():
        key = v["verdict"] if not v["verdict"].startswith("not read") else "not read"
        tally[key] = tally.get(key, 0) + 1
    (HERE / "unlisted_tess.json").write_text(json.dumps({"tally": tally, "stars": done}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(tally))


if __name__ == "__main__":
    main(sys.argv[1:])
