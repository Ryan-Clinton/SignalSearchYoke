"""Which likely triples' eclipse periods rest on one eclipse Gaia caught? And do those eclipses fall at the outer orbit's conjunctions? (S7, S9)

    .venv-gaia\\Scripts\\python tools/gaia_one_eclipse.py [WORKERS]     data/analysis/gaia_overlap/one_eclipse.json

5828427167959562752 (gaia-everyone.md) was taken for a pair eclipsing every 3.87 days with a third star on a 1,018-day orbit; its only faint Gaia passes
are two in one eclipse, which ASAS-SN sees again every 1,017 days at a conjunction of that orbit. So Gaia's eclipse period can rest on a single
eclipse, and the "outer orbit" be the eclipsing one. The test, fixed 23 December 2026 before any of these stars' Gaia passes was read for it:

- **Stars**: the likely triples of both skies (`north/outer_orbits.json` and `south/`: unlisted eclipsing pairs whose light centre has a sound orbit
  over three times the eclipses' period), 5828427167959562752 among them.
- **Passes**: Gaia DR4's epoch photometry in G (`gaia_curves.curve`), the sound ones only (`gaia_curves.sound`: 5 detectors or more, an error not
  5 times the usual unless the pass departs by as much), the days `gaia_curves.BAD_DAYS` left out.
- **Faint**: a pass 0.1 mag or more below the star's median and over 4 times its scatter (1.4826 times the median absolute deviation).
- **Per star**: **one event** if it has a faint pass and all of them lie within 3 days; **several** if not; **none** with no faint pass; **not read**
  with fewer than 20 sound passes. One event means Gaia caught no more than one eclipse deeper than 0.1 mag (said too strongly at
  first: shallower passes may still carry Gaia's eclipse period).
- **At a conjunction**, for the one-event stars: the event's middle within 3 errors of a conjunction of DR4's outer orbit (dated as
  `gaia_third_reach.reckon` dates them, with the period's, the periastron's and the argument's errors), the chance of which, were the event's time
  unrelated to the orbit, is the windows' share of the orbit (their total width over the period, at most 1). **Verdict for the group**: the count
  at a conjunction against the sum of those chances (Poisson binomial, by the exact sum); **the single eclipses favour the conjunctions** if p is
  under 0.01, so that some of the "outer orbits" are the eclipsing orbits themselves; **not shown** otherwise. 5828427167959562752 is counted, and
  the verdict given again without it, since it is what suggested the test.
"""
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import gaia_ground
import gaia_north
from gaia_curves import BAD_DAYS, GAIA_MJD, bulk_folders, curve, sound

DEEP, TIMES, SPAN, LEAST, WIDE, P = 0.1, 4.0, 3.0, 20, 3.0, 0.01
FIRST = "5828427167959562752"
ORBIT = ("period, period_error, t_periastron, t_periastron_error, eccentricity, arg_periastron, arg_periastron_error")


def faint(rows):
    rows = np.array([r for r in rows if not BAD_DAYS[0] <= r[0] <= BAD_DAYS[1]])
    if len(rows) < LEAST:
        return None
    rows = rows[sound(*rows[:, 1:4].T)]
    if len(rows) < LEAST:
        return None
    t, dim = rows[:, 0] + GAIA_MJD, rows[:, 1] - np.median(rows[:, 1])
    scatter = 1.4826 * float(np.median(np.abs(dim)))
    k = (dim >= DEEP) & (dim > TIMES * scatter)
    return {"passes": len(t), "scatter": round(scatter, 4), "faint": [[round(float(a), 3), round(float(b), 3)] for a, b in zip(t[k], dim[k])]}


