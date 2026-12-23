"""Can the third star of 1866912508511597056 eclipse its inner pair at all? The geometry from Gaia DR4's own orbits (S7).

    .venv-gaia\\Scripts\\python tools/gaia_third_reach.py                 data/analysis/gaia_overlap/north/third_reach.json
    .venv-gaia\\Scripts\\python tools/gaia_third_reach.py screen               data/analysis/gaia_overlap/third_reach_screen.json
    .venv-gaia\\Scripts\\python tools/gaia_third_reach.py STAR INNER      HERE/third_reach_STAR.json: a star DR4 gives only the light centre's
                                                                   orbit (SSY_SKY=south for the south's 5609723138263632256, INNER 4.3094)

Its outer orbit is nearly edge-on (gaia-everyone.md), so an eclipse by or of the third star every 858 days was left open, to be searched for in
TESS (`gaia_third_eclipse.py`: none seen). Whether one can happen at all needs only the sizes, worked out here (23 December 2026) from DR4's rows:

- **The inner pair** (nss_multiple_orbits, SB2SB1): masses from its two semi-amplitudes and period, taking it as edge-on, since it eclipses; its
  separation from Kepler's law.
- **The third star**: its mass from the outer orbit's semi-amplitude (the pair's swing) and period, edge-on too.
- **The outer orbit**: its size from Kepler's law; its inclination from the light centre's orbit (nss_two_body_orbit), the only one DR4 gives.
- **The reach**: half the pair's separation (equal masses: each star that far from the pair's centre) plus both stars' radii, taken as 3 Suns
  each, larger than stars of these masses on the main sequence, so the reach is generous. On the sky the third star passes the pair's centre at
  conjunction by its distance (from the eccentric orbit: at least a(1 - e)) times cos i. An eclipse needs that within the reach, which gives the
  least inclination for one; how many of DR4's errors that is from its inclination is the answer.

**STAR INNER**, for a star DR4 has no velocities for (23 December 2026, for 5609723138263632256, the south's other edge-on triple): its masses are
not measured, so the pair is taken as two thirds of a total of 2, 3 or 4 Suns, the third star the rest (for the light-centre orbit's period, the
total is what matters); the reach as above, the inner separation from INNER at the pair's mass. The distance at each conjunction (where the outer
orbit crosses the line of sight, true anomaly 90° and 270° less the argument of periastron) is worked out, not the nearest, and the date of each,
counted from DR4's periastron (MJD 57936.375 plus t_periastron), with its error from the period's, the periastron's and the argument's errors
added in quadrature. Which conjunction has the third star in front is not said: either could show an eclipse.
"""
import json
import math

import gaia_ground
import gaia_north

STAR = 1866912508511597056
RADIUS = 3.0                    # Suns, each star, generous
SUN = 695_700.0                 # km
AU = 149_597_870.7              # km
DAY = 86_400.0
NOW = 61397.0                   # MJD, 23 December 2026: the screen lists conjunctions after it


def masses(k1, k2, period, e):
    """(M1, M2) in Suns, edge-on, from semi-amplitudes in km/s and the period in days."""
    c = 1.0361e-7 * (1 - e * e) ** 1.5 * (k1 + k2) ** 2 * period
    return c * k2, c * k1


def third(k, period, e, inner):
    """The third star's mass in Suns, edge-on, from the pair's swing k (km/s) round it."""
    f = 1.0361e-7 * (1 - e * e) ** 1.5 * k ** 3 * period
    lo, hi = 0.0, 100.0
    for _ in range(200):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if m ** 3 / (inner + m) ** 2 < f else (lo, m)
    return (lo + hi) / 2


def size(mass, period):
    """Kepler's law: the separation in Suns' radii for a total mass in Suns and a period in days."""
    return (mass * (period / 365.25) ** 2) ** (1 / 3) * AU / SUN


