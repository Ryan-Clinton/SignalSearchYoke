"""An eclipse by the third star of 1866912508511597056? Dips in TESS's light that its inner pair does not explain (S7).

    .venv-gaia\\Scripts\\python tools/gaia_third_eclipse.py      data/analysis/gaia_overlap/north/third_eclipse.json
    .venv-gaia\\Scripts\\python tools/gaia_third_eclipse.py STAR INNER     HERE/third_eclipse_STAR.json: another star by the same rules, INNER its
                                                                   pair's period (23 December 2026, for the south's 5609723138263632256, whose
                                                                   eclipse times contradict its edge-on outer orbit, INNER Gaia's 4.3094 days)

Its eclipse times contradict Gaia's 858-day outer orbit, which is nearly edge-on (gaia-everyone.md); an edge-on outer orbit may show the third
star passing in front of the pair. The test, fixed before the light is looked at for it (22 December 2026):

- **Dips** as `gaia_pairs_periods.dips` finds them (hourly medians, 2 hours or more over 5 times the scatter and 0.02 mag).
- **The inner pair's.** A dip within 0.03 of a turn of the inner eclipses (TESS's first dip, at the inner period 3.2932 days, phase 0, and the
  phase most dips other than those at 0 share) is the pair's.
- **Verdict.** Any other dip lasting 2 hours or more is a **candidate**, listed with its date, depth and length, and with where it falls in Gaia's
  outer orbit (phase from its time of periastron); none is **not seen**, which does not rule an eclipse out, since TESS watched only some weeks of each
  858 days.
"""
import json
import sys

import numpy as np

import gaia_north
from gaia_orbit import EPOCH
from gaia_pairs_periods import dips
from gaia_triples import light

HERE = gaia_north.HERE
STAR = "1866912508511597056"
INNER = 3.2932
NEAR = 0.03
GAIA_MJD = EPOCH         # J2017.5, from which DR4 counts t_periastron (2016.0 here until 23 December 2026; no outer phase it gave was used)


def main(argv):
    global STAR, INNER
    name = "third_eclipse.json"
    if argv:
        STAR, INNER, name = argv[0], float(argv[1]), f"third_eclipse_{argv[0]}.json"
    from gaia_ground import ask
    picked = {x["source_id"]: x for x in json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"]}
    orbit = ask(f"SELECT period, t_periastron, eccentricity FROM gaiadr4.nss_two_body_orbit WHERE source_id={STAR} AND solution_type='Orbital'")[0]
    sectors = light(picked[STAR])
    times = dips(sectors)
    t = np.concatenate([q[1] for q in sectors])
    m = np.concatenate([q[2] - np.median(q[2]) for q in sectors])
    phase = ((np.array(times) - times[0]) / INNER) % 1
    at0 = np.minimum(phase, 1 - phase) <= NEAR
    second = float(np.median(phase[~at0])) if np.any(~at0) else None
    out = {"inner period": INNER, "sectors": [q[0] for q in sectors], "days watched": round(len(np.unique(np.floor(t))), 0), "dips": len(times),
           "second eclipse at": second, "outer orbit": orbit, "candidates": []}
    for when, p, zero in zip(times, phase, at0):
        if zero or (second is not None and abs(p - second) <= NEAR):
            continue
        inside = np.abs(t - when) < 0.25
        outer = ((when - GAIA_MJD - float(orbit["t_periastron"])) / float(orbit["period"])) % 1
        out["candidates"].append({"mjd": round(when, 3), "inner phase": round(float(p), 3), "depth": round(float(np.max(m[inside])), 3),
                                  "outer phase": round(float(outer), 3)})
    out["verdict"] = "candidate" if out["candidates"] else "not seen"
    (HERE / name).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
