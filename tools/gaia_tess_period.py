"""What periods do the dips TESS saw leave open, with the fade Gaia saw and every normal measurement of all the surveys?

    python tools/gaia_tess_period.py [SOURCE_ID ...]      data/analysis/gaia_overlap/fades/tess_periods.json, from tess.json

Every period from LEAST to MOST days is asked: does each dip in TESS, and Gaia's fade, fall in one eclipse, and did nothing see the star normal in the middle
of one? Eclipses of one kind only: an orbit with two unlike ones shows as its own period, or not at all if they are unevenly spaced. The dips are real
eclipses or a neighbour's whatever the period; a single period left is a period found, many left are so many to choose from.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from gaia_fades_confidence import measured
from gaia_fades_period import HERE
from gaia_tess import BIN, curve

LEAST, MOST = 0.5, 2000.0       # days
ALIKE = 0.5                     # a dip counts if it is this share of the deepest one or more
OWN = 0.5                       # of the light in TESS's pixel, or the dips may well be a neighbour's
CORE, AGAINST = 0.25, 0.3       # of the eclipse's length from its middle; of the measurements there that may be normal
TRIES = 7
SAME = 0.004                    # two periods nearer than this share of each other are one


def eclipses(watched):
    """[(middle, depth, length in days)] of the dips that are in both light curves, the pieces of one joined."""
    some = sorted((d["mjd"], d["depth"], d["hours"] * BIN, d["beside a gap"]) for w in watched for d in w["dips"] if d["in both"])
    out = []
    for at, depth, long, gap in some:
        if out and at - out[-1][0] < 0.5 * (long + out[-1][2]) + 0.15:
            a, deep, was, g = out[-1]
            start, end = min(a - was / 2, at - long / 2), max(a + was / 2, at + long / 2)
            out[-1] = ((start + end) / 2, max(deep, depth), end - start, g or gap)
        else:
            out.append((at, depth, long, gap))
    most = max((x[1] for x in out if not x[3]), default=0)
    return [x for x in out if x[1] >= ALIKE * most and not x[3]]


def left(dips, fade, series):
    """[(period, normal measurements in mid-eclipse, all there)] of the periods that nothing rules out, the least contradicted of each few that are alike."""
    at, long = np.array([x[0] for x in dips]), max(np.median([x[2] for x in dips]), 2 * BIN)
    events, close = np.r_[at, np.mean(fade["mjd"])], np.r_[np.full(len(at), max(0.25 * long, 0.05)), 0.5 * long + 0.05]
    first, span = events[0], max(np.ptp(events), 1)
    spins = np.arange(1 / MOST, 1 / LEAST, 0.02 * long / max(span, 4000))
    good = np.ones(len(spins), bool)
    for e, c in zip(events[1:], close[1:]):
        turn = (e - first) * spins
        good &= np.abs(turn - np.round(turn)) / spins < c + close[0]
    spins = spins[good]
    turns = np.round((events - first) * spins[:, None])
    edge = np.r_[0, np.flatnonzero((np.diff(turns, axis=0) != 0).any(1)) + 1, len(spins)] if len(spins) else [0]
    out = []
    for a, z in zip(edge[:-1], edge[1:]):                      # one arrangement of the dips in turns, at a few of the periods that give it
        best = None
        for k in np.unique(np.linspace(a, z - 1, TRIES).astype(int)):
            spin, start, normal, many = spins[k], np.average(events - turns[a] / spins[k], weights=close ** -2), 0, 0
            for t, off, deep in series:
                turn = (t - start) * spin
                core = np.abs(turn - np.round(turn)) / spin < CORE * long / 2
                many += int(core.sum())
                normal += int((core & (off < 0.4 * deep)).sum())
            if best is None or normal / max(many, 1) < best[1] / max(best[2], 1):
                best = 1 / spin, normal, many
        if best[1] < 2 or best[1] <= AGAINST * best[2]:
            out.append(best)
    kept = []
    for p in sorted(out, key=lambda x: (x[1] / max(x[2], 1), -x[2])):
        if all(abs(p[0] / q[0] - 1) > SAME for q in kept):
            kept.append(p)
    return sorted(kept, reverse=True)


def one(job):
    x, fade, v = job
    star, dips = x["source_id"], eclipses(v["watched"])
    if not dips or v["own light"] < OWN:
        return star, None
    deep = float(np.median([d[1] for d in dips]))
    series = [(t, off - np.median(off), fade["depth"]) for t, off in measured(x, float(np.mean(fade["mjd"]))).values()
              if len(t) >= 20 and 1.4826 * np.median(np.abs(off - np.median(off))) < fade["depth"] / 4]
    for path in sorted((HERE / "tess").glob(f"*{int(v['TESS number']):016d}*")):
        t, _, flat = curve("", path)
        hour = np.floor(t / BIN)
        at, start = np.unique(hour, return_index=True)
        m = np.array([np.median(s) for s in np.split(flat, start[1:])])
        series.append(((at + 0.5) * BIN, m, deep))
    found = left(dips, fade, series)
    return star, {"dips": [[round(float(y), 3) for y in d[:3]] for d in dips], "fade": fade["depth"], "own light": v["own light"], "periods left": [[round(p, 5), n, m] for p, n, m in found]}


def main(names):
    kept = {n: json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("tess", "periods")}
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    jobs = [(stars[s], kept["periods"][s]["fade"], v) for s, v in kept["tess"].items() if s in kept["periods"] and (not names or s in names) and any(d["in both"] for w in v["watched"] for d in w["dips"])]
    with ProcessPoolExecutor(8) as pool:
        out = {}
        for n, (s, v) in enumerate(pool.map(one, jobs), 1):
            if v:
                out[s] = v
            print(f"{n} of {len(jobs)} stars", flush=True)
    if not names:
        (HERE / "tess_periods.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for s, v in sorted(out.items(), key=lambda x: len(x[1]["periods left"])):
        p = v["periods left"]
        print(f"{s}: {len(v['dips'])} dips of {np.median([d[1] for d in v['dips']]):.3f} (Gaia {v['fade']:.3f}); {len(p)} periods left" + (": " + ", ".join(f"{a:.4f} ({n} of {m} normal)" for a, n, m in p[:8]) if p else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
