"""Tests an orbit Gaia read from a star's path on the sky against the star's own velocities, and asks whether its companion shines.

    .venv-gaia\\Scripts\\python tools/gaia_velocity.py SOURCE_ID

Gaia DR4 publishes the velocity of each passage in bulk files. The orbit is fitted to them alone, so its period is a check
on the one from the sky. Gaia measures the path of the pair's light; the velocities measure the star's. A dark companion
leaves the two the same size. One that shines pulls the light towards itself, and the star then moves faster than the path
of the light says: the difference gives the companion's share of the light.

It is a check only where Gaia's orbit did not use the velocities itself, which `rv_used` says and is printed.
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
DRAWN = ("semi_major_axis", "parallax", "inclination", "period", "eccentricity")
NEAR = 0.15                     # how far the velocities' period may lie from the sky's, as a share of it
ORDER = ("ra", "dec", "parallax", "pmra", "pmdec", "semi_major_axis", "arg_periastron", "pos_ascending_node", "inclination", "eccentricity", "period", "t_periastron")
#                             of Gaia's table of correlations, worked out from 400 orbits: ESA's page was not to be had
SETTLED = 0.2                   # the scatter an orbit may leave, as a share of what was there, to be believed


def velocities(star):
    """(MJD, km/s, error) of the star's passages that gave a velocity Gaia calls valid."""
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
                    got = whole.read_row_group(g, ["source_id", "obs_time_rv", "radial_velocity", "radial_velocity_error"])
                    got = got.filter(pc.equal(got["source_id"], star))
                    if got.num_rows:
                        t, v, e = (np.array(got[c].to_pylist(), float) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
                        good = np.isfinite(t + v + e) & (e > 0)
                        return t[good] + GAIA_MJD, v[good], e[good]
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


def any_period(mjd, v, error, shortest=2.0, longest=2000.0):
    """[(period, chi squared)] of the best round orbits at any period at all, best first, none within a hundredth of a better one."""
    weight, spins = 1 / error, 1 / np.arange(1 / longest, 1 / shortest, 0.1 / np.ptp(mjd))
    left = np.empty(len(spins))
    for i, p in enumerate(spins):
        turn = 2 * np.pi * (mjd - mjd[0]) / p
        a = np.stack([np.ones_like(v), np.cos(turn), np.sin(turn)], 1) * weight[:, None]
        left[i] = np.sum((a @ np.linalg.lstsq(a, v * weight, rcond=None)[0] - v * weight) ** 2)
    out = []
    for i in np.argsort(left):
        if all(abs(spins[i] / p - 1) > 0.01 for p, _ in out):
            out.append((float(spins[i]), float(left[i])))
        if len(out) == 3:
            return out
    return out


def fitted(mjd, v, period, error=None):
    """The best orbit within NEAR of `period` through the velocities alone, each by its error, the orbit's errors, and the scatter left (km/s). Where the
    velocities scatter more than their errors say, the orbit's errors are widened to match, and never narrowed."""
    half, error = np.ptp(v) / 2, np.ones(len(v)) if error is None else error
    tries = [least_squares(lambda p: (velocity(p, mjd) - v) / error, [period, x * period, 0.05 * np.cos(w), 0.05 * np.sin(w), half, v.mean()],
                           bounds=([(1 - NEAR) * period] + [-np.inf] * 5, [(1 + NEAR) * period] + [np.inf] * 5),
                           x_scale=[0.01 * period, period, 0.1, 0.1, half, half]) for x in np.arange(0, 1, 0.125) for w in (0, 2, 4)]
    best = min(tries, key=lambda r: r.cost)
    spread = 2 * best.cost / (len(v) - 6)
    wide = spread if np.ptp(error) == 0 else max(1, spread)
    return best.x, np.sqrt(np.diag(np.linalg.pinv(best.jac.T @ best.jac) * wide)), np.std(velocity(best.x, mjd) - v, ddof=6)


def companion(star_mass, function):
    """Suns of the companion whose mass function, cleared of the orbit's tilt, is `function`."""
    other = np.full_like(function, 5.0)
    for _ in range(200):
        other = np.cbrt(function * (star_mass + other) ** 2)
    return other


def related(text, names):
    """The correlations of some of an orbit's figures, from Gaia's list of the upper triangle, column by column."""
    c = [float(x) for x in text.strip('"() ').split(",")]
    if len(c) != len(ORDER) * (len(ORDER) - 1) // 2:
        raise ValueError(f"{len(c)} correlations: not an orbit with {len(ORDER)} figures")
    whole = np.eye(len(ORDER))
    whole[np.tril_indices(len(ORDER), -1)] = c
    whole = whole + np.tril(whole, -1).T
    k = [ORDER.index(n) for n in names]
    return whole[np.ix_(k, k)]


def judged(orbit, swing, error, masses=(0.5, 1, 2, 4), draws=DRAWS, seed=2, correlation=None):
    """What the two swings together say of the companion. `orbit` holds (value, error) of Gaia's orbit from the sky, whose errors go together as `correlation` says."""
    rng = np.random.default_rng(seed)
    middle, each = np.array([orbit[c] for c in DRAWN], float).T
    size, parallax, tilt, period, e = rng.multivariate_normal(middle, np.outer(each, each) * (np.eye(len(DRAWN)) if correlation is None else correlation), draws).T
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
    orbit = {c: (float(rows[0][c]), float(rows[0][c + "_error"])) for c in DRAWN}
    bias = ask(f"SELECT tentative_parallax_bias FROM gaiadr4.gaia_source WHERE source_id={star}")
    bias = float(bias[0]["tentative_parallax_bias"] or 0) if bias else 0.0
    orbit["parallax"] = (orbit["parallax"][0] - bias, orbit["parallax"][1])
    print(f"parallax {orbit['parallax'][0]:.4f} mas, Gaia's correction of {-bias:+.4f} included")
    print(f"Gaia used the velocities in its orbit: {rows[0].get('rv_used', 'not said')} (0 is no)")
    mjd, v, each = velocities(star)
    if len(v) < 9:
        raise SystemExit(f"only {len(v)} velocities: too few for an orbit")
    print("round orbits of any period at all, (days, chi squared):", [(round(p, 2), round(c, 1)) for p, c in any_period(mjd, v, each)])
    p, errors, scatter = fitted(mjd, v, orbit["period"][0], each)
    print(f"{len(v)} velocities. From them alone: period {p[0]:.3f} +- {errors[0]:.3f} days, eccentricity {np.hypot(p[2], p[3]):.3f}, scatter left "
          f"{scatter:.1f} km/s of {v.std(ddof=1):.1f}. From the sky: {orbit['period'][0]:.3f} +- {orbit['period'][1]:.3f} days")
    if scatter > SETTLED * v.std(ddof=1) or abs(p[0] / orbit["period"][0] - 1) > 0.99 * NEAR:
        raise SystemExit("  the velocities do not follow an orbit of about that period, so nothing is said of the companion")
    ways = [("errors taken one by one", None)]
    try:
        ways.insert(0, ("errors taken as going together, as Gaia gives them", related(rows[0]["correlations"], DRAWN)))
    except ValueError as e:                                       # an orbit fitted to the sky and the velocities at once has other figures
        print(f"  {rows[0]['solution_type']}: {e}")
    for how, correlation in ways:
        print(how)
        for name, value in judged(orbit, p[4], errors[4], correlation=correlation).items():
            print(f"  {name}: {value}")


if __name__ == "__main__":
    main(int(sys.argv[1]))
