"""The short fades explained only weakly (one survey, Gaia's orbit, possible): is the period they were given borne out by the ground's eclipses? (S10)

    python tools/gaia_s10_timing.py [WORKERS]           data/analysis/gaia_overlap/fades/s10_timing.json
    python tools/gaia_s10_timing.py scaled [WORKERS]    s10_timing_scaled.json: the period's range from chi-squared within the least's reduced
                                                        chi-squared (least over measurements less 3) of the least, not 1

`gaia_fades_confidence.py` asked whether each survey is fainter at the foretold eclipses than at periods taken at random. This times them: it fits the
period and the eclipses' phase to every measurement of Gaia, ASAS-SN and ZTF together, the fade itself left out (`measured`), and asks whether the
period it was given survives. The test, fixed before it is run on any star (22 December 2026):

- **The stars:** every one of level "one survey", "orbit" or "possible" in confidence.json with a period.
- **The eclipse:** a V, its half-length the star's "half width" there, its depth fitted (least squares) for each trial; timed from the fade's middle.
- **The fit:** sum of squares over each survey's robust scatter (1.4826 times its median absolute deviation), over a shift of the eclipse within
  ± its half-length by a twentieth of it, and periods either side of the one given as far as moves the eclipse 4 half-lengths over the measurements'
  span, in 200 steps; the shift taken at its best for each period. The period's range: within 1 of the least.
- **Verdict.** *Not testable*: no half width in confidence.json (found when the run first started, before any star was fitted). *Too few*: under 5 measurements in the eclipse's inner half at the best fit. *Not seen*: the best depth under 3 times its error.
  *Not sound*: the best shift or period at the edge of its grid. *Agrees*: the range holds the period given. *Period differs*: it does not, the best
  period then given. Agreement is a fit, not a new survey: the period was chosen with these surveys in it, so "agrees" lifts nothing by itself, and
  "differs" or "not seen" is the news.

*Scaled, fixed 22 December 2026 after the first run, before the second:* the first run's range took chi-squared within 1 of its least, which is right
only where the scatter is the measurements' error; it is not (the least is many times the measurements' count), so 31 of 70 came out "period differs"
by a grid step or two. `scaled` widens the range by the reduced chi-squared, as a fit whose errors are scaled to its scatter does; all else the same.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from gaia_fades_confidence import WEAKER, measured
from gaia_fades_period import HERE

FEWEST = 5
SURE = 3
STEPS = 200


def v(t, middle, period, half):
    d = (t - middle + period / 2) % period - period / 2
    return np.clip(1 - np.abs(d) / half, 0, None)


def one(job):
    x, fade_middle, period, half, scaled = job
    series = measured(x, fade_middle)
    if not series:
        return x["source_id"], {"verdict": "too few", "why": "no survey"}
    t = np.concatenate([s[0] for s in series.values()])
    m = np.concatenate([s[1] - np.median(s[1]) for s in series.values()])
    w = np.concatenate([np.full(len(s[1]), 1 / max(1.4826 * np.median(np.abs(s[1] - np.median(s[1]))), 0.005) ** 2) for s in series.values()])
    turns = max(np.ptp(np.r_[t, fade_middle]) / period, 1)
    reach = 4 * half / turns
    periods = period + np.linspace(-reach, reach, STEPS + 1)
    shifts = np.arange(-half, half + 1e-9, half / 20)
    best = []
    for p in periods:
        row = []
        for s in shifts:
            shape = v(t, fade_middle + s, p, half)
            a = np.sum(w * shape * shape)
            depth = np.sum(w * shape * m) / a if a > 0 else 0.0
            row.append((float(np.sum(w * (m - depth * shape) ** 2)), s, depth, 1 / np.sqrt(a) if a > 0 else np.inf))
        best.append(min(row))
    chi = np.array([b[0] for b in best])
    i = int(np.argmin(chi))
    _, shift, depth, error = best[i]
    inner = int(np.sum(v(t, fade_middle + shift, periods[i], half) > 0.5))
    inside = periods[chi <= chi[i] + (chi[i] / max(len(t) - 3, 1) if scaled else 1)]
    out = {"period given": period, "half width": half, "surveys": {n: len(s[0]) for n, s in series.items()}, "best period": float(periods[i]),
           "range": [float(inside.min()), float(inside.max())], "shift, days": float(shift), "depth": round(float(depth), 3), "its error": round(float(error), 3),
           "in the inner half": inner}
    if inner < FEWEST:
        verdict = "too few"
    elif depth < SURE * error:
        verdict = "not seen"
    elif i in (0, STEPS) or abs(shift) >= half - 1e-9:
        verdict = "not sound"
    elif inside.min() <= period <= inside.max():
        verdict = "agrees"
    else:
        verdict = "period differs"
    return x["source_id"], {**out, "verdict": verdict}


def main(workers, scaled=False):
    confidence = json.loads((HERE / "confidence.json").read_text(encoding="utf-8"))
    confidence = confidence.get("stars", confidence)
    periods = json.loads((HERE / "periods.json").read_text(encoding="utf-8"))
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    asked = {s: c for s, c in confidence.items() if isinstance(c, dict) and c.get("level") in WEAKER and c.get("period") and s in periods and s in stars}
    jobs = [(stars[s], float(np.mean(periods[s]["fade"]["mjd"])), float(c["period"]), float(c["half width"]), scaled) for s, c in asked.items() if c.get("half width")]
    out = {s: {"level": c["level"], "verdict": "not testable", "why": "no half width in confidence.json"} for s, c in asked.items() if not c.get("half width")}
    print(len(jobs), "stars,", len(out), "without a half width", flush=True)
    with ProcessPoolExecutor(workers) as work:
        for s, got in work.map(one, jobs):
            out[s] = {"level": confidence[s]["level"], **got}
            print(s, out[s]["level"], got["verdict"], got.get("best period"), flush=True)
    tally = {}
    for g in out.values():
        tally.setdefault(g["level"], {}).setdefault(g["verdict"], 0)
        tally[g["level"]][g["verdict"]] += 1
    (HERE / ("s10_timing_scaled.json" if scaled else "s10_timing.json")).write_text(json.dumps({"tally": tally, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(tally))


if __name__ == "__main__":
    scaled = sys.argv[1:2] == ["scaled"]
    rest = sys.argv[1 + scaled:]
    main(int(rest[0]) if rest else 4, scaled)
