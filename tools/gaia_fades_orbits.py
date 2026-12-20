"""The short fades against Gaia's own orbits: did the star fade when its two stars were lined up?

    python tools/gaia_fades_orbits.py      data/analysis/gaia_overlap/fades/orbits.json

Gaia fitted orbits (`gaiadr4.nss_two_body_orbit`) to some of these stars from their wobble on the sky or their velocities, with no use of their light.
In an orbit seen edge-on the stars line up twice a turn, and the light can fall only then. For each orbit the fade is held against the nearer of the
two, with the error the orbit's own errors give (correlations included where `gaia_orbit.py` reads them). By chance a fade comes within NEAR of an
orbit of one of the two in 4 x NEAR of stars. Orbits tilted by more than TILT, and stars whose period is known already, are there to compare.
"""
import json
import time

import numpy as np

from gaia_fades_period import HERE
from gaia_ground import ask
from gaia_orbit import crossing, draws

NEAR = 0.02                     # of an orbit
TILT = 8.0                      # degrees from edge-on
SURE = 0.05                     # of an orbit: an error above this makes lining up mean little
TODAY = 61394


def drawn(row, number=4000):
    """{parameter: values} from the orbit's errors; taken one by one where its correlations can't be read."""
    try:
        return draws(row, number)[0]
    except (SystemExit, KeyError, ValueError):
        r, x = np.random.default_rng(1), {}
        for n in ("period", "t_periastron", "eccentricity", "arg_periastron"):
            x[n] = float(row.get(n) or 0) + r.normal(0, float(row.get(f"{n}_error") or 0), number)
        ok = (x["period"] > 0) & (np.abs(x["eccentricity"] - 0.475) <= 0.475)
        return {n: v[ok] for n, v in x.items()}


def against(row, fade):
    """How far the fade is from the stars lining up, in days and in orbits, and when the same eclipse comes next."""
    period, *rest = (float(row.get(n) or 0) for n in ("period", "t_periastron", "eccentricity", "arg_periastron"))
    whole = all(row.get(n) and row.get(f"{n}_error") for n in ("period", "t_periastron", "eccentricity", "arg_periastron"))      # an error not given is not an error of nought
    x, found = drawn(row), []
    turns = np.ceil((TODAY - fade) / period)                        # counted from the fade itself, which is timed better than the orbit
    for degrees in (90, 270):
        at = crossing(period, *rest, degrees, fade)
        each = crossing(x["period"], x["t_periastron"], x["eccentricity"], x["arg_periastron"], degrees, at)
        found.append((float(fade - at), float(np.std(each - at)), degrees))
    off, error, degrees = min(found, key=lambda f: abs(f[0]))
    tilt = abs(float(row["inclination"]) - 90) if row.get("inclination") else None
    return {"solution": row["solution_type"], "period": round(period, 3), "its error": round(float(row.get("period_error") or 0), 3), "tilt": None if tilt is None else round(tilt, 1),
            "off, days": round(off, 2), "error, days": round(error, 2), "off, orbits": round(off / period, 4), "which": degrees,
            "lined up": bool(whole and abs(off / period) < NEAR and error / period < SURE and (tilt is None or tilt < TILT)),
            "the same eclipse next": round(float(fade + turns * period), 1), "give or take": round(float(turns * float(row.get("period_error") or 0)), 1)}


def timed(star, kept):
    """Whether any of the three searches of its light has a period for the star."""
    once = kept["periods"].get(star, {})
    return bool(once.get("found") or (once.get("days") or {}).get("found") or kept["dips"].get(star, {}).get("found") or kept["events"].get(star, {}).get("found"))


def main():
    kept = {n: json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("periods", "dips", "events")}
    stars, path = list(kept["periods"]), HERE / "orbit_rows.json"
    had = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"asked": [], "rows": []}
    new = [s for s in stars if s not in set(had["asked"])]
    for k in range(0, len(new), 150):
        for wait in (20, 60, 180, 600, None):
            try:
                had["rows"] += ask(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({','.join(new[k:k + 150])})")
                break
            except OSError as e:                                    # the archive is down now and then
                if wait is None:
                    raise
                print(f"Gaia's archive: {e}; asked again in {wait} s"[:200], flush=True)
                time.sleep(wait)
        had["asked"] += new[k:k + 150]
        path.write_text(json.dumps(had), encoding="utf-8")
    rows = [x for x in had["rows"] if x["source_id"] in kept["periods"]]
    out = {}
    for row in rows:
        star = row["source_id"]
        if row.get("t_periastron") and float(row.get("period") or 0) > 0:
            out.setdefault(star, {"timed": timed(star, kept), "orbits": []})["orbits"].append(against(row, float(np.mean(kept["periods"][star]["fade"]["mjd"]))))
    (HERE / "orbits.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"{len(stars)} stars, {len(out)} with an orbit in Gaia")
    for known in (True, False):
        for edge in (True, False):
            some = [min(good, key=lambda o: o["error, days"] / o["period"]) for v in out.values() if v["timed"] == known
                    for good in [[o for o in v["orbits"] if (o["tilt"] is None or o["tilt"] < TILT) == edge]] if good]
            print(f"  {'timed already' if known else 'no period yet'}, {'edge-on, or tilt unknown' if edge else 'tilted'}: {len(some)}; the fade within {NEAR:.0%} of an orbit of lining up in "
                  f"{sum(abs(o['off, orbits']) < NEAR for o in some)}, by chance {4 * NEAR * len(some):.1f}")
    print("lined up, and no period yet:", sum(not v["timed"] and any(o["lined up"] for o in v["orbits"]) for v in out.values()))


if __name__ == "__main__":
    main()
