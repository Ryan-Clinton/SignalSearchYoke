"""Tests an orbit Gaia read from a star's path on the sky against the star's own velocities, and asks whether its companion shines.

    .venv-gaia\\Scripts\\python tools/gaia_velocity.py SOURCE_ID

Gaia DR4 publishes the velocity of each passage in bulk files. The orbit is fitted to them alone, so its period is a check
on the one from the sky. Gaia measures the path of the pair's light; the velocities measure the star's. A dark companion
leaves the two the same size. One that shines pulls the light towards itself, and the star then moves faster than the path
of the light says: the difference gives the companion's share of the light.
"""
import sys

import fsspec
import numpy as np
import pyarrow.compute as pc
import pyarrow.parquet as pq
import requests
from scipy.optimize import least_squares

from gaia_curves import GAIA_MJD, address
from gaia_orbit import EPOCH, ask

BULK = "https://cdn.gea.esac.esa.int/Gaia/gdr4/Spectroscopy/RvsEpochParametersSingle/"
AU_DAY = 1731.45684             # km/s in one astronomical unit a day
FUNCTION = 1.0361e-7            # Suns in one day (km/s)^3
DRAWS = 200_000
NEAR = 0.15                     # how far the velocities' period may lie from the sky's, as a share of it
SETTLED = 0.2                   # the scatter an orbit may leave, as a share of what was there, to be believed


def velocities(star):
    """(MJD, km/s) of the star's passages that gave a velocity."""
    files = [line.split("\t")[0].removeprefix("./") for line in requests.get(BULK + "_data_file_sizes.txt", timeout=60).text.splitlines()]
    region = {f: f.split("region=")[1].split("/")[0] for f in files if "region=" in f}
    mine = max((r for r in set(region.values()) if address(star).startswith(r)), key=len)
    for name in (f for f, r in region.items() if r == mine):
        with fsspec.open(BULK + name, block_size=2**20).open() as handle:
            whole = pq.ParquetFile(handle)
            column = whole.schema_arrow.names.index("source_id")
            for g in range(whole.num_row_groups):
                span = whole.metadata.row_group(g).column(column).statistics
                if span.min <= star <= span.max:
                    got = whole.read_row_group(g, ["source_id", "obs_time_rv", "radial_velocity"])
                    got = got.filter(pc.equal(got["source_id"], star))
                    if got.num_rows:
                        t, v = (np.array(got[c].to_pylist(), float) for c in ("obs_time_rv", "radial_velocity"))
                        good = np.isfinite(t) & np.isfinite(v)
                        return t[good] + GAIA_MJD, v[good]
    raise SystemExit("Gaia publishes no velocities of this star's passages")


def velocity(p, mjd):
    """Velocity on an orbit of p: period, passage of periastron, e cos w, e sin w, half swing, mean velocity."""
    period, passage, h, k, swing, mean = p
    e, w = min(np.hypot(h, k), 0.95), np.arctan2(k, h)
    anomaly = 2 * np.pi * (mjd - EPOCH - passage) / period
    big = anomaly.copy()
    for _ in range(80):
        big = anomaly + e * np.sin(big)
    true = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(big / 2), np.sqrt(1 - e) * np.cos(big / 2))
    return mean + swing * (np.cos(true + w) + e * np.cos(w))


def fitted(mjd, v, period):
    """The best orbit within NEAR of `period` through the velocities alone, its errors, and the scatter left."""
    half = np.ptp(v) / 2
    tries = [least_squares(lambda p: velocity(p, mjd) - v, [period, x * period, 0.05 * np.cos(w), 0.05 * np.sin(w), half, v.mean()],
                           bounds=([(1 - NEAR) * period] + [-np.inf] * 5, [(1 + NEAR) * period] + [np.inf] * 5),
                           x_scale=[0.01 * period, period, 0.1, 0.1, half, half]) for x in np.arange(0, 1, 0.125) for w in (0, 2, 4)]
    best = min(tries, key=lambda r: r.cost)
    spread = 2 * best.cost / (len(v) - 6)
    return best.x, np.sqrt(np.diag(np.linalg.pinv(best.jac.T @ best.jac) * spread)), np.sqrt(spread)


def companion(star_mass, function):
    """Suns of the companion whose mass function, cleared of the orbit's tilt, is `function`."""
    other = np.full_like(function, 5.0)
    for _ in range(200):
        other = np.cbrt(function * (star_mass + other) ** 2)
    return other


def judged(orbit, swing, error, masses=(0.5, 1, 2, 4), draws=DRAWS, seed=2):
    """What the two swings together say of the companion. `orbit` holds (value, error) of Gaia's orbit from the sky."""
    rng = np.random.default_rng(seed)
    size, parallax, tilt, period, e = (rng.normal(*orbit[c], draws) for c in ("semi_major_axis", "parallax", "inclination", "period", "eccentricity"))
    seen = rng.normal(abs(swing), error, draws)
    sine, e = np.abs(np.sin(np.radians(tilt))), np.clip(e, 0, 0.95)
    light = 2 * np.pi * size / parallax * AU_DAY * sine / period / np.sqrt(1 - e * e)
    function = FUNCTION * period * (seen / sine) ** 3 * (1 - e * e) ** 1.5
    out = {"km/s if dark": np.percentile(light, [16, 50, 84]).round(1).tolist(), "km/s seen": [round(float(abs(swing)), 1), round(float(error), 1)],
           "draws in which a dark companion would do": round(float(np.mean(light >= seen)), 4), "companion": {}}
    for mass in masses:
        other = companion(mass, function)
        share = other / (mass + other) * (1 - light / seen)
        out["companion"][f"star of {mass} Suns"] = {"Suns": np.percentile(other, [16, 50, 84]).round(1).tolist(),
                                                     "share of the light": np.percentile(share, [2.5, 50, 97.5]).round(3).tolist()}
    return out


def main(star):
    rows = [r for r in ask(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id={star}") if r["semi_major_axis"] and r["inclination"]]
    if not rows:
        raise SystemExit("Gaia has no orbit of this star's light on the sky")
    orbit = {c: (float(rows[0][c]), float(rows[0][c + "_error"])) for c in ("semi_major_axis", "parallax", "inclination", "period", "eccentricity")}
    mjd, v = velocities(star)
    if len(v) < 9:
        raise SystemExit(f"only {len(v)} velocities: too few for an orbit")
    p, errors, scatter = fitted(mjd, v, orbit["period"][0])
    print(f"{len(v)} velocities. From them alone: period {p[0]:.3f} +- {errors[0]:.3f} days, eccentricity {np.hypot(p[2], p[3]):.3f}, scatter left "
          f"{scatter:.1f} km/s of {v.std(ddof=1):.1f}. From the sky: {orbit['period'][0]:.3f} +- {orbit['period'][1]:.3f} days")
    if scatter > SETTLED * v.std(ddof=1) or abs(p[0] / orbit["period"][0] - 1) > 0.99 * NEAR:
        raise SystemExit("  the velocities do not follow an orbit of about that period, so nothing is said of the companion")
    for name, value in judged(orbit, p[4], errors[4]).items():
        print(f"  {name}: {value}")


if __name__ == "__main__":
    main(int(sys.argv[1]))
