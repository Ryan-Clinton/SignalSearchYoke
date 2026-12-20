"""The short fades that no other search could time: a period from every fade at once, Gaia's and those ASAS-SN and ZTF saw.

    python tools/gaia_fades_events.py      data/analysis/gaia_overlap/fades/events.json

`gaia_fades_period.py` times a star from one fade, and `gaia_fades_dips.py` looks for dips at any phase up to 40 days. Here every fade of a star
must fall in one of two eclipses of one orbit of 1.5 to 1,500 days (`gaia_rare.py`), for eclipses of up to a day and of up to 12 days.
A contradiction is a measurement inside an eclipse that rules out half the depth of the star's shallowest fade: a noisy night rules out nothing. As many fades are then put at random on nights when the star was normal, at the same
times of year, and a period is believed if the real fades leave far fewer contradictions than any of those. One fade may be left out, where
there are LEAVE or more, since a survey's single faint nights are sometimes its own faults. Only measurements already kept are used.
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from gaia_fades_period import HERE, OUT
from gaia_rare import apart, events, fits, made_up, seen

LONGEST = (1.3, 12.0)           # days an eclipse may last
LEAST = 4                       # fades, apart from each other
LEAVE = 6
MADE_UP = 20
BETTER = 3                      # times fewer contradictions than the best of the made-up ones
MARGIN = 3                      # contradictions added first, so that none against a chance of one or two is not enough
WORKERS = 10


def believed(bad, fewest, fades):
    """Whether so few contradictions mean a period. They must be few beside the fades,
    and, where any made-up fades fit a period at all, few beside theirs."""
    return bool(bad * BETTER < fades and (fewest is None or (bad + MARGIN) * BETTER < fewest))


def timed(fades, normal, longest, seed=0):
    """What one length of eclipse gives: the best period, its contradictions, the fewest by chance, and the fade left out, if any."""
    one = events(fades)
    if len(one) < LEAST:
        return None
    clear = normal[np.abs(normal[:, None] - one).min(1) > 0.35]
    best = [(bad, p, None) for bad, p in apart(fits(one, clear, longest), 3)]
    if len(one) >= LEAVE and (not best or best[0][0]):
        for k in range(len(one)):
            best += [(bad, p, round(float(one[k]), 2)) for bad, p in apart(fits(np.delete(one, k), clear, longest), 1)]
    if not best:
        return {"found": False}
    bad, period, left = min(best, key=lambda x: (x[0], x[2] is not None))
    used = one if left is None else one[np.abs(one - left) > 0.02]
    chance = [x for x in (made_up((used, clear, longest, True, seed + k)) for k in range(MADE_UP)) if x is not None]
    fewest = min(chance, default=None)
    return {"period": round(period, 4), "contradictions": bad, "fewest by chance": fewest, "fades": len(used), "left out": left, "others": [round(p, 2) for b, p, _ in best if b <= bad][1:6],
            "found": believed(bad, fewest, len(used))}


def telling(fades, deep, t, off, error):
    """The times of the measurements good enough to say that the star was not faded: by 2 errors, under half its shallowest fade."""
    return t[off + 2 * error < deep.min() / 2] if len(fades) else t


def one(x):
    fades, deep, _, every = seen(x["source_id"], where=(x["ra"], x["dec"]))
    normal = telling(fades, deep, *every)
    out = {"fades": [[round(float(a), 2), round(float(b), 2)] for a, b in zip(fades, deep)]}
    for longest in LONGEST:
        out[f"up to {longest} days"] = timed(fades, normal, longest) if len(fades) else None
    return x["source_id"], {**out, "found": any(v and v["found"] for v in out.values() if isinstance(v, dict))}


def main():
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    dips = json.loads((HERE / "dips.json").read_text(encoding="utf-8"))
    path = HERE / "events.json"
    done = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    for v in done.values():                                        # judged again, should the rule have changed
        tried = [x for x in v.values() if isinstance(x, dict) and "period" in x]
        for x in tried:
            x["found"] = believed(x["contradictions"], x["fewest by chance"], x["fades"])
        v["found"] = any(x["found"] for x in tried)
    path.write_text(json.dumps(done, indent=1), encoding="utf-8")
    left = [stars[s] for s, v in dips.items() if not v["found"] and s not in done and s in stars and (OUT / "ground" / f"{s}.csv").exists()]
    with ProcessPoolExecutor(WORKERS) as work:
        jobs = [(x["source_id"], work.submit(one, x)) for x in left]
        for n, (star, job) in enumerate(jobs, 1):
            try:
                done[star] = job.result()[1]
            except (Exception, SystemExit) as e:               # a star its survey has no good measurement of; said, and the rest go on
                print(f"  {star}: {type(e).__name__} {e}"[:160], flush=True)
                continue
            path.write_text(json.dumps(done, indent=1), encoding="utf-8")
            if n % 10 == 0 or n == len(jobs):
                print(f"{n} of {len(jobs)} stars, {sum(v['found'] for v in done.values())} of {len(done)} with a period", flush=True)


if __name__ == "__main__":
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")          # for the workers, one thread each
    main()