def main():
    pair = {k: float(v) for k, v in gaia_ground.ask(f"SELECT period, eccentricity, semi_amplitude_primary, semi_amplitude_secondary, period2, "
                                                     f"eccentricity2, semi_amplitude_primary2 FROM gaiadr4.nss_multiple_orbits WHERE source_id={STAR}")[0].items()}
    light = {k: float(v) for k, v in gaia_ground.ask(f"SELECT period, eccentricity, inclination, inclination_error FROM gaiadr4.nss_two_body_orbit "
                                                      f"WHERE source_id={STAR}")[0].items()}
    m1, m2 = masses(pair["semi_amplitude_primary"], pair["semi_amplitude_secondary"], pair["period"], pair["eccentricity"])
    inner = size(m1 + m2, pair["period"])
    m3 = third(pair["semi_amplitude_primary2"], pair["period2"], pair["eccentricity2"], m1 + m2)
    outer = size(m1 + m2 + m3, light["period"])
    reach = inner / 2 + 2 * RADIUS
    nearest = outer * (1 - light["eccentricity"])
    least = math.degrees(math.acos(reach / nearest))
    out = {"star": str(STAR), "inner masses, Suns": [round(m1, 3), round(m2, 3)], "inner separation, Suns' radii": round(inner, 2),
           "third mass, Suns": round(m3, 3), "outer separation, Suns' radii": round(outer, 1), "outer nearest, Suns' radii": round(nearest, 1),
           "reach, Suns' radii": round(reach, 2), "least inclination for an eclipse": round(least, 2),
           "DR4 inclination": round(light["inclination"], 2), "DR4 inclination error": round(light["inclination_error"], 3),
           "errors short": round((least - light["inclination"]) / light["inclination_error"], 1),
           "passing distance at conjunction, Suns' radii": [round(nearest * math.cos(math.radians(light["inclination"])), 1),
                                                             round(outer * (1 + light["eccentricity"]) * math.cos(math.radians(light["inclination"])), 1)]}
    (gaia_north.HERE / "third_reach.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


ORBIT = ("period, period_error, t_periastron, t_periastron_error, eccentricity, inclination, inclination_error, arg_periastron, "
         "arg_periastron_error")


def lone(star, inner_period):
    o = {k: float(v) for k, v in gaia_ground.ask(f"SELECT {ORBIT} FROM gaiadr4.nss_two_body_orbit WHERE source_id={int(star)}")[0].items()}
    out = reckon(str(star), o, inner_period)
    (gaia_north.HERE / f"third_reach_{star}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


def reckon(star, o, inner_period):
    """The conjunctions' dates and, for totals of 2, 3 and 4 Suns, how near edge-on an eclipse needs the orbit, against DR4's inclination."""
    e, w, off = o["eccentricity"], o["arg_periastron"], abs(90.0 - o["inclination"])
    out = {"star": str(star), "DR4 inclination": round(o["inclination"], 2), "DR4 inclination error": round(o["inclination_error"], 3), "totals": {}}
    for conj in (90, 270):
        nu = math.radians(conj - w)
        big = 2 * math.atan2(math.sqrt(1 - e) * math.sin(nu / 2), math.sqrt(1 + e) * math.cos(nu / 2))
        phase = ((big - e * math.sin(big)) / (2 * math.pi)) % 1
        first = 57936.375 + o["t_periastron"] + phase * o["period"]
        dnu = math.radians(o["arg_periastron_error"])                # the argument's error moves the conjunction's anomaly by as much
        rate = (1 - e * e) ** 1.5 / (1 + e * math.cos(nu)) ** 2 / (2 * math.pi) * o["period"]   # days per radian of true anomaly there
        dates = []
        for k in range(-3, 5):
            t = first + k * o["period"]
            err = math.sqrt(o["t_periastron_error"] ** 2 + (abs(k + phase) * o["period_error"]) ** 2 + (rate * dnu) ** 2)
            dates.append([round(t, 1), round(err, 1)])
        out[f"conjunction at {conj}"] = {"distance / a": round((1 - e * e) / (1 + e * math.cos(nu)), 3), "phase": round(phase, 3), "MJD and error": dates}
    for total in (2.0, 3.0, 4.0):
        a = size(total, o["period"])
        reach = size(total * 2 / 3, inner_period) / 2 + 2 * RADIUS
        row = {"outer separation, Suns' radii": round(a, 1), "reach, Suns' radii": round(reach, 2)}
        for conj in (90, 270):
            r = a * out[f"conjunction at {conj}"]["distance / a"]
            most = math.degrees(math.asin(min(1.0, reach / r)))
            row[f"at {conj}"] = {"passing, Suns' radii": round(r * math.sin(math.radians(off)), 1), "largest tilt from edge-on for an eclipse": round(most, 2),
                                 "errors short": round((off - most) / o["inclination_error"], 1)}
        out["totals"][f"{total:g} Suns"] = row
    return out


SHARP = 1.0                     # degrees: an inclination this well measured makes "within" say something
WITHIN = 2.0                    # errors: the screen lists stars whose best case needs the orbit no more than this nearer edge-on


def screen():
    """Every likely triple of both skies (outer_orbits.json), reckoned as `lone` does; those within WITHIN errors listed, best case first."""
    base = gaia_north.HERE.parent
    found = {}
    for sky in ("north", "south"):
        stars = {str(x[0]): x for x in json.loads((base / sky / "outer_orbits.json").read_text(encoding="utf-8"))}
        ids = list(stars)
        rows = []
        for k in range(0, len(ids), 100):
            rows += gaia_ground.ask(f"SELECT source_id, {ORBIT} FROM gaiadr4.nss_two_body_orbit WHERE solution_type='Orbital' "
                                    f"AND source_id IN ({','.join(ids[k:k + 100])})")
        out, short = [], 0
        for r in rows:
            if not all(r.values()):                                  # an element or its error not given: not reckoned, counted
                short += 1
                continue
            o = {k: float(v) for k, v in r.items() if k != "source_id"}
            x = reckon(r["source_id"], o, float(stars[r["source_id"]][2]))
            best = min(v[f"at {c}"]["errors short"] for v in x["totals"].values() for c in (90, 270))
            nxt = []
            for c in (90, 270):
                ph = x[f"conjunction at {c}"]["phase"]
                k = math.ceil((NOW - 57936.375 - o["t_periastron"]) / o["period"] - ph)
                for kk in (k, k + 1):
                    nxt.append((round(57936.375 + o["t_periastron"] + (kk + ph) * o["period"], 1),
                                round(math.hypot(o["t_periastron_error"], abs(kk + ph) * o["period_error"]), 1), c))
            nxt = sorted(nxt)[:2]
            out.append({"star": r["source_id"], "G": stars[r["source_id"]][1], "inner period": stars[r["source_id"]][2],
                        "outer period": round(o["period"], 1), "eccentricity": round(o["eccentricity"], 3),
                        "inclination": x["DR4 inclination"], "error": x["DR4 inclination error"], "best errors short": best,
                        "next conjunctions, MJD and error": [[t, err] for t, err, _ in nxt]})
        out.sort(key=lambda v: v["best errors short"])
        found[sky] = {"orbits reckoned": len(out), "within, of inclination error under 1 degree": sum(v["best errors short"] <= WITHIN and v["error"] < SHARP for v in out), "orbits with an element or error missing": short, "not an orbit with an inclination": len(ids) - len(rows),
                      "within": [v for v in out if v["best errors short"] <= WITHIN]}
    (base / "third_reach_screen.json").write_text(json.dumps(found, indent=1) + "\n", encoding="utf-8")
    for sky, v in found.items():
        print(sky, v["orbits reckoned"], "reckoned,", v["within, of inclination error under 1 degree"], "within with a sharp inclination,", v["orbits with an element or error missing"], "missing an element,",
              v["not an orbit with an inclination"], "without an inclination,", len(v["within"]), f"within {WITHIN:g} errors")
        for w in v["within"]:
            print(" ", json.dumps(w))


if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["screen"]:
        screen()
    else:
        lone(sys.argv[1], float(sys.argv[2])) if len(sys.argv) > 2 else main()
