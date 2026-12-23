"""The pairs left "not settled" between Gaia's velocity orbit and its eclipses, timed in TESS's light at each period (S7).

    .venv-gaia\\Scripts\\python tools/gaia_pairs_timed.py      data/analysis/gaia_overlap/north/pairs_timed.json

`gaia_pairs_periods.py` asked which period TESS's dips keep, and 56 kept both or neither. Its dips were hourly medians; this fits the eclipses
themselves. The test, fixed before it is run on any star (22 December 2026):

- **The stars:** those of pairs_periods.json "not settled".
- **The fit:** `gaia_tess_times.fit`, every TESS period here comes from it, on QLP's light (`gaia_triples.light`), started at TESS's first dip
  (`gaia_pairs_periods.dips`), its length Gaia's primary eclipse duration times the eclipse period, at least 1.5 hours and at most 0.3 of the
  period tried; tried at the orbit's period and twice it, and at the eclipses' and twice it.
- **A period times the eclipses** if the fit holds 3 eclipses or more, ends within 0.1% of where it started, and its eclipses' times scatter
  about it by no more than 3 times their errors (chi-squared over its count less 2 at most 9).
- **Verdict**, as `gaia_pairs_periods.py`'s: **Gaia's eclipse period wrong** if the orbit's or twice it times them and neither of the eclipses'
  does; **the eclipses' period holds** the other way; **not settled** if both or neither; **not testable** with no TESS light or no dips.
"""
import json

import numpy as np

import gaia_north
from gaia_pairs_periods import dips
from gaia_triples import light

HERE = gaia_north.HERE
FEWEST, MOVED, SCATTER = 3, 0.001, 9.0


def times(curves, start, period, length):
    from gaia_tess_times import fit
    try:
        got = fit(curves, start, period, min(max(length, 1.5 / 24), 0.3 * period))
    except (np.linalg.LinAlgError, ValueError):
        return None
    if got is None or len(got["eclipses"]) < FEWEST or abs(got["period"] / period - 1) > MOVED:
        return None
    reduced = got["chi squared"] / max(len(got["eclipses"]) - 2, 1)
    # the eclipses' own times kept with the fit, so a release carries the evidence (the rule unchanged)
    return {"period": got["period"], "period error": float(got["covariance"][1][1] ** 0.5), "middle": got["middle"], "eclipses": len(got["eclipses"]),
            "reduced chi squared": reduced, "eclipse times": [{"mjd": round(x["at"], 5), "error": round(x["error"], 5)} for x in got["eclipses"]]} if reduced <= SCATTER else None


def one(row):
    x, orbit = row
    e = x["eclipse"]
    period = 1 / e["frequency"]
    length = (e.get("derived_primary_ecl_duration") or 0.05) * period
    try:
        sectors = light(x)
    except Exception as err:                    # noqa: BLE001 (a star MAST will not give is said, not dropped)
        return x["source_id"], {"verdict": f"not read: {err}"[:80]}
    found = dips(sectors)
    if not sectors or not found:
        return x["source_id"], {"verdict": "not testable"}
    curves = [(t, 10 ** (-0.4 * m)) for _, t, m in sectors]
    tried = {name: times(curves, found[0], p, length) for name, p in
             (("orbit", orbit), ("twice the orbit", 2 * orbit), ("eclipses", period), ("twice the eclipses", 2 * period))}
    o = bool(tried["orbit"] or tried["twice the orbit"])
    c = bool(tried["eclipses"] or tried["twice the eclipses"])
    verdict = "Gaia's eclipse period wrong" if o and not c else "the eclipses' period holds" if c and not o else "not settled"
    return x["source_id"], {"tried": tried, "sectors": [s for s, _, _ in sectors], "verdict": verdict}


def main():
    from concurrent.futures import ThreadPoolExecutor
    left = [s for s, v in json.loads((HERE / "pairs_periods.json").read_text(encoding="utf-8"))["stars"].items() if v["verdict"] == "not settled"]
    picked = {x["source_id"]: x for x in json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"]}
    orbits = json.loads((HERE / "pairs_periods.json").read_text(encoding="utf-8"))["stars"]
    rows = [(picked[s], orbits[s]["orbit period"]) for s in left]
    print(len(rows), "stars", flush=True)
    out = {}
    with ThreadPoolExecutor(4) as pool:
        for s, v in pool.map(one, rows):
            out[s] = v
            print(s, v["verdict"], flush=True)
    tally = {}
    for v in out.values():
        tally[v["verdict"]] = tally.get(v["verdict"], 0) + 1
    (HERE / "pairs_timed.json").write_text(json.dumps({"tally": tally, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(tally))


if __name__ == "__main__":
    main()
