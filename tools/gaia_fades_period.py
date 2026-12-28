"""Which of the short unexplained fades (docs/gaia-fades.md) are eclipses that come round: the period, or none found.

    python tools/gaia_fades_period.py [STARS]     data/analysis/gaia_overlap/fades/periods.json
    python tools/gaia_fades_period.py single      periods_single.json, for the fades Gaia measured once that another survey saw at the same moment (single.json),
                                                  each timed from the deepest fade seen so

Gaia gives the moment of one fade. A period is right if the other measurements, Gaia's, ASAS-SN's and ZTF's, are faint whenever it
says so, and it is wrong if they are not. Every period from a quarter of a day to 200 days is tried for eclipses of hours,
and from 20 to 2,000 days for those of days, which the search of hours passes by. The best is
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

HOURS = (0.25, 200.0, (0.04, 0.1))      # shortest and longest period, and the days either side of mid-fade that are held to be in it
DAYS = (20.0, 2000.0, (0.7, 2.5))
ROUNDS = 2                      # other eclipses that must have been seen, for a period of the long search
VISIT = 0.03                    # days: measurements that close are one
SHUFFLES = 3
BETTER = 1.5                    # times the best that chance gives
LEAST, SHARE = 4, 0.7           # nights seen faint in the fade besides the one it is timed from, and the share of the visits in its middle half that must be
FAINT = 0.3                     # of the depth
LASTS = 1.0                     # days, as gaia_fades.py has it
WORKERS = 8
RULES = 3                       # raised when the same measurements would give another answer
BLOCK = 2000
HERE = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap" / "fades"


def kept_by(path, rules):
    """The results kept in `path`, if the same rules made them. Those of other rules are put aside under their own name, and the search starts again."""
    note = path.with_name("rules.json")
    made = json.loads(note.read_text(encoding="utf-8")) if note.exists() else {}
    if path.exists() and made.get(path.stem) != rules:
        path.replace(path.with_name(f"{path.stem}-rules-{made.get(path.stem, 'unknown')}.json"))
    if made.get(path.stem) != rules:
        note.write_text(json.dumps({**made, path.stem: rules}, indent=1), encoding="utf-8")
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def timed_by(x):
    """The fade a star is timed from: its deepest confirmed one. Of a fade on visits days apart, with nothing known between, the deepest stretch that a second measurement confirms."""
    fade = max((f for f in x["fades"] if f["confirmed"] or f.get("seen by another survey")), key=lambda f: f["depth"])
    if x["longest"] <= LASTS:
        return fade
    held = [s for s in fade["stretches"] if s[2] > 1]
    if not held:                                # no stretch a second measurement confirms (28 Dec 2026: crashed here; no earlier run reached it)
        return fade
    first, last, _, depth = max(held, key=lambda s: s[3])
    return {**fade, "mjd": [first, last], "depth": depth}


def current(kept, x):
    """Whether a kept result still stands for star x: searched for both lengths of eclipse, from the fade ranked.json now gives it. A star
    whose fade has changed upstream (new measurements, a new ranking) is searched again: a result is kept by its rules and its fade, not by
    the star's name alone."""
    return bool(kept) and "days" in kept and same_fade(kept.get("fade"), timed_by(x)) and not kept.get("not answered")


def same_fade(a, b):
    """Whether two fades would be searched alike: the search reads only their times and depth (records keep other keys, some added later)."""
    return bool(a) and bool(b) and all(json.dumps(a.get(k)) == json.dumps(b.get(k)) for k in ("mjd", "depth"))


def visits(t, off):
    k = np.argsort(t)
    t, off = t[k], off[k]
    groups = np.split(np.arange(len(t)), np.flatnonzero(np.diff(t) > VISIT) + 1)
    return np.array([t[g].mean() for g in groups]), np.array([np.median(off[g]) for g in groups])


def search(series, middle, depth, span=HOURS, seed=3):
    """series: [(times, magnitudes from the usual)], one a survey. The best period with what speaks for it."""
    shortest, longest, halves = span
    t, off, weight, which = [], [], [], []
    for n, (a, b) in enumerate(series):
        if len(a) < 20:
            continue
        a, b = visits(a, b)
        b = b - np.median(b)
        keep = np.abs(a - middle) > (0.6 * max(halves) + shortest / 2 if span is HOURS else 3 * max(halves))            # the fade it is timed from says nothing of the period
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
    # a period wrong by a share s puts an eclipse s times its distance in days out of place, whatever the period: so the steps are shares
    step = min(halves) / np.abs(t - middle).max()
    spins = np.exp(np.arange(np.log(1 / longest), np.log(1 / shortest), step))
    since, w = t - middle, weight.astype(np.float32)
    short = since.astype(np.float32)             # good to 0.002 of a turn, and twice as fast
    best, luck = (0.0, None, None), 0.0
    for i in range(0, len(spins), BLOCK):
        f = spins[i:i + BLOCK, None].astype(np.float32)
        turn = short * f
        away = np.abs(turn - np.round(turn)) / f
        for half in halves:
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
    fine = best[1] * (1 + np.linspace(-1, 1, 201) * step)
    turn = since * fine[:, None]
    inside = np.abs(turn - np.round(turn)) / fine[:, None] < best[2]
    score = np.maximum(inside @ (off * weight), 0) ** 2 / np.maximum(inside @ weight, 1)
    f = float(np.median(fine[score >= score.max() * (1 - 1e-6)]))
    turn = since * f
    away = np.abs(turn - np.round(turn)) / f
    core, down = away < best[2] / 2, (away < best[2]) & (off > FAINT * depth)
    rounds, nights = len(np.unique(np.round(turn[down]))), len(np.unique(np.floor(t[down])))
    share = float((off[core] > FAINT * depth).mean()) if core.any() else 0.0
    return {**out, "period": round(1 / f, 6), "half width": best[2], "nights seen faint in it": nights, "other eclipses": rounds, "share of them faint": round(share, 2),
            "found": bool(best[0] > BETTER * luck and nights >= LEAST and share >= SHARE and (span is HOURS or rounds >= ROUNDS))}