def conjunctions(o, start, end):
    """[(MJD, error)] of both conjunctions from start to end."""
    e, out = o["eccentricity"], []
    for c in (90, 270):
        nu = math.radians(c - o["arg_periastron"])
        big = 2 * math.atan2(math.sqrt(1 - e) * math.sin(nu / 2), math.sqrt(1 + e) * math.cos(nu / 2))
        ph = ((big - e * math.sin(big)) / (2 * math.pi)) % 1
        rate = (1 - e * e) ** 1.5 / (1 + e * math.cos(nu)) ** 2 / (2 * math.pi) * o["period"]
        first = 57936.375 + o["t_periastron"]
        for k in range(math.floor((start - first) / o["period"]) - 1, math.ceil((end - first) / o["period"]) + 2):
            t = first + (k + ph) * o["period"]
            err = math.sqrt(o["t_periastron_error"] ** 2 + ((k + ph) * o["period_error"]) ** 2 + (rate * math.radians(o["arg_periastron_error"])) ** 2)
            out.append((t, err))
    return out


def poisson_binomial_tail(k, chances):
    """The chance of k or more successes among independent trials with these chances."""
    dist = np.zeros(len(chances) + 1)
    dist[0] = 1.0
    for c in chances:
        dist[1:] = dist[1:] * (1 - c) + dist[:-1] * c
        dist[0] *= 1 - c
    return float(dist[k:].sum())


def main(argv):
    workers = int(argv[0]) if argv else 6
    base = gaia_north.HERE.parent
    stars = {}
    for sky in ("north", "south"):
        for x in json.loads((base / sky / "outer_orbits.json").read_text(encoding="utf-8")):
            stars[str(x[0])] = {"sky": sky, "G": x[1], "eclipse period": x[2], "outer period": x[5]}
    folders = bulk_folders()
    print(len(stars), "stars", flush=True)

    def one(s):
        try:
            return s, faint(curve(int(s), folders))
        except Exception as e:                  # noqa: BLE001 (a star whose passes will not read is said, not dropped)
            return s, {"note": str(e)[:80]}
    done = {}
    with ThreadPoolExecutor(workers) as pool:
        for n, (s, got) in enumerate(pool.map(one, stars), 1):
            done[s] = got
            if n % 25 == 0:
                print(f"{n} of {len(stars)} stars", flush=True)
    rows = {}
    for s, v in stars.items():
        got = done[s]
        if got is None or "note" in (got or {}):
            v.update({"verdict": "not read", **({"note": got["note"]} if got else {})})
        else:
            v.update(got)
            times = [a for a, _ in got["faint"]]
            v["verdict"] = "none" if not times else ("one event" if max(times) - min(times) <= SPAN else "several")
        rows[s] = v
    ones = [s for s, v in rows.items() if v["verdict"] == "one event"]
    for k in range(0, len(ones), 100):
        for r in gaia_ground.ask(f"SELECT source_id, {ORBIT} FROM gaiadr4.nss_two_body_orbit WHERE solution_type='Orbital' AND source_id IN ({','.join(ones[k:k + 100])})"):
            if not all(r.values()):
                continue
            o = {kk: float(vv) for kk, vv in r.items() if kk != "source_id"}
            v = rows[r["source_id"]]
            middle = float(np.mean([a for a, _ in v["faint"]]))
            wins = conjunctions(o, middle - o["period"], middle + o["period"])
            near = min(abs(middle - t) / e for t, e in wins)
            v["event middle"] = round(middle, 3)
            v["nearest conjunction, errors"] = round(near, 2)
            v["at a conjunction"] = near <= WIDE
            v["chance"] = min(1.0, 2 * WIDE * sum(e for t, e in wins if middle - o["period"] / 2 <= t < middle + o["period"] / 2) / o["period"])

    def verdict(names):
        named = [rows[s] for s in names if "chance" in rows[s]]
        k = sum(v["at a conjunction"] for v in named)
        p = poisson_binomial_tail(k, [v["chance"] for v in named]) if named else 1.0
        return {"one-event stars with an orbit": len(named), "at a conjunction": k, "expected": round(sum(v["chance"] for v in named), 2),
                "p": round(p, 6), "verdict": "the single eclipses favour the conjunctions" if p < P else "not shown"}
    tally = {x: sum(v["verdict"] == x for v in rows.values()) for x in ("one event", "several", "none", "not read")}
    out = {"tally": tally, "group": verdict(ones), "group without " + FIRST: verdict([s for s in ones if s != FIRST]), "stars": rows}
    (base / "one_eclipse.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in out if k != "stars"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
