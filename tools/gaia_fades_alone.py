"""The short fades no other search explains, in Gaia's light curve alone: too shallow for ASAS-SN and ZTF, but Gaia caught several.

    python tools/gaia_fades_alone.py      data/analysis/gaia_overlap/fades/alone.json

A box dip of 4, 8 or 16% of the period at any phase, 0.2 to 60 days, for stars with LEAST faint points or more. The share of the scatter it explains
is held against the same measurements shuffled, SHUFFLES times over: Gaia has only about 100 points a star, and a few faint ones always fit some period.
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from gaia_fades_period import HERE
from gaia_rare import gaia

LEAST = 5
FAINT = 0.04                    # mag
SLOWEST, FASTEST = 1 / 60, 5.0  # turns a day
WIDTHS = (2, 4, 8)              # of BINS
BINS = 50
STEP = 0.02                     # turns over the whole span, from one frequency to the next
SHUFFLES = 6
BETTER = 0.1                    # of the scatter, above the best shuffled copy
WORKERS = 10


def best(t, y, turns):
    """(share of the scatter explained, frequency, depth) of the best box."""
    n, y, top = len(t), y - y.mean(), (0.0, 0.0, 0.0)
    whole = (y * y).sum()
    for some in np.array_split(turns, max(1, len(turns) // 4000)):
        rows = np.arange(len(some))[:, None] * BINS
        place = (rows + ((t * some[:, None]) % 1 * BINS).astype(int)).ravel()
        total = np.bincount(place, np.tile(y, len(some)), len(some) * BINS).reshape(-1, BINS)
        many = np.bincount(place, minlength=len(some) * BINS).reshape(-1, BINS)
        total, many = (np.pad(np.cumsum(np.c_[x, x], 1), ((0, 0), (1, 0))) for x in (total, many))
        for width in WIDTHS:
            a, q = (x[:, width:width + BINS] - x[:, :BINS] for x in (total, many))
            share = np.where((q >= 3) & (q < n) & (a > 0), a * a * n / np.maximum(q * (n - q), 1), 0) / whole
            i = np.unravel_index(share.argmax(), share.shape)
            if share[i] > top[0]:
                top = float(share[i]), float(some[i[0]]), float(a[i] * n / (q[i] * (n - q[i])))
    return top


def searched(t, y, seed=0):
    turns = np.arange(SLOWEST, FASTEST, STEP / np.ptp(t))
    share, turn, depth = best(t, y, turns)
    r = np.random.default_rng(seed)
    luck = max(best(t, r.permutation(y), turns)[0] for _ in range(SHUFFLES))
    return {"points": len(t), "faint": int((y > FAINT).sum()), "period": round(1 / turn, 5), "share": round(share, 3), "by chance": round(luck, 3), "depth": round(depth, 3), "found": bool(share > luck + BETTER)}


def one(star):
    t, y, _ = gaia(star)
    return star, searched(t, y) if (y > FAINT).sum() >= LEAST else None


def left():
    """The stars searched that none of the other four ways explains."""
    kept = {n: json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("periods", "dips", "events", "orbits")}
    return [s for s, v in kept["periods"].items() if not (v.get("found") or (v.get("days") or {}).get("found") or any(kept[n].get(s, {}).get("found") for n in ("dips", "events"))
                                                         or any(o["lined up"] for o in kept["orbits"].get(s, {}).get("orbits", [])))]


def main():
    stars, out = left(), {}
    with ProcessPoolExecutor(WORKERS) as work:
        for n, (star, got) in enumerate(work.map(one, stars), 1):
            if got:
                out[star] = got
                (HERE / "alone.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
                print(f"  {star}: {got}", flush=True)
            if n % 10 == 0 or n == len(stars):
                print(f"{n} of {len(stars)} stars, {len(out)} with enough faint points, {sum(v['found'] for v in out.values())} with a period", flush=True)


if __name__ == "__main__":
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")          # for the workers, one thread each
    main()
