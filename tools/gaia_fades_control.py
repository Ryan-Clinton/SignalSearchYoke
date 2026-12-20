"""How often do the searches explain a short fade by chance? Every one of them, in their order, on real stars with their measurements shuffled.

    python tools/gaia_fades_control.py [STARS] [WORKERS]      data/analysis/gaia_overlap/fades/control.json

A star keeps its own times, gaps, noise and fades, but which visit had which brightness is shuffled, each survey by itself and each visit whole. Its
deepest visit in Gaia is then taken as the fade. The searches go in turn as they did for the real stars, each only where those before found nothing: one
fade (hours, then days), dips, every fade at once, repeats at the period of the star's real orbit in Gaia, and that orbit lined up with the fade. What they find is
put to `gaia_fades_confidence.py`. So the choice among searches, periods and lengths of eclipse has the same chances here as there.
"""
import collections
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

import gaia_fades_confidence as graded
import gaia_fades_dips as dips
import gaia_fades_events as every
import gaia_fades_orbits as orbits
import gaia_fades_period as period
import gaia_fades_repeats as repeats
import gaia_rare as rare
from gaia_fades_period import HERE

STARS, WORKERS, VISIT = 200, 18, 0.5


def shuffled(t, *columns, r):
    """The columns with whole visits exchanged: a visit takes the values of another, drawn again where it has more measurements than that one."""
    if not len(t):
        return columns
    order = np.argsort(t)
    visits = np.split(order, np.flatnonzero(np.diff(t[order]) > VISIT) + 1)
    take = np.empty(len(t), int)
    for here, there in zip(visits, r.permutation(len(visits))):
        there = visits[there]
        take[here] = there if len(there) == len(here) else r.choice(there, len(here), replace=len(there) < len(here))
    return tuple(c[take] for c in columns)


def one(job):
    x, rows, seed = job
    star, r = x["source_id"], np.random.default_rng([seed, 20261220])
    asassn, g, z = rare.measurements, rare.gaia, rare.ztf

    def got(call):
        try:
            a = [np.asarray(c) for c in call()[:3]]
        except (Exception, SystemExit):                        # a survey that does not have the star
            return np.empty(0), np.empty(0), np.empty(0)
        return a[0], *shuffled(*a, r=r)
    ground, space, far = got(lambda: asassn(int(star), errors=True)), got(lambda: g(star)), got(lambda: z(star, at=(x["ra"], x["dec"])))

    def answer(data, least=0):
        def call(*_, **__):
            if len(data[0]) <= least:
                raise ValueError("not measured by it")
            return data
        return call
    kept = [(m, n, getattr(m, n)) for m in (rare, graded, dips) for n in ("measurements", "ztf", "gaia") if hasattr(m, n)]
    for m, n, _ in kept:
        setattr(m, n, {"measurements": answer(ground), "ztf": answer(far, -1 if m is rare else 0), "gaia": answer(space, -1)}[n])
    try:
        t, off = period.visits(*space[:2])
        k = int(np.argmax(off))
        middle, depth = float(t[k]), float(off[k])
        fade = {"mjd": [middle, middle], "depth": depth}
        series = [space[:2], ground[:2], far[:2]]
        found = {**period.search(series, middle, depth), "days": period.search(series, middle, depth, period.DAYS)}
        at, d, e, q = (x["ra"], x["dec"]), {}, {}, []
        turned = [orbits.against(row, middle) for row in rows]
        if not (found.get("found") or found["days"].get("found")):
            d = dips.one(x)[1]
            if not d["found"]:
                try:
                    e = every.one(x)[1]
                except (ValueError, IndexError):               # no fade is left to time it from
                    e = {}
                if not e.get("found") and turned and not any(o["lined up"] for o in turned):
                    q = repeats.one(star, at, [(o["period"], o["its error"]) for o in turned]) or []
        way, periods, *more = graded.explained(found, d, e, turned, q)
        return star, way, graded.graded(graded.measured(x, middle), middle, fade["depth"], periods, *more)["level"] if way else None
    finally:
        for m, n, f in kept:
            setattr(m, n, f)


def main(number, workers):
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    searched = list(json.loads((HERE / "periods.json").read_text(encoding="utf-8")))
    rows = collections.defaultdict(list)
    for row in json.loads((HERE / "orbit_rows.json").read_text(encoding="utf-8"))["rows"]:
        if row.get("t_periastron") and float(row.get("period") or 0) > 0:
            rows[row["source_id"]].append(row)
    some = [searched[i] for i in np.linspace(0, len(searched) - 1, number).astype(int)]
    out = {}
    with ProcessPoolExecutor(workers) as work:
        for job in as_completed([work.submit(one, (stars[s], rows[s], n)) for n, s in enumerate(some)]):
            star, way, level = job.result()
            out[star] = {"by": way, "level": level, "has an orbit": bool(rows[star])}
            (HERE / "control.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
            if len(out) % 10 == 0 or len(out) == len(some):
                print(f"{len(out)} of {len(some)} shuffled stars, {sum(v['has an orbit'] for v in out.values())} with an orbit: explained by "
                      f"{dict(collections.Counter(v['by'] for v in out.values()))}; level {dict(collections.Counter(v['level'] for v in out.values()))}", flush=True)


if __name__ == "__main__":
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")          # for the workers, one thread each
    main(*[int(a) for a in sys.argv[1:]], *(STARS, WORKERS)[len(sys.argv) - 1:])
