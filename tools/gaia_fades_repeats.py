"""Short fades still unexplained, of stars with an orbit in Gaia: do two or three fades already repeat at that orbit's period?

    python tools/gaia_fades_repeats.py      data/analysis/gaia_overlap/fades/repeats.json

`gaia_fades_events.py` needs four fades to find a period from nothing. Where Gaia's orbit gives the period, fewer will do. Every fade of the star, in
Gaia, ASAS-SN and ZTF, must fall in one eclipse at a period within 3 errors of Gaia's, with no measurement that rules a fade out inside it. The same
is asked of as many fades put at random on nights when the star was normal, each with the measurements beside it left out as the real ones' are. Stars whose fade is a fault in G (`gaia_fades_bands.py`) are left out.
"""
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from gaia_fades_alone import left
from gaia_fades_bands import ARTEFACT
from gaia_fades_events import telling
from gaia_fades_period import HERE
from gaia_rare import EDGE, events, groups, seen

LONGEST = (1.3, 0.06)           # an eclipse lasts no more days than the first, and no more of the orbit than the second
MADE_UP = 1000
RARE = 0.01                     # of the made-up sets may do as well
WORKERS = 8


def fewest(fades, normal, low, high, longest):
    """(contradictions, period) of the best period between the two at which every fade falls in one eclipse, or None."""
    step, found = longest / 6 * low / np.ptp(np.r_[fades, normal]), None
    for period in np.arange(low, high + step, step):
        both = groups(fades, period, longest)
        if both and len(both) == 1:
            first, lasts = both[0]
            bad = int((((normal - first + EDGE) % period) < lasts + 2 * EDGE).sum())
            if found is None or bad < found[0]:
                found = bad, float(period)
    return found


def repeats(fades, normal, period, error, seed=1):
    """What the fades (one time each) do at an orbit's period, and how many made-up sets do as well."""
    low, high, longest = period - 3 * error - 0.002 * period, period + 3 * error + 0.002 * period, min(LONGEST[0], LONGEST[1] * period)
    clear = normal[np.abs(normal[:, None] - fades).min(1) > 0.35]
    got = fewest(fades, clear, low, high, longest)
    if not got:
        return {"found": False, "fades": len(fades)}
    r, as_good = np.random.default_rng(seed), 0
    for _ in range(MADE_UP):
        made = np.sort(np.r_[fades[0], r.choice(clear, len(fades) - 1, replace=False)])
        other = fewest(made, clear[np.abs(clear[:, None] - made).min(1) > 0.35], low, high, longest)
        as_good += other is not None and other[0] <= got[0]
    return {"found": bool(got[0] == 0 and as_good <= RARE * MADE_UP), "fades": len(fades), "period": round(got[1], 3), "contradictions": got[0], "made-up sets as good": as_good, "last": round(float(fades[-1]), 2)}


def one(star, where, orbits):
    fades, deep, _, every = seen(star, where=where)
    times = events(fades)
    if len(times) < 2:
        return None
    normal = telling(fades, deep, *every)
    return [{"Gaia's": period, "its error": error, **repeats(times, normal, period, error)} for period, error in orbits]


def main():
    orbits, bands = (json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("orbits", "bands"))
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    some, out = [s for s in left() if s in orbits and bands.get(s, {}).get("verdict") != ARTEFACT], {}
    with ProcessPoolExecutor(WORKERS) as work:
        jobs = [(s, work.submit(one, s, (stars[s]["ra"], stars[s]["dec"]), [(o["period"], o["its error"]) for o in orbits[s]["orbits"]])) for s in some]
        for star, job in jobs:
            try:
                got = job.result()
            except (Exception, SystemExit) as e:               # no good ground measurement of it; said, and the rest go on
                print(f"  {star}: {type(e).__name__} {e}"[:120], flush=True)
                continue
            if got:
                out[star] = got
                print(f"  {star}: {got}", flush=True)
    (HERE / "repeats.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"{len(some)} stars with an orbit, {len(out)} with two fades or more, {sum(any(x['found'] for x in v) for v in out.values())} repeat at Gaia's period")


if __name__ == "__main__":
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")          # for the workers, one thread each
    main()
