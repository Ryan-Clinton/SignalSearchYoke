"""Which of the short unexplained fades (docs/gaia-fades.md) are eclipses that come round: the period, or none found.

    python tools/gaia_fades_period.py [STARS]     data/analysis/gaia_overlap/fades/periods.json

Gaia gives the moment of one fade. A period is right if the other measurements, Gaia's, ASAS-SN's and ZTF's, are faint whenever it
says so, and it is wrong if they are not. Every period from a quarter of a day to 200 days is tried, and the best is
held against the best that the same nights give with their magnitudes shuffled. Needs requirements.txt, scipy,
astropy, pyarrow and asassnV3. ASAS-SN is asked for one star at a time, and for 500 a day at most:
once it gives no more, the stars it was not asked for are left for the next run.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np

from gaia_eclipse import measurements
from gaia_ground import OUT, UsedUp
from gaia_overlap import GAIA_MJD
from gaia_rare import ztf

SHORTEST, LONGEST = 0.25, 200.0
HALVES = (0.04, 0.1)            # days either side of mid-fade that are held to be in it
VISIT = 0.03                    # days: measurements that close are one
SHUFFLES = 3
BETTER = 1.5                    # times the best that chance gives
LEAST, SHARE = 4, 0.7           # nights in the fade besides the one it is timed from, and the share of its visits that must be faint
FAINT = 0.3                     # of the depth
LASTS = 1.0                     # days, as gaia_fades.py has it
WORKERS = 8
BLOCK = 2000
HERE = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap" / "fades"


def visits(t, off):
    k = np.argsort(t)
    t, off = t[k], off[k]
    groups = np.split(np.arange(len(t)), np.flatnonzero(np.diff(t) > VISIT) + 1)
    return np.array([t[g].mean() for g in groups]), np.array([np.median(off[g]) for g in groups])


def search(series, middle, depth, seed=3):
    """series: [(times, magnitudes from the usual)], one a survey. The best period with what speaks for it."""
    t, off, weight, which = [], [], [], []
    for n, (a, b) in enumerate(series):
        if len(a) < 20:
            continue
        a, b = visits(a, b)
        b = b - np.median(b)
        keep = np.abs(a - middle) > 0.6 * max(HALVES) + SHORTEST / 2            # the fade it is timed from says nothing of the period
        a, b = a[keep], np.clip(b[keep], -depth, 1.5 * depth)
        t.append(a)
        off.append(b)
        weight.append(np.full(len(a), 1 / max(1.4826 * np.median(np.abs(b)), 0.005) ** 2))
        which.append(np.full(len(a), n))
    if not t:
        return {"visits": 0}
    t, off, weight, which = (np.concatenate(x) for x in (t, off, weight, which))
    chance = np.random.default_rng(seed)
    columns = [off]
    for _ in range(SHUFFLES):
        mixed = off.copy()
        for n in np.unique(which):
            k = np.flatnonzero(which == n)
            mixed[k] = mixed[chance.permutation(k)]
        columns.append(mixed)
    down = (np.stack(columns, 1) * weight[:, None]).astype(np.float32)
    spins = np.arange(1 / LONGEST, 1 / SHORTEST, min(HALVES) / (2 * np.ptp(np.r_[t, middle])))
    since, w = t - middle, weight.astype(np.float32)
    short = since.astype(np.float32)             # good to 0.002 of a turn, and twice as fast
    best, luck = (0.0, None, None), 0.0
    for i in range(0, len(spins), BLOCK):
        f = spins[i:i + BLOCK, None].astype(np.float32)
        turn = short * f
        away = np.abs(turn - np.round(turn)) / f
        for half in HALVES:
            # a period so short that the window is a third of it says nothing
            inside = ((away < half) & (f < 1 / (6 * half))).astype(np.float32)
            got = np.maximum(inside @ down, 0) ** 2 / np.maximum(inside @ w, 1)[:, None]
            j = int(np.argmax(got[:, 0]))
            if got[j, 0] > best[0]:
                best = (float(got[j, 0]), float(spins[i + j]), half)
            luck = max(luck, float(got[:, 1:].max()))
    out = {"visits": len(t), "score": round(best[0], 1), "best by chance": round(luck, 1)}
    if best[1] is None:
        return {**out, "found": False}
    # sharpened, then asked whether the fade is there each time
    fine = best[1] + np.linspace(-1, 1, 201) * (spins[1] - spins[0])
    turn = since * fine[:, None]
    inside = np.abs(turn - np.round(turn)) / fine[:, None] < best[2]
    score = np.maximum(inside @ (off * weight), 0) ** 2 / np.maximum(inside @ weight, 1)
    f = float(np.median(fine[score >= score.max() * (1 - 1e-6)]))
    turn = since * f
    core = np.abs(turn - np.round(turn)) / f < best[2] / 2
    nights, share = len(np.unique(np.floor(t[core]))), float((off[core] > FAINT * depth).mean()) if core.any() else 0.0
    return {**out, "period": round(1 / f, 6), "half width": best[2], "nights in it": nights, "share of them faint": round(share, 2),
            "found": bool(best[0] > BETTER * luck and nights >= LEAST and share >= SHARE)}


def gaia(star):
    import pyarrow.parquet as pq

    from gaia_curves import BAD_DAYS, MIN_CCDS
    got = pq.read_table(HERE / "curves" / f"{star}.parquet")
    day, g, ccds = (got[c].to_numpy(zero_copy_only=False).astype(float) for c in ("g_obs_time", "g_mag", "g_n_obs"))
    k = np.isfinite(day + g) & (ccds >= MIN_CCDS) & ~((day >= BAD_DAYS[0]) & (day <= BAD_DAYS[1]))
    return day[k] + GAIA_MJD, g[k] - np.median(g[k])


def main(most=None):
    stars = [x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"] if x["longest"] <= LASTS and any(f["confirmed"] for f in x["fades"])][:most]
    path = HERE / "periods.json"
    done = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    stars = [x for x in stars if x["source_id"] not in done]

    full = []

    def asked(call, star, name):
        if name == "ASAS-SN" and full and not (OUT / "ground" / f"{star}.csv").exists():
            return None
        try:
            return call()[:2]
        except UsedUp as e:
            full.append(star)
            print(f"  {e}", flush=True)
            return None
        except (Exception, SystemExit) as e:                    # a survey that does not have the star; the others are used, and it is said
            print(f"  {star}: {name}: {type(e).__name__} {e}"[:160], flush=True)
            return np.empty(0), np.empty(0)
    with ThreadPoolExecutor(1) as one, ThreadPoolExecutor(3) as three, ProcessPoolExecutor(WORKERS) as work:
        near = [one.submit(asked, lambda s=x["source_id"]: measurements(int(s)), x["source_id"], "ASAS-SN") for x in stars]
        far = [three.submit(asked, lambda x=x: ztf(x["source_id"], at=(x["ra"], x["dec"])), x["source_id"], "ZTF") for x in stars]

        def both(x, a, z):
            fade = max((f for f in x["fades"] if f["confirmed"]), key=lambda f: f["depth"])
            series = [gaia(x["source_id"]), a.result(), z.result()]
            if series[1] is None:
                return x, None
            got = work.submit(search, series, float(np.mean(fade["mjd"])), fade["depth"]).result()
            return x, {**got, "fade": fade, "had": [len(s[0]) for s in series]}
        with ThreadPoolExecutor(WORKERS) as wait:
            for n, (x, got) in enumerate(wait.map(both, stars, near, far), 1):
                if got:
                    done[x["source_id"]] = got
                if n % 10 == 0 or n == len(stars):
                    path.write_text(json.dumps(done, indent=1), encoding="utf-8")
                    print(f"{n} of {len(stars)} stars, {sum(v.get('found', False) for v in done.values())} with a period", flush=True)
    if full:
        raise SystemExit(f"{len(done)} stars are searched; {sum(x['source_id'] not in done for x in stars)} wait for ASAS-SN's next day")


if __name__ == "__main__":
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")          # for the workers, one thread each
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
