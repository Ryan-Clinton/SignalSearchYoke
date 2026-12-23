"""An eclipse by or of the third star of 5609723138263632256 at its past conjunctions, in ASAS-SN's light (S9; the south's triple).

    .venv-gaia\\Scripts\\python tools/gaia_third_ground.py ephemeris     south/third_ground_ephemeris.json  (SSY_SKY=south; TESS's dips)
    python tools/gaia_third_ground.py look                               south/third_ground.json            (asassnV3 and pandas; ASAS-SN)
    .venv-gaia\\Scripts\\python tools/gaia_third_ground.py windows       third_ground_windows.json          (the screen's sharp triples)
    python tools/gaia_third_ground.py all                                third_ground_all.json              (asassnV3 and pandas; ASAS-SN)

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

**windows** and **all**, the same for the 16 triples of both skies that `gaia_third_reach.py screen` found within 2 errors of a possible eclipse with
DR4's inclination measured to under 1° (third_reach_screen.json), fixed 23 December 2026 before ASAS-SN's light of any of them was read for it:

- **The windows** (`windows`, from DR4's orbit as `gaia_third_reach.reckon` dates the conjunctions): every conjunction from MJD 57000 to 61390, 3 of
  its errors either side, the error from the period's, the periastron's and the argument's errors as there.
- **The light**: as in `look`, but no inner eclipses set aside: they fall evenly in time, so they only raise the share of faint nights, which the
  comparison takes in.
- **Faint** as in `look`.
- **Verdict, per star**: **seen** if its windows hold a faint night and the binomial p (as in `look`) is under 0.01 / 16; **not seen** otherwise,
  with the nights the windows hold; a star ASAS-SN has fewer than 50 nights of is **not read**. One seen is a lead to look at, the shape of the
  faint nights against an inner eclipse first.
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


SHARP = 1.0
TRIALS = 16
FEWEST = 50


def windows():
    import gaia_ground
    import gaia_third_reach as reach
    screen = json.loads((HERE.parent / "third_reach_screen.json").read_text(encoding="utf-8"))
    stars = [w for v in screen.values() for w in v["within"] if w["error"] < SHARP]
    out = {}
    for w in stars:
        o = {k: float(v) for k, v in gaia_ground.ask(f"SELECT {reach.ORBIT} FROM gaiadr4.nss_two_body_orbit WHERE source_id={w['star']} "
                                                      f"AND solution_type='Orbital'")[0].items()}
        x = reach.reckon(w["star"], o, w["inner period"])
        e = o["eccentricity"]
        wins = []
        for c in (90, 270):
            ph = x[f"conjunction at {c}"]["phase"]
            nu = math.radians(c - o["arg_periastron"])
            rate = (1 - e * e) ** 1.5 / (1 + e * math.cos(nu)) ** 2 / (2 * math.pi) * o["period"]
            first = 57936.375 + o["t_periastron"]
            for k in range(math.floor((57000 - first) / o["period"]) - 1, math.ceil((61390 - first) / o["period"]) + 1):
                t = first + (k + ph) * o["period"]
                err = math.sqrt(o["t_periastron_error"] ** 2 + ((k + ph) * o["period_error"]) ** 2 + (rate * math.radians(o["arg_periastron_error"])) ** 2)
                if 57000 <= t <= 61390:
                    wins.append([round(t, 1), round(err, 1)])
        out[w["star"]] = {"G": w["G"], "inner period": w["inner period"], "outer period": w["outer period"], "windows": sorted(wins)}
    (HERE.parent / "third_ground_windows.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(len(out), "stars;", sum(len(v["windows"]) for v in out.values()), "windows")


def nightly(star):
    """(nights, each night's median off the usual) from ASAS-SN, or None with fewer than FEWEST nights."""
    import pandas as pd
    from asassnV3 import Client
    path = HERE.parent / "ground" / f"{star}.csv"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        got = Client().star_lc(f"gaia:{star}")
        got = getattr(got, "data", got)
        (got.to_pandas() if hasattr(got, "to_pandas") else got).to_csv(path, index=False)
    d = pd.read_csv(path)
    d = d[(d.quality == 0) & (d.flux > 0)]
    parts = [pd.DataFrame({"mjd": x.bjd - 2400000.5, "off": -2.5 * np.log10(x.flux / x.flux.median())})
             for _, x in d.groupby(["camera", "field", "band"]) if len(x) >= LEAST]
    if not parts:
        return None
    pts = pd.concat(parts)
    g = pts.groupby(np.floor(pts.mjd)).off
    nights = pd.DataFrame({"off": g.median(), "n": g.size()})
    nights = nights[nights.n >= 2]
    return nights if len(nights) >= FEWEST else None


def events(nights):
    """Faint nights within 3 days of each other are one event: a fade over several nights is one finding, not several."""
    out, last = [], None
    for day in sorted(nights):
        if last is None or day - last > 3:
            out.append(day)
        last = day
    return out


def inside(k, n, share):
    """The chance that k or more of n faint events fall in windows holding `share` of the nights observed, given that n happened: conditional on the
    events, so a star with none outside is not given a chance of zero (23 Dec 2026: before, the rate outside was put in, and none outside gave 0)."""
    return tail(k, n, share)


def tail(k, n, rate):
    """The binomial chance of k or more in n at the given rate: 1 less the chance of fewer, by logarithms (n up to thousands)."""
    if not k:
        return 1.0
    if rate <= 0:
        return 0.0
    if rate >= 1:
        return 1.0
    less = sum(math.exp(math.lgamma(n + 1) - math.lgamma(j + 1) - math.lgamma(n - j + 1) + j * math.log(rate) + (n - j) * math.log1p(-rate))
               for j in range(k))
    return max(0.0, 1.0 - less)


def every():
    wins = json.loads((HERE.parent / "third_ground_windows.json").read_text(encoding="utf-8"))
    out = {}
    for star, v in wins.items():
        try:
            nights = nightly(star)
        except Exception as e:                  # noqa: BLE001 (a star ASAS-SN will not give is said, not dropped)
            out[star] = {"verdict": "not read", "note": str(e)[:80]}
            continue
        if nights is None:
            out[star] = {"verdict": "not read", "note": f"fewer than {FEWEST} nights"}
            continue
        scatter = 1.4826 * float(np.median(np.abs(nights.off - nights.off.median())))
        faint = (nights.off >= DEEP) & (nights.off > TIMES * scatter)
        inwin = np.zeros(len(nights), bool)
        for t, e in v["windows"]:
            inwin |= (nights.index >= t - WIDE * e) & (nights.index <= t + WIDE * e)
        rate = float(faint[~inwin].mean()) if (~inwin).any() else 0.0
        k, n = int(faint[inwin].sum()), int(inwin.sum())
        found = events(nights.index[faint])
        hit = [d for d in found if any(abs(nights.index[inwin] - d) <= 1.5)]
        p = inside(len(hit), len(found), n / len(nights))
        out[star] = {"nights": len(nights), "scatter": round(scatter, 4), "nights in the windows": n, "faint in the windows": k,
                     "faint in the windows, nights": [[int(a), round(float(b), 3)] for a, b in nights.off[inwin & faint].items()],
                     "faint outside": int(faint[~inwin].sum()), "share outside": round(rate, 4),
                     "faint events": len(found), "of them in the windows": len(hit), "share of nights in the windows": round(n / len(nights), 4), "p": round(p, 5),
                     "verdict": "seen" if hit and p < P / TRIALS else "not seen"}
        print(star, json.dumps(out[star]), flush=True)
    tally = {x: sum(v["verdict"] == x for v in out.values()) for x in ("seen", "not seen", "not read")}
    (HERE.parent / "third_ground_all.json").write_text(json.dumps({"tally": tally, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(tally))


if __name__ == "__main__":
    {"ephemeris": ephemeris, "windows": windows, "all": every}.get(sys.argv[1] if len(sys.argv) > 1 else "", look)()
