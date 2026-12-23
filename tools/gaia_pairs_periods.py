"""Of the unlisted eclipsing pairs whose Gaia orbit disagrees with their eclipses, which period do TESS's eclipses keep? (S7)

    .venv-gaia\\Scripts\\python tools/gaia_pairs_periods.py      data/analysis/gaia_overlap/north/pairs_periods.json

`gaia_pairs_strange.py` marked 410 of the 1,694 for an orbit whose period is not 1/3 to 3 times the eclipses'. For 2062383028561022848 TESS's
eclipses fell on the orbit's period, so the eclipse period Gaia fitted was the fault (gaia-everyone.md). The test, fixed before any of the others'
light is read (22 December 2026), for every one of the 410 whose orbit uses velocities (SB1, SB2, AstroSpectroSB1, SB1ScanAngleK1), where an orbit's
period from velocities is the surer:

- **Dips.** MIT's quick-look light (QLP) of each sector, in hourly medians; a dip is 2 hours or more in a row more than 5 times the hour-to-hour
  scatter and 0.02 mag below the usual; its middle is the mean of its hours. At least 4 dips are needed.
- **Which period.** For P the orbit's period and the eclipses', and twice each, the dips' phases from the first dip. A period *keeps* the dips if
  every dip lies within 0.02 of phase 0 or of one other phase (the second eclipse, which need not be at 0.5). The orbit's period wins if it, or
  twice it, keeps them and the eclipses' period and twice it do not: **Gaia's eclipse period wrong**. The other way: **the eclipses' period holds,
  the orbit is another pair's or wrong**. Both or neither: **not settled**.
- Fewer than 4 dips, or no light: **not testable**.

Each of the four periods' answers is kept apart ("each keeps") with the dips' times (MJD), so which of P and 2P kept them is on record.
"""
import json
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import gaia_north
from gaia_triples import light

HERE = gaia_north.HERE
SPECTRO = ("SB1", "SB2", "AstroSpectroSB1", "SB1ScanAngleK1")
NEAR = 0.02
FEWEST = 4


def dips(sectors):
    out = []
    for _, t, m in sectors:
        h = np.floor(t * 24)
        u, i = np.unique(h, return_index=True)
        hm = np.array([np.median(q) for q in np.split(m, i[1:])])
        step = np.diff(hm)[np.diff(u) == 1]
        if not len(step):
            continue
        noise = 1.4826 * np.median(np.abs(step)) / np.sqrt(2)
        low = np.flatnonzero(hm > max(5 * noise, 0.02))
        for run in np.split(low, np.flatnonzero(np.diff(u[low]) > 1) + 1) if len(low) else []:
            if len(run) >= 2:
                out.append(float((u[run].mean() + 0.5) / 24))
    return sorted(out)


def keeps(times, period):
    phase = ((np.array(times) - times[0]) / period) % 1
    near0 = np.minimum(phase, 1 - phase) <= NEAR
    rest = phase[~near0]
    if not len(rest):
        return True
    other = np.median(rest)
    d = np.abs(rest - other)
    return bool(np.all(np.minimum(d, 1 - d) <= NEAR))


def one(row):
    x, orbit_period = row
    period = 1 / x["eclipse"]["frequency"]
    try:
        curves = light(x)
        times = dips(curves)
    except Exception as e:                      # noqa: BLE001 (a star MAST will not give is said, not dropped)
        return x["source_id"], {"verdict": f"not read: {e}"[:80]}
    out = {"eclipse period": period, "orbit period": orbit_period, "dips": len(times), "sectors": [c[0] for c in curves]}
    if len(times) < FEWEST:
        return x["source_id"], out | {"verdict": "not testable"}
    each = {name: keeps(times, p) for name, p in (("orbit", orbit_period), ("twice the orbit", 2 * orbit_period), ("eclipses", period), ("twice the eclipses", 2 * period))}
    orbit = each["orbit"] or each["twice the orbit"]
    eclipse = each["eclipses"] or each["twice the eclipses"]
    verdict = ("Gaia's eclipse period wrong" if orbit and not eclipse else "the eclipses' period holds" if eclipse and not orbit else "not settled")
    # each of the four kept apart, and the dips' times, so a release can say which period kept them (the rule unchanged)
    return x["source_id"], out | {"orbit keeps": orbit, "eclipses keep": eclipse, "each keeps": each, "dip times": [round(d, 5) for d in times], "verdict": verdict}


def main():
    marked = json.loads((HERE / "strange_pairs.json").read_text(encoding="utf-8"))["stars"]
    picked = {x["source_id"]: x for x in json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"]}
    rows = [(picked[r["source_id"]], r["orbit"]["period"]) for r in marked if "orbit disagrees" in r["marks"] and r["orbit"]["type"] in SPECTRO]
    print(len(rows), "stars", flush=True)
    done = {}
    with ThreadPoolExecutor(4) as pool:
        for s, v in pool.map(one, rows):
            done[s] = v
            print(s, v, flush=True)
    tally = {}
    for v in done.values():
        tally[v["verdict"]] = tally.get(v["verdict"], 0) + 1
    (HERE / "pairs_periods.json").write_text(json.dumps({"tally": tally, "stars": done}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(tally))


if __name__ == "__main__":
    main()
