"""Does taking each channel's trend across the session out of the looks remove the control alarms that a changing
band shape causes, and what does it cost a real ON-only signal?

On KIC 8462852 blocks 39, 54 and 108 the band's level rises through the session by different amounts at different
channels (12-17% at some, 4-6% overall). The flat band seed's detector (an ON/OFF band-power ratio) then scores
10-36 on wrong choices of ON looks and 4.5-9 on the true cadence. Scaling each look as a whole changes nothing
(the uneven part is what is left). This compares, on the clean development blocks:

  raw       the looks as the research engine gives them;
  linear    each channel's time-averaged level fitted linearly against the looks' start times (in true order,
            which only the adapter knows), the fitted trend (smoothed over SMOOTH_CH channels) taken out of every
            sample of each look, after planting, as an adapter would before making the views;
  quadratic the same with a quadratic trend.

For each: the detector's best score on the true cadence and on the four controls; the threshold from the even
control runs (common's rule: floor(RATE x runs) may go over) and how many odd runs go over it; and for each
planted flat band (the seed's signal.py, one a strength a block) whether it is found (a score over the threshold
in its band, none there on the plain looks), as the engine counts it.

    python tools/gain_trend_study.py [N_BLOCKS] [OUT_JSON]
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import research_adapter as ad  # noqa: E402
import research_domain as dom  # noqa: E402

STRENGTHS = (4.8, 19.0, 75.0, 300.0)
RATE = 0.1
SMOOTH_CH = 256
VARIANTS = {"raw": 0, "linear": 1, "quadratic": 2}
SEEDS = ROOT / "tools" / "research_seeds" / "flat_band"


def _module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


DET = _module(SEEDS / "detector.py", "fb_detector")
SIG = _module(SEEDS / "signal.py", "fb_signal")


def detrend(arrays, tstarts_by_look, degree=1):
    """Each channel's polynomial trend (degree 1 or 2) across the six looks, by each look's own start time, fitted
    to the time-averaged levels, smoothed over SMOOTH_CH channels, and taken out (the mean level kept)."""
    t = np.asarray(tstarts_by_look, dtype=np.float64)
    t = (t - t.mean()) / (t.std() or 1.0)
    cols = np.array([a.astype(np.float64).mean(axis=0) for a in arrays])          # (6, n_f)
    basis = np.vstack([t ** p for p in range(1, degree + 1)]).T                     # (6, degree)
    basis = basis - basis.mean(axis=0)
    coef, *_ = np.linalg.lstsq(basis, cols - cols.mean(axis=0), rcond=None)          # (degree, n_f)
    k = np.ones(SMOOTH_CH) / SMOOTH_CH
    coef = np.array([np.convolve(c, k, mode="same") for c in coef])
    trend = basis @ coef                                                             # (6, n_f)
    return [(a - trend[j][None, :]).astype(np.float32) for j, a in enumerate(arrays)]


def best_in(dets, lo, hi):
    return max((d["score"] for d in dets if lo <= d["frequency_mhz"] <= hi), default=None)


def threshold(scores, rate):
    allowed = int(math.floor(rate * len(scores) + 1e-9))
    s = sorted((x if x is not None else -math.inf for x in scores), reverse=True)
    return s[allowed] if allowed < len(s) else -math.inf


def one_block(block, k):
    st = ad.load(block)
    plain = ad.arrays(st)
    t_look = [h["tstart"] for h in st["heads"]]
    keys = [None] + ad.controls(st)
    out = {}
    for name in VARIANTS:
        deg = VARIANTS[name]
        fix = (lambda a, deg=deg: detrend(a, t_look, deg)) if deg else (lambda a: a)
        base = fix(plain)
        plain_dets = DET.detect(ad.view(st, base, None))
        scores = [max((d["score"] for d in DET.detect(ad.view(st, base, key))), default=None) for key in keys]
        out[name] = {"truth": scores[0], "controls": scores[1:], "trials": []}
        for i, s in enumerate(STRENGTHS):
            arrs = [a.copy() for a in plain]
            said = SIG.plant(ad.view(st, arrs, None), np.random.default_rng(1000 * k + i), s)
            items = ad.truth(said)
            dets = DET.detect(ad.view(st, fix(arrs), None))
            out[name]["trials"].append({"strength": s, "items": [
                {"detector": best_in(dets, it["lo"], it["hi"]), "plain": best_in(plain_dets, it["lo"], it["hi"])}
                for it in items]})
    return out


def summary(rows, name):
    even = [r[name]["controls"][i] for r in rows for i in (0, 2)]
    odd = [r[name]["controls"][i] for r in rows for i in (1, 3)]
    thr = threshold(even, RATE)
    shares = {}
    for j, s in enumerate(STRENGTHS):
        items = [it for r in rows for it in r[name]["trials"][j]["items"]]
        found = sum(1 for it in items if it["detector"] is not None and it["detector"] > thr
                    and not (it["plain"] is not None and it["plain"] > thr))
        shares[str(s)] = round(found / len(items), 3) if items else None
    return {"threshold": thr, "odd_runs_over": sum(1 for x in odd if x is not None and x > thr), "odd_runs": len(odd),
            "truth_over": sum(1 for r in rows if r[name]["truth"] is not None and r[name]["truth"] > thr),
            "found_share": shares}


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    out_path = Path(sys.argv[2] if len(sys.argv) > 2 else ROOT / "data" / "gain_trend_study.json")
    blocks = dom.blocks("clean")[:n]
    rows = []
    for k, b in enumerate(blocks):
        r = one_block(b, k)
        r["block"] = Path(b).name
        rows.append(r)
        print(r["block"], {nm: (round(r[nm]["truth"], 2), [round(x, 1) for x in r[nm]["controls"]]) for nm in VARIANTS},
              flush=True)
        out_path.write_text(json.dumps({"blocks": rows}, indent=1), encoding="utf-8")
    res = {"blocks": rows, "first_10": {nm: summary(rows[:10], nm) for nm in VARIANTS},
           "next_20": {nm: summary(rows[10:], nm) for nm in VARIANTS},
           "all": {nm: summary(rows, nm) for nm in VARIANTS}}
    out_path.write_text(json.dumps(res, indent=1), encoding="utf-8")
    for part in ("first_10", "next_20", "all"):
        for nm in VARIANTS:
            print(part, nm, res[part][nm])


if __name__ == "__main__":
    main()
