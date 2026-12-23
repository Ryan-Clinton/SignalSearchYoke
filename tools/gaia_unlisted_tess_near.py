"""The unlisted pairs whose Gaia period TESS did not bear out: near misses or wrong? (looked at after, not a test fixed first)

    .venv-gaia\\Scripts\\python tools/gaia_unlisted_tess_near.py        HERE/unlisted_tess_near.json (HERE north/, or south/ with SSY_SKY=south)

`gaia_unlisted_tess.py` asks that *every* TESS dip fall within 0.02 of two phases of Gaia's period P (or 2P). Over TESS's years a period a
little off, or one stray dip, fails that. So for each star it called "not borne out", read again from the light it kept:

- **Share**: the most dips that do fall within 0.02 of two phases, as a share of all, at P or 2P, beside the same at the four controls
  (0.97P, 1.03P, 1.94P, 2.06P).
- **Near**: whether a period within 0.3% of P or 2P keeps every dip (searched in steps of 0.01 of a cycle over TESS's span), beside the same
  search round each control. A near period kept where no control's is says Gaia's period is close but not exact.

Nothing here changes the verdicts of `unlisted_tess.json`.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import gaia_north
import gaia_triples
import gaia_unlisted_catalogues as guc
from gaia_pairs_periods import NEAR, dips, keeps

HERE = gaia_north.HERE
WIDTH = 0.003
FACTORS = {"P": 1, "2P": 2, "0.97P": 0.97, "1.03P": 1.03, "1.94P": 1.94, "2.06P": 2.06}
WORKERS = 4


def share(times, period):
    """The most dips within NEAR of two phases, as a share of all, trying each dip as phase 0 and each other as the second phase."""
    t = np.asarray(times)
    best = 0
    for t0 in t:
        ph = ((t - t0) / period) % 1
        d = np.abs(ph[:, None] - ph[None, :])
        close = np.minimum(d, 1 - d) <= NEAR
        near0 = np.minimum(ph, 1 - ph) <= NEAR
        best = max(best, int(near0.sum() + (close & ~near0[None, :] & ~near0[:, None]).sum(axis=1).max()))
    return round(best / len(t), 3)


def near(times, period):
    """A period within WIDTH of this one that keeps every dip, or None."""
    span = max(times) - min(times)
    step = NEAR / 2 * period / max(span, period)
    for p in np.arange(period * (1 - WIDTH), period * (1 + WIDTH), period * step):
        if keeps(times, p):
            return float(p)
    return None


def one(row):
    s, x, period = row
    try:
        times = dips(gaia_triples.light(x))
    except Exception as e:                      # noqa: BLE001 (a star MAST will not give is said, not dropped)
        return s, {"note": f"not read: {e}"[:80]}
    if len(times) < 4:
        return s, {"note": "fewer than 4 dips on reading again"}
    out = {"dips": len(times)}
    for k, f in FACTORS.items():
        out[k] = {"share": share(times, f * period), "near": near(times, f * period)}
    return s, out


def main(argv):
    gaia_triples.HERE = HERE
    tess = json.loads((HERE / "unlisted_tess.json").read_text(encoding="utf-8"))["stars"]
    rows = [(str(x["source_id"]), x, tess[str(x["source_id"])]["eclipse period"]) for x in guc.pairs()
            if tess.get(str(x["source_id"]), {}).get("verdict") == "not borne out"]
    print(len(rows), "stars", flush=True)
    done = {}
    with ThreadPoolExecutor(WORKERS) as pool:
        for k, (s, v) in enumerate(pool.map(one, rows)):
            done[s] = v
            if (k + 1) % 50 == 0:
                print(f"{k + 1} of {len(rows)} stars", flush=True)
    read = [v for v in done.values() if "dips" in v]
    gaia_near = [v for v in read if v["P"]["near"] or v["2P"]["near"]]
    control_near = [v for v in read if any(v[k]["near"] for k in ("0.97P", "1.03P", "1.94P", "2.06P"))]
    tally = {
        "read": len(read),
        "a period within 0.3% of P or 2P keeps every dip": len(gaia_near),
        "of those, a control's near period keeps them too": sum(1 for v in gaia_near if v in control_near),
        "a control's near period keeps them, P's and 2P's not": sum(1 for v in control_near if v not in gaia_near),
        "median best share at P or 2P": float(np.median([max(v["P"]["share"], v["2P"]["share"]) for v in read])),
        "median best share at a control": float(np.median([max(v[k]["share"] for k in ("0.97P", "1.03P", "1.94P", "2.06P")) for v in read])),
        "share at P or 2P at least 0.9": sum(1 for v in read if max(v["P"]["share"], v["2P"]["share"]) >= 0.9),
        "share at a control at least 0.9": sum(1 for v in read if max(v[k]["share"] for k in ("0.97P", "1.03P", "1.94P", "2.06P")) >= 0.9),
    }
    (HERE / "unlisted_tess_near.json").write_text(json.dumps({"tally": tally, "stars": done}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(tally))


if __name__ == "__main__":
    main(sys.argv[1:])
