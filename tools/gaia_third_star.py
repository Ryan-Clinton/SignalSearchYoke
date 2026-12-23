"""1861222084858776576: was its one fade of 2016 the third star's eclipse, and does it come again at the outer orbit's other turns? (publishing.md, order 5)

    python tools/gaia_third_star.py      data/analysis/gaia_overlap/fades/third_star.json

The star is an eclipsing pair (6.5346855 days, Prša and others 2022; 3.267 days here, its two eclipses alike) in a triple (HD 334191, Tokovinin's
catalogue). Gaia DR4 fitted the system an orbit from its wobble and velocities together (AstroSpectroSB1): 603.82 +- 0.22 days, eccentricity 0.47,
2.8 degrees from edge-on. Its fade, faint in ASAS-SN on MJD 57607.50 and in Gaia from 57608.29 to 57608.55, normal on 57604.53 and by 57610.50,
fell 0.59 +- 0.22 days from that orbit's crossing at 270 degrees (`gaia_fades_orbits.py`). A third star in an orbit so near edge-on can pass in
front of the pair, or behind it, once a turn each. If it made the 2016 fade, the light should fall again at the same point of other turns.

The test, fixed before any measurement near the other turns was read (23 December 2026):

- **Where to look.** Each turn's crossing counted from the fade (2016's crossing, Gaia's dates, + n turns of 603.82 days), as `against` does,
  its error n times the period's error (0.22 days a turn). The window: the span 2016's fade was seen faint, from ASAS-SN's 57607.50 to Gaia's
  57608.55, moved by n turns, and widened by the turn's error either side.
- **The measurements:** every survey `gaia_fades_confidence.measured` reads (Gaia, ASAS-SN by the visit, ZTF), as magnitudes from the star's usual;
  2016's own fade left out. TESS is not part of the test: its faint stretch of 24 to 26 July 2021 was seen before this was written.
- **Faint:** 0.08 mag or more below the usual (deeper than the pair's own eclipses, 0.06); **normal:** under 0.03; between is neither.
- **A turn's verdict:** *faint* with 2 or more faint measurements in its window, or 1 in each of two surveys; *normal* with 2 or more normal ones
  and none faint, in a window no wider than 2 days; *not seen* otherwise (no measurements, too few, or the window too wide to say).
- **Verdict:** *borne out* if one or more other turns are faint and none normal; *against* if one or more are normal and none faint; *mixed* if
  both; *not tested* if neither. Against does not end it: a third star grazing the pair (2.8 degrees from edge-on at about 1 au is about 10 solar
  radii off centre) may cover it at one turn and miss it at another as the orbits turn.

Also given, not tested: the other crossing (90 degrees), and both crossings' next dates.
"""
import json

import numpy as np

from gaia_fades_confidence import measured
from gaia_fades_period import HERE
from gaia_orbit import crossing

STAR = "1861222084858776576"
SEEN = (57607.50, 57608.55)                # 2016's fade seen faint, MJD: ASAS-SN's first, Gaia's last
FAINT, NORMAL, WIDEST = 0.08, 0.03, 2.0
TODAY = 61397


def main():
    rows = json.loads((HERE / "orbit_rows.json").read_text(encoding="utf-8"))["rows"]
    row = next(r for r in rows if r["source_id"] == STAR and r["solution_type"] == "AstroSpectroSB1")
    period, error = float(row["period"]), float(row["period_error"])
    rest = [float(row[n]) for n in ("t_periastron", "eccentricity", "arg_periastron")]
    fade = float(np.mean(SEEN))
    at = {d: float(crossing(period, *rest, d, fade)) for d in (270, 90)}
    x = {"source_id": STAR, "ra": float(row["ra"]), "dec": float(row["dec"])}
    series = measured(x, fade)
    for name in list(series):                                         # 2016's fade left out whole, not only within 0.3 days of its middle
        t, off = series[name]
        k = (t < SEEN[0] - 0.5) | (t > SEEN[1] + 0.5)
        series[name] = t[k], off[k]
    series = {name: s for name, s in series.items() if len(s[0])}       # a survey with nothing left says nothing (a crash fix, the test unchanged)
    first = min(float(t.min()) for t, _ in series.values())
    last = max(float(t.max()) for t, _ in series.values())
    turns = []
    for n in range(int(np.floor((first - fade) / period)) - 1, int(np.ceil((last - fade) / period)) + 2):
        if n == 0:
            continue
        spread = abs(n) * error
        lo, hi = SEEN[0] + n * period - spread, SEEN[1] + n * period + spread
        got = {}
        for name, (t, off) in series.items():
            k = (t >= lo) & (t <= hi)
            if k.any():
                got[name] = [[round(float(a), 3), round(float(b), 3)] for a, b in zip(t[k], off[k])]
        faint = {name: sum(b >= FAINT for _, b in v) for name, v in got.items()}
        normal = sum(b < NORMAL for v in got.values() for _, b in v)
        if sum(faint.values()) >= 2 or sum(f > 0 for f in faint.values()) >= 2:
            word = "faint"
        elif normal >= 2 and not sum(faint.values()) and hi - lo <= WIDEST:
            word = "normal"
        else:
            word = "not seen"
        turns.append({"turn": n, "window": [round(lo, 2), round(hi, 2)], "verdict": word, "faint": faint, "normal": normal, "measurements": got})
    words = [t["verdict"] for t in turns]
    verdict = ("mixed" if "faint" in words and "normal" in words else "borne out" if "faint" in words else "against" if "normal" in words else "not tested")
    ahead = {}                                                       # 270 degrees counted from the fade itself, 90 from Gaia's crossing; error k turns of the period's
    for d, when in ((270, fade), (90, at[90])):
        n = int(np.ceil((TODAY - when) / period))
        ahead[str(d)] = [[round(when + k * period, 2), round(k * error, 2)] for k in range(n, n + 2)]
    out = {"star": STAR, "orbit": {k: row[k] for k in ("solution_type", "period", "period_error", "eccentricity", "arg_periastron", "inclination", "t_periastron")},
           "fade_seen": SEEN, "crossings_2016": at, "turns": turns, "verdict": verdict, "next_crossings_mjd_and_error": ahead}
    (HERE / "third_star.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(verdict, [(t["turn"], t["verdict"], t["faint"], t["normal"]) for t in turns])


if __name__ == "__main__":
    main()
