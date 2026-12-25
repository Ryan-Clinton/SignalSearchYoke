"""The short fades that no other search could time: a period from every fade at once, Gaia's and those ASAS-SN and ZTF saw.

    python tools/gaia_fades_events.py [WORKERS]      data/analysis/gaia_overlap/fades/events.json

`gaia_fades_period.py` times a star from one fade, and `gaia_fades_dips.py` looks for dips at any phase up to 40 days. Here every fade of a star
must fall in one of two eclipses of one orbit of 1.5 to 1,500 days (`gaia_rare.py`), for eclipses of up to a day and of up to 12 days.
A contradiction is a measurement inside an eclipse that rules out half the depth of the star's shallowest fade: a noisy night rules out nothing.
A fade is disputed, never discarded, if another measurement within SAME_TIME days of it shows under half its depth: ASAS-SN's single faint nights are
sometimes its own faults, but a fade may also be short, or of one colour. The search is made with the disputed fades and, if that finds nothing,
without them, and says which. One more may be left out where there are LEAVE or more. A period is believed if it has fewer than one contradiction for every BETTER fades, and if none of
MADE_UP sets of as many fades, put at random on nights when the star was normal at the same times of year and given the same freedom, does as well.
Only measurements already kept are used.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

from gaia_fades_period import HERE, OUT, kept_by
from gaia_rare import apart, events, fits, scattered, seen

LONGEST = (1.3, 12.0)           # days an eclipse may last
LEAST = 4                       # fades, apart from each other
LEAVE = 5
MADE_UP = 200
BETTER = 3
SAME_TIME = 0.01                # days, 14 minutes: the length of a visit, so that a fade of half an hour is not disputed for being short
RULES = 4                       # raised when what follows from the same measurements changes: results of older rules are set aside
WORKERS = 10


def least(one, normal, longest, spare=True):
    """(contradictions, period, the fade left out or None, other periods as good) of the best period, or None if none fits. `spare`: one fade may be left out."""
    clear = normal[np.abs(normal[:, None] - one).min(1) > 0.35]
    best = [(bad, p, None) for bad, p in apart(fits(one, clear, longest), 3)]
    if spare and len(one) >= LEAVE and (not best or best[0][0]):
        for k in range(len(one)):
            best += [(bad, p, round(float(one[k]), 2)) for bad, p in apart(fits(np.delete(one, k), clear, longest), 1)]
    if not best:
        return None
    bad, period, gone = min(best, key=lambda x: (x[0], x[2] is not None))
    return bad, period, gone, [round(p, 2) for b, p, _ in best if b <= bad and p != period][:5]


def timed(fades, normal, longest, seed=0, number=MADE_UP):
    """What one length of eclipse gives: the best period, its contradictions, the fade left out, and how many made-up sets were tried before one did as well."""
    one = events(fades)
    if len(one) < LEAST:
        return None
    got = least(one, normal, longest)
    if not got:
        return {"found": False}
    bad, period, gone, others = got
    out = {"period": round(period, 4), "contradictions": bad, "fades": len(one) - (gone is not None), "left out": gone, "others": others, "made-up sets worse": 0, "found": False}
    if bad * BETTER >= out["fades"]:
        return out
    for k in range(number):
        made = scattered(one, normal, True, np.random.default_rng(seed + k))
        if made is None:
            return {**out, "untested": True}                       # measured too seldom to make such sets
        other = least(made, normal, longest, spare=gone is not None)
        if other and other[0] <= bad:
            return out
        out["made-up sets worse"] = k + 1
    return {**out, "found": True}


def disputed(fades, deep, t, off, error):
    """Which fades another measurement of the same moment does not show."""
    return np.array([bool(((np.abs(t - f) < SAME_TIME) & (off + 2 * error < d / 2)).any()) for f, d in zip(fades, deep)], dtype=bool)


def telling(fades, deep, t, off, error):
    """The times of the measurements good enough to say that the star was not faded: by 2 errors, under half its shallowest fade."""
    return t[off + 2 * error < deep.min() / 2] if len(fades) else t


def one(x):
    fades, deep, _, every = seen(x["source_id"], where=(x["ra"], x["dec"]))
    doubt = disputed(fades, deep, *every)
    out = {"fades": [[round(float(a), 2), round(float(b), 2)] for a, b in zip(fades, deep)], "disputed": [round(float(a), 2) for a in fades[doubt]]}
    for keep in (slice(None), ~doubt) if doubt.any() else (slice(None),):
        some, down = fades[keep], deep[keep]
        normal = telling(some, down, *every)
        for longest in LONGEST:
            out[f"up to {longest} days"] = timed(some, normal, longest) if len(some) else None
        out["without the disputed"] = not isinstance(keep, slice)
        if any(v and v["found"] for v in out.values() if isinstance(v, dict)):
            break
    return x["source_id"], {**out, "found": any(v and v["found"] for v in out.values() if isinstance(v, dict))}


def main():
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    dips = json.loads((HERE / "dips.json").read_text(encoding="utf-8"))
    path = HERE / "events.json"
    done = kept_by(path, RULES)
    left = [stars[s] for s, v in dips.items() if not v["found"] and s not in done and s in stars and (OUT / "ground" / f"{s}.csv").exists()]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else WORKERS) as work:
        jobs = {work.submit(one, x): x["source_id"] for x in left}
        for n, job in enumerate(as_completed(jobs), 1):
            star = jobs[job]
            try:
                done[star] = job.result()[1]
            except (Exception, SystemExit) as e:               # a star its survey has no good measurement of; said, and the rest go on
                print(f"  {star}: {type(e).__name__} {e}"[:160], flush=True)
                continue
            path.write_text(json.dumps(done, indent=1), encoding="utf-8")
            if n % 10 == 0 or n == len(jobs):
                print(f"{n} of {len(jobs)} stars, {sum(v['found'] for v in done.values())} of {len(done)} with a period", flush=True)
    path.write_text(json.dumps(done, indent=1), encoding="utf-8")       # written even when no star was left to ask, for the steps after


if __name__ == "__main__":
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")          # for the workers, one thread each
    main()
