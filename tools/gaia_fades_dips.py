"""Dips that come round at any phase, in the stars whose fade `gaia_fades_period.py` could not time.

    python tools/gaia_fades_dips.py        data/analysis/gaia_overlap/fades/dips.json

That search is timed from the middle of one fade in Gaia. A close pair whose eclipses take up a good part of its orbit, or whose fade Gaia caught
at an edge, fails it. Here ASAS-SN's and ZTF's measurements are each folded at every period from a quarter of a day to 40 days, and the box that
explains most of the scatter is held against the same measurements shuffled. Periods of a day and its fractions are left out: the nights
themselves make those. Only measurements already kept are used. Needs what `gaia_fades_period.py` needs.
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from gaia_eclipse import measurements
from gaia_fades_period import HERE, OUT, visits
from gaia_rare import ztf

SHORTEST, LONGEST = 0.25, 40.0
BINS = 60
WIDE = (2, 4, 7)                # bins a dip takes up
STEP = 0.05                     # of a turn, over all the years, from one period to the next: at the ends a dip is out of place by half of that at most
FINE = 41                       # periods tried again about the best
DAY = 0.005                     # turns a day from a whole number that are left out
ENOUGH = 150                    # visits
SHUFFLES = 2
BETTER = 2.5                    # times what the shuffled measurements give
SAME = 5e-4                     # of the period, for two surveys to agree
RATIOS = (1, 2, 3, 1 / 2, 1 / 3, 3 / 2, 2 / 3)
WORKERS = 10
BLOCK = 12                      # periods at a time; more do not fit the processor's own memory, and take three times as long


def box(t, off):
    """[period, share of the scatter it explains, depth, part of the orbit] of the best dip."""
    t, off, step = t - t.mean(), off - off.mean(), STEP / np.ptp(t)
    spins = np.arange(1 / LONGEST, 1 / SHORTEST, step)
    best = tried(t, off, spins[(np.abs(spins - np.round(spins)) > DAY) | (spins < 0.5)])
    if not best[0]:
        return [0.0, 0.0, 0.0, 0.0]
    best = max(best, tried(t, off, best[1] + np.linspace(-step, step, FINE)))
    return [round(1 / best[1], 6), round(best[0] / float(off @ off), 3), round(best[2], 3), round(best[3], 3)]


def tried(t, off, spins):
    """(scatter explained, turns a day, depth, part of the orbit) of the best dip at any of these."""
    best, n = (0.0, 0.0, 0.0, 0.0), len(t)
    for a in range(0, len(spins), BLOCK):
        some = spins[a:a + BLOCK]
        at = ((np.outer(some, t) % 1 * BINS).astype(np.int64).clip(0, BINS - 1) + BINS * np.arange(len(some))[:, None]).ravel()
        total = np.bincount(at, np.tile(off, len(some)), BINS * len(some)).reshape(-1, BINS)
        count = np.bincount(at, minlength=BINS * len(some)).reshape(-1, BINS)
        total, count = (np.cumsum(np.concatenate([np.zeros((len(some), 1)), x, x], 1), 1) for x in (total, count))
        for k in WIDE:
            s, c = (x[:, k:k + BINS] - x[:, :BINS] for x in (total, count))
            won = np.where((s > 0) & (c >= 5) & (c < n), s ** 2 * n / np.maximum(c * (n - c), 1), 0)
            i, j = np.unravel_index(int(won.argmax()), won.shape)
            if won[i, j] > best[0]:
                best = (float(won[i, j]), float(some[i]), float(s[i, j] * n / (c[i, j] * (n - c[i, j]))), k / BINS)
    return best


def judged(series, seed=5):
    """{survey: what it says} and whether a period is found, and in both."""
    out, chance = {}, np.random.default_rng(seed)
    for name, (t, off) in series.items():
        if len(t) < ENOUGH:
            continue
        off = np.clip(off - np.median(off), -0.4, 0.6)
        period, share, depth, part = box(t, off)
        luck = max(box(t, chance.permutation(off))[1] for _ in range(SHUFFLES))
        out[name] = {"visits": len(t), "period": period, "share": share, "by chance": luck, "depth": depth, "part of the orbit": part, "found": share > BETTER * luck}
    good = [x["period"] for x in out.values() if x["found"]]
    return {**out, "found": bool(good), "both": len(good) == 2 and any(abs(good[0] * r / good[1] - 1) < SAME for r in RATIOS)}


def one(x):
    star, series = x["source_id"], {}
    for name, call in (("ASAS-SN", lambda: measurements(int(star))[:2]), ("ZTF", lambda: ztf(star, at=(x["ra"], x["dec"]))[:2])):
        if name == "ASAS-SN" and not (OUT / "ground" / f"{star}.csv").exists():
            continue
        try:
            series[name] = visits(*call())
        except (Exception, SystemExit):                        # a survey that does not have the star, as gaia_fades_period.py has said
            pass
    return star, judged(series)


def main():
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    periods = json.loads((HERE / "periods.json").read_text(encoding="utf-8"))
    path = HERE / "dips.json"
    done = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    left = [stars[s] for s, v in periods.items() if not v.get("found") and not v.get("days", {}).get("found") and s not in done and s in stars]
    with ProcessPoolExecutor(WORKERS) as work:
        for n, (star, got) in enumerate(work.map(one, left), 1):
            done[star] = got
            path.write_text(json.dumps(done, indent=1), encoding="utf-8")
            if n % 5 == 0 or n == len(left):
                print(f"{n} of {len(left)} stars, {sum(v['found'] for v in done.values())} of {len(done)} with a period, {sum(v['both'] for v in done.values())} in both surveys", flush=True)


if __name__ == "__main__":
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")          # for the workers, one thread each
    main()
