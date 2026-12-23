"""An eclipse by or of the third star of 5609723138263632256 at its past conjunctions, in ASAS-SN's light (S9; the south's triple).

    .venv-gaia\\Scripts\\python tools/gaia_third_ground.py ephemeris     south/third_ground_ephemeris.json  (SSY_SKY=south; TESS's dips)
    python tools/gaia_third_ground.py look                               south/third_ground.json            (asassnV3 and pandas; ASAS-SN)

`gaia_third_reach.py` left an eclipse by or of the third star possible (1.5 to 2.3 errors from DR4's inclination) and dated the conjunctions
(south/third_reach_5609723138263632256.json). The test, fixed 23 December 2026 before ASAS-SN's light of the star was read for it:

- **The inner pair's eclipses** are left out: an ephemeris fitted to TESS's dips at phase 0 (`gaia_pairs_periods.dips`, from the first dip at
  4.3094 days; a straight line through each dip's time against its cycle), its second eclipse at the median phase of the other dips. Every ASAS-SN
  point within 0.04 of a phase of either is set aside (an inner eclipse lasts about 0.04 of the period).
- **The light**: ASAS-SN's points of quality 0, each camera, field and band with 20 points or more measured from its own median; then each night's
  median of the points left, nights of 2 points or more only.
- **Faint**: a night 0.1 mag or more below the usual and more than 4 times the nights' scatter (1.4826 times the median absolute deviation).
- **The windows**: each past conjunction's date, 3 of its errors either side (2018's two and 2022's two; the ephemeris and dates as written in
  those files).
- **Verdict**: **seen** if the windows hold a faint night and their faint nights are more than the rest of the light makes likely (binomial, by
  the share of faint nights outside the windows, p under 0.01); **not seen** otherwise, with the nights the windows hold, since few nights in a
  window leave an eclipse of a day or so unwatched.
"""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap" / ("south" if os.environ.get("SSY_SKY") == "south" else "north")

STAR = "5609723138263632256"
INNER = 4.3094
NEAR = 0.04
DEEP = 0.1
TIMES = 4.0
WIDE = 3.0
LEAST = 20
P = 0.01


def ephemeris():
    import gaia_north
    import gaia_triples
    from gaia_pairs_periods import NEAR as KEEP
    from gaia_pairs_periods import dips
    picked = {x["source_id"]: x for x in json.loads((gaia_north.HERE / "picked.json").read_text(encoding="utf-8"))["stars"]}
    gaia_triples.HERE = gaia_north.HERE
    times = np.array(dips(gaia_triples.light(picked[STAR])))
    phase = ((times - times[0]) / INNER) % 1
    at0 = np.minimum(phase, 1 - phase) <= KEEP
    cycle = np.round((times[at0] - times[0]) / INNER)
    period, start = np.polyfit(cycle, times[at0], 1)
    rest = ((times[~at0] - start) / period) % 1
    out = {"period": float(period), "start": float(start), "second": float(np.median(rest)), "dips at 0": int(at0.sum()), "dips": len(times),
           "largest miss at 0, days": float(np.max(np.abs(times[at0] - (start + cycle * period))))}
    (HERE / "third_ground_ephemeris.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


def look():
    import pandas as pd
    from asassnV3 import Client
    here = HERE
    eph = json.loads((here / "third_ground_ephemeris.json").read_text(encoding="utf-8"))
    reach = json.loads((here / f"third_reach_{STAR}.json").read_text(encoding="utf-8"))
    windows = [(t, e) for key in ("conjunction at 90", "conjunction at 270") for t, e in reach[key]["MJD and error"] if 57000 < t < 60500]
    path = here / "ground" / f"{STAR}.csv"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        got = Client().star_lc(f"gaia:{STAR}")
        got = getattr(got, "data", got)
        (got.to_pandas() if hasattr(got, "to_pandas") else got).to_csv(path, index=False)
    d = pd.read_csv(path)
    d = d[(d.quality == 0) & (d.flux > 0)]
    parts = []
    for _, x in d.groupby(["camera", "field", "band"]):
        if len(x) >= LEAST:
            parts.append(pd.DataFrame({"mjd": x.bjd - 2400000.5, "off": -2.5 * np.log10(x.flux / x.flux.median())}))
    pts = pd.concat(parts)
    ph = ((pts.mjd - eph["start"]) / eph["period"]) % 1
    inside = (np.minimum(ph, 1 - ph) <= NEAR) | (np.abs(((ph - eph["second"] + 0.5) % 1) - 0.5) <= NEAR)
    kept = pts[~inside]
    g = kept.groupby(np.floor(kept.mjd)).off
    nights = pd.DataFrame({"off": g.median(), "n": g.size()})
    nights = nights[nights.n >= 2]
    scatter = 1.4826 * float(np.median(np.abs(nights.off - nights.off.median())))
    faint = (nights.off >= DEEP) & (nights.off > TIMES * scatter)
    inwin = np.zeros(len(nights), bool)
    per = []
    for t, e in windows:
        w = (nights.index >= t - WIDE * e) & (nights.index <= t + WIDE * e)
        inwin |= w
        per.append({"conjunction": t, "error": e, "nights": int(w.sum()), "faint": [[int(k), round(float(v), 3)] for k, v in nights.off[w & faint].items()]})
    rate = float(faint[~inwin].mean()) if (~inwin).any() else 0.0
    k, n = int(faint[inwin].sum()), int(inwin.sum())
    p = float(sum(math.comb(n, j) * rate ** j * (1 - rate) ** (n - j) for j in range(k, n + 1))) if k else 1.0
    out = {"points": len(pts), "set aside in inner eclipses": int(inside.sum()), "nights": len(nights), "scatter": round(scatter, 4),
           "faint nights outside the windows": int(faint[~inwin].sum()), "share outside": round(rate, 4), "windows": per,
           "faint in the windows": k, "nights in the windows": n, "p": round(p, 4), "verdict": "seen" if k and p < P else "not seen"}
    (here / "third_ground.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    ephemeris() if sys.argv[1:2] == ["ephemeris"] else look()
