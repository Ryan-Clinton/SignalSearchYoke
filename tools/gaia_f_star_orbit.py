"""6109325588241559296's light against the place round its Gaia DR4 orbit: does the swing repeat with the orbit? (S25)

    python tools/gaia_f_star_orbit.py      data/analysis/gaia_overlap/south/f_star_orbit.json

Gaia DR4 fits the star's light centre as an orbit of 1,555.5 days (publish/drafts/f-star-swing/gaia_orbit.json, read with the note's own
fstar_note.EPOCH). The note's yearly medians showed no plain repeat of 2020's fading one period on, looked at after the orbit was found and
not tested (f-star-swing 1.1). The test, fixed 28 December 2026 before the light is laid on the orbit:

- **The light:** ASAS-SN's good measurements (`gaia_eclipse.measurements`, each camera, field and band on its own usual).
- **The orbits:** the place round the orbit, (t - periastron) / period, and the turn it is in. ASAS-SN's light covers the turn from
  periastron MJD 58,459 whole and the next from 60,015 to now; only these two are used.
- **The measure:** 20 equal bins of place; in each, the median of each turn's measurements, the bin kept where each turn has 10 or more.
  Spearman's rho between the two turns' medians over the kept bins.
- **The chance:** the second turn's kept bins shifted round by every other number of bins, the same rho each time; p is (1 + shifts with
  rho as high or higher) over (1 + shifts).
- **The control:** the same for the 8 like neighbours of `f_star_control.json` (the S9 test), whose light did not swing.
- **Corrected 28 December 2026, after the first run:** the code took the first whole turn ASAS-SN covers, and its V cameras reach back
  to 2014, so it compared the turns from MJD 56,904 and 58,459, not the two the rule names. It now takes those two; the first run's
  record is kept as `f_star_orbit_first.json`. Nothing else changed.
- **Verdict.** **Repeats with the orbit** if the star's rho is over 0 at p 0.05 or less and at most one neighbour does so; **the field's**
  if half the neighbours or more do so; **no repeat shown** otherwise; **not settled** with fewer than 8 kept bins.
"""
import json

import numpy as np
from scipy.stats import spearmanr

from fstar_note import EPOCH
from gaia_eclipse import measurements
from gaia_ground import OUT

HERE = OUT / "south"
STAR = "6109325588241559296"
ORBIT = OUT.parent.parent.parent / "publish" / "drafts" / "f-star-swing" / "gaia_orbit.json"
BINS, LEAST, SURE, FEWEST = 20, 10, 0.05, 8


def orbit():
    o = json.loads(ORBIT.read_text(encoding="utf-8"))["orbits"]
    row = o[0] if isinstance(o, list) else o
    return float(row["period"]), EPOCH + float(row["t_periastron"])


def turns(star, period, peri):
    """Each kept bin's median in the first and the second whole turn ASAS-SN covers."""
    t, off = measurements(int(star))
    place = (t - peri) / period
    turn, frac = np.floor(place), place % 1
    first = 0                                   # the turn from periastron MJD 58,459, as the rule names it (corrected 28 Dec 2026)
    k = np.floor(frac * BINS).astype(int)
    a, b = [], []
    for i in range(BINS):
        x, y = off[(turn == first) & (k == i)], off[(turn == first + 1) & (k == i)]
        if len(x) >= LEAST and len(y) >= LEAST:
            a.append(float(np.median(x)))
            b.append(float(np.median(y)))
    return int(first), a, b


def repeat(a, b):
    if len(a) < FEWEST:
        return {"kept bins": len(a), "rho": None, "p": None}
    rho = float(spearmanr(a, b)[0])
    shifted = [float(spearmanr(a, np.roll(b, s))[0]) for s in range(1, len(b))]
    p = (1 + sum(r >= rho for r in shifted)) / (1 + len(shifted))
    return {"kept bins": len(a), "rho": rho, "p": p, "first turn": a, "second turn": b}


def main():
    period, peri = orbit()
    first, a, b = turns(STAR, period, peri)
    own = repeat(a, b)
    print(STAR, json.dumps({k: v for k, v in own.items() if "turn" not in k}), flush=True)
    controls = list(json.loads((HERE / "f_star_control.json").read_text(encoding="utf-8"))["control"])
    others = {}
    for s in controls:
        try:
            others[s] = repeat(*turns(s, period, peri)[1:])
        except Exception as err:                # noqa: BLE001 (a star ASAS-SN will not give is said, not dropped)
            print(s, "not read:", str(err)[:80], flush=True)
            continue
        print(s, json.dumps({k: v for k, v in others[s].items() if "turn" not in k}), flush=True)
    hit = [s for s, r in others.items() if r["rho"] is not None and r["rho"] > 0 and r["p"] <= SURE]
    used = [s for s, r in others.items() if r["rho"] is not None]
    if own["rho"] is None:
        verdict = "not settled"
    elif used and len(hit) >= len(used) / 2:
        verdict = "the field's"
    elif own["rho"] > 0 and own["p"] <= SURE and len(hit) <= 1:
        verdict = "repeats with the orbit"
    else:
        verdict = "no repeat shown"
    out = {"period": period, "periastron": peri, "first turn from": peri + first * period, "star": own, "control": others,
           "control repeating": hit, "control used": len(used), "verdict": verdict}
    (HERE / "f_star_orbit.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(verdict, flush=True)


if __name__ == "__main__":
    main()
