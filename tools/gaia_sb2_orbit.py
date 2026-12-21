"""Gaia's velocities of both stars of a pair, fitted at the period of its eclipses: does the orbit put the eclipses where they are seen?

    python tools/gaia_sb2_orbit.py SOURCE_ID PERIOD DEEP [SHARE] [OTHER_PERIOD ...]

PERIOD in days and DEEP, the middle of the deeper eclipse (MJD), from the eclipses; SHARE, how far round the other kind is seen. Gaia DR4's dated
velocities of the two stars (EPOCH_PARAMETERS_RVS_DOUBLE, read by DataLink and kept beside the other tables of data/analysis/gaia_overlap/fades/crossing)
are fitted with an orbit of that period: eccentricity, the angle of the nearest point, both speeds and the pair's own. The orbit's two conjunctions are
then where eclipses must come, and how far apart the stars are at each says which eclipse is the longer. Each OTHER_PERIOD (Gaia's own orbit, say) is
fitted the same way, for the chi squared alone. Only velocities Gaia calls valid for both stars are used.
"""
import io
import sys

import numpy as np
import requests
from scipy.optimize import brentq, least_squares

from gaia_fades_period import HERE

STARTS = (20, 8)                # of the nearest point's time and angle: an orbit fit has many false minima
MASS = 1.0361e-7                # solar masses from (1 - e^2)^1.5 (K1 + K2)^2 K P, km/s and days


def velocities(star):
    """(MJD, first star's, error, second star's, error) of the visits Gaia calls valid for both."""
    from astropy.io.votable import parse
    path = HERE / "crossing" / f"{star}_EPOCH_PARAMETERS_RVS_DOUBLE.vot"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        reply = requests.get("https://gea.esac.esa.int/data-server/data", params={"ID": f"Gaia DR4 {star}", "RETRIEVAL_TYPE": "EPOCH_PARAMETERS_RVS_DOUBLE",
                                                                                  "LINKING_PARAMETER": "SOURCE_ID", "FORMAT": "votable"}, timeout=300)
        reply.raise_for_status()
        path.write_bytes(reply.content)
    t = parse(io.BytesIO(path.read_bytes())).get_first_table().to_table()
    get = lambda c: np.ma.filled(t[c].astype(float), np.nan)
    d, v1, e1, v2, e2 = (get(c) for c in ("obs_time_rv", "radial_velocity_primary", "radial_velocity_primary_error", "radial_velocity_secondary",
                                          "radial_velocity_secondary_error"))
    ok = np.isfinite(d + v1 + v2 + e1 + e2) & np.ma.filled(t["rv_validity_flag_primary"], False) & np.ma.filled(t["rv_validity_flag_secondary"], False)
    return d[ok] + 55197.0, v1[ok], e1[ok], v2[ok], e2[ok]


def anomaly(t, period, nearest, e):
    m = 2 * np.pi * (np.asarray(t, float) - nearest) / period
    x = m.copy()
    for _ in range(60):
        x = x - (x - e * np.sin(x) - m) / (1 - e * np.cos(x))
    return 2 * np.arctan2(np.sqrt(1 + e) * np.sin(x / 2), np.sqrt(1 - e) * np.cos(x / 2))


def fit(seen, period):
    """{chi squared, eccentricity, angle, both speeds, the pair's, their errors, the time nearest} of the best orbit at `period`."""
    d, v1, e1, v2, e2 = seen

    def off(p):
        near, e, w, k1, k2, g = p
        c = np.cos(anomaly(d, period, near, e) + w) + e * np.cos(w)
        return np.r_[(g + k1 * c - v1) / e1, (g - k2 * c - v2) / e2]
    best = None
    for near in np.linspace(0, period, STARTS[0], endpoint=False):
        for w in np.linspace(0, 2 * np.pi, STARTS[1], endpoint=False):
            r = least_squares(off, [d.min() + near, 0.3, w, 70, 70, 0], bounds=([d.min() - period, 0, -10, 0, 0, -200], [d.min() + 2 * period, 0.95, 20, 400, 400, 200]))
            best = r if best is None or r.cost < best.cost else best
    chi = 2 * best.cost
    error = np.sqrt(np.diag(np.linalg.inv(best.jac.T @ best.jac)) * max(1.0, chi / (len(best.fun) - 6)))
    return {"chi squared": chi, "velocities": len(best.fun), "values": best.x, "errors": error}


def conjunctions(got, period):
    """[(MJD, stars' distance as a share of the mean)] of the two times the stars are in line, when eclipses come."""
    near, e, w = got["values"][:3]
    out = []
    for target in (np.pi / 2, 3 * np.pi / 2):
        g = lambda t: (anomaly([t], period, near, e)[0] + w - target + np.pi) % (2 * np.pi) - np.pi
        xs = np.linspace(near, near + period, 800)
        ys = [g(x) for x in xs]
        at = next(brentq(g, a, b) for a, b, ya, yb in zip(xs, xs[1:], ys, ys[1:]) if ya * yb < 0 and abs(ya - yb) < np.pi)
        out.append((at, (1 - e * e) / (1 + e * np.cos(anomaly([at], period, near, e)[0]))))
    return out


def main(args):
    if len(args) < 3:
        sys.exit(__doc__)
    star, period, deep = args[0], float(args[1]), float(args[2])
    share = float(args[3]) if len(args) > 3 else None
    seen = velocities(star)
    print(f"{len(seen[0])} visits with both stars' velocities, over {np.ptp(seen[0]):.0f} days")
    got = fit(seen, period)
    (_, e, w, k1, k2, g), err = got["values"], got["errors"]
    print(f"{period} days: chi squared {got['chi squared']:.1f} from {got['velocities']} velocities; eccentricity {e:.3f} +- {err[1]:.3f}, "
          f"angle {np.degrees(w) % 360:.1f} +- {np.degrees(err[2]):.1f} deg, speeds {k1:.1f} +- {err[3]:.1f} and {k2:.1f} +- {err[4]:.1f} km/s, the pair's {g:.1f}")
    lean = MASS * (1 - e * e) ** 1.5 * (k1 + k2) ** 2 * period
    print(f"masses times sin^3 of the tilt: {lean * k2:.2f} and {lean * k1:.2f} Suns")
    for at, apart in conjunctions(got, period):
        print(f"stars in line {((at - deep) / period) % 1:.4f} of the way round from the deeper eclipse{'' if share is None else f' (seen: 0 and {share})'}, "
              f"{apart:.2f} of the mean distance apart")
    for other in args[4:]:
        o = fit(seen, float(other))
        print(f"{float(other)} days: chi squared {o['chi squared']:.1f}")


if __name__ == "__main__":
    main(sys.argv[1:])
