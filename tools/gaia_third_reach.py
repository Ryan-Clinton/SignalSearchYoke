"""Can the third star of 1866912508511597056 eclipse its inner pair at all? The geometry from Gaia DR4's own orbits (S7).

    .venv-gaia\\Scripts\\python tools/gaia_third_reach.py      data/analysis/gaia_overlap/north/third_reach.json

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


if __name__ == "__main__":
    main()