def tdb(mjd):
    """Gaia's times are in TCB; TDB, which TESS's and the ground's are in, runs slower by L_B (IAU 2006): about 20 seconds by 2017."""
    return mjd - 1.550519768e-8 * (np.asarray(mjd) + 2400000.5 - 2443144.5003725)


def gaia(star):
    import pyarrow.parquet as pq

    from gaia_curves import BAD_DAYS, MIN_CCDS
    got = pq.read_table(HERE / "curves" / f"{star}.parquet")
    day, g, ccds = (got[c].to_numpy(zero_copy_only=False).astype(float) for c in ("g_obs_time", "g_mag", "g_n_obs"))
    k = np.isfinite(day + g) & (ccds >= MIN_CCDS) & ~((day >= BAD_DAYS[0]) & (day <= BAD_DAYS[1]))
    return tdb(day[k] + GAIA_MJD), g[k] - np.median(g[k])


def seen_once():
    """The stars of single.json whose fade another survey saw at the same moment, with that fade marked so (and none confirmed by Gaia)."""
    single = json.loads((HERE / "single.json").read_text(encoding="utf-8"))
    out = []
    for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]:
        v = single.get(x["source_id"])
        if v and v["standing"] == "seen by another survey":
            seen = {round(f["mjd"], 3) for f in v["fades"] if "seen" in (f.get("ASAS-SN"), f.get("ZTF"))}
            out.append({**x, "fades": [{**f, "seen by another survey": round(float(np.mean(f["mjd"])), 3) in seen} for f in x["fades"]]})
    return out


def main(most=None):
    if most == "single":
        stars, path = seen_once(), HERE / "periods_single.json"
    else:
        stars = [x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"] if any(f["confirmed"] for f in x["fades"])][:most]
        path = HERE / "periods.json"
    done = kept_by(path, RULES)
    stars = [x for x in stars if not current(done.get(x["source_id"]), x)]

    full, failed = [], set()

    def asked(call, star, name):
        if name == "ASAS-SN" and full and not (OUT / "ground" / f"{star}.csv").exists():
            return None
        try:
            return call()[:2]
        except UsedUp as e:
            full.append(star)
            print(f"  {e}", flush=True)
            return None
        except (Exception, SystemExit) as e:                    # no answer: the others are used, and the star is kept outstanding, asked again next run
            print(f"  {star}: {name}: {type(e).__name__} {e}"[:160], flush=True)
            failed.add((star, name))
            return np.empty(0), np.empty(0)
    with ThreadPoolExecutor(1) as one, ThreadPoolExecutor(3) as three, ProcessPoolExecutor(WORKERS) as work:
        near = [one.submit(asked, lambda s=x["source_id"]: measurements(int(s)), x["source_id"], "ASAS-SN") for x in stars]
        far = [three.submit(asked, lambda x=x: ztf(x["source_id"], at=(x["ra"], x["dec"])), x["source_id"], "ZTF") for x in stars]

        def both(x, a, z):
            fade = timed_by(x)
            series = [gaia(x["source_id"]), a.result(), z.result()]
            if series[1] is None:
                return x, None
            old = done.get(x["source_id"])
            middle = float(np.mean(fade["mjd"]))
            old = old if old and same_fade(old.get("fade"), fade) and not old.get("not answered") else None     # a search made without a survey is made again
            got = {k: v for k, v in (old or work.submit(search, series, middle, fade["depth"]).result()).items() if k != "not answered"}
            days = work.submit(search, series, middle, fade["depth"], DAYS).result()
            gone = sorted(n for s, n in failed if s == x["source_id"])
            return x, {**got, "days": days, "fade": fade, "had": [len(s[0]) for s in series], **({"not answered": gone} if gone else {})}
        with ThreadPoolExecutor(WORKERS) as wait:
            for n, (x, got) in enumerate(wait.map(both, stars, near, far), 1):
                if got:
                    done[x["source_id"]] = got
                if n % 10 == 0 or n == len(stars):
                    path.write_text(json.dumps(done, indent=1), encoding="utf-8")
                    print(f"{n} of {len(stars)} stars, {sum(v.get('found', False) for v in done.values())} with a period, {sum(v.get('days', {}).get('found', False) for v in done.values())} with a long one", flush=True)
    if full:
        raise SystemExit(f"{len(done)} stars are searched; {sum('days' not in done.get(x['source_id'], {}) for x in stars)} wait for ASAS-SN's next day")


if __name__ == "__main__":
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")          # for the workers, one thread each
    main(sys.argv[1] if sys.argv[1:] == ["single"] else int(sys.argv[1]) if len(sys.argv) > 1 else None)
