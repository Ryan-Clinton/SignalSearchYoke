"""When the eclipses TESS saw were, to the minute, from the light curves as measured: the period, its error, and when the next ones come.

    python tools/gaia_tess_times.py [SOURCE_ID ...]      data/analysis/gaia_overlap/fades/tess_times.json, for the stars whose period is settled

gaia_tess_period.py finds a period from hourly medians; this times it. All of a star's eclipses are fitted together on every measurement: one middle, period,
length and slope, each eclipse with its own depth (the neighbours' light in it differs from sector to sector) and its own straight line of light on either side,
the shape blurred by the length of an exposure. Each is then timed by itself with that shape, which says whether they keep time. Errors are enlarged where the
light left over is not random from one measurement to the next. A date's error grows with the turns since: it comes from both errors and how they go together.
"""
import json
import sys

import numpy as np

from gaia_fades_period import HERE
from gaia_tess import curve
from gaia_tess_period import eclipses

AROUND = 1.1                    # lengths either side of the middle that are fitted
WHOLE = 0.6                     # of the measurements there should be, or an eclipse is not used for timing
BLUR = 7                        # points an exposure is taken as


def shape(x, long, slope):
    """How far down, 0 to 1, at x days from the middle: flat for the middle part, straight sides each `slope` of the length."""
    return np.clip((long / 2 - np.abs(x)) / (slope * long), 0, 1)


def blurred(x, long, slope, exposure):
    return np.mean([shape(x + d * exposure, long, slope) for d in (np.arange(BLUR) + 0.5) / BLUR - 0.5], 0)


def line(x, light, model):
    """(light left over, depth) with the best straight line and depth for one eclipse."""
    a = np.column_stack([np.ones(len(x)), x, -model])
    c = np.linalg.lstsq(a, light, rcond=None)[0]
    return light - a @ c, c[2] / c[0]


def pieces(curves, start, period, long):
    """[(turn, times, light, exposure)] of each eclipse foretold that was watched well enough."""
    out = []
    for t, light in curves:
        step = float(np.median(np.diff(t)))
        for n in range(int(np.ceil((t[0] - start) / period)), int(np.floor((t[-1] - start) / period)) + 1):
            x = t - start - n * period
            k = np.abs(x) < AROUND * long
            if k.sum() > WHOLE * 2 * AROUND * long / step and min((k & (x < -0.6 * long)).sum(), (k & (x > 0.6 * long)).sum()) * step > 0.15 * long:
                out.append((n, t[k], light[k], step))
    return out


def noisy(left, step, long):
    """How many times larger errors are than random scatter would give, from averages over a quarter of the eclipse."""
    size = max(int(round(long / 4 / step)), 1)
    if size < 2 or len(left) < 3 * size:
        return 1.0
    means = [np.mean(left[i:i + size]) for i in range(0, len(left) - size + 1, size)]
    return max(1.0, float(np.std(means) * np.sqrt(size) / np.std(left)))


def fit(curves, start, period, long):
    """{middle, period, errors, how they go together, length, slope, each eclipse} or None."""
    from scipy.optimize import least_squares
    some = pieces(curves, start, period, long)
    if len({p[0] for p in some}) < 2:
        return None
    scatter = [np.std(line(t - start - n * period, y, blurred(t - start - n * period, long, 0.3, step))[0]) for n, t, y, step in some]

    def off(p, only=None):
        return np.concatenate([line(t - p[0] - n * p[1], y, blurred(t - p[0] - n * p[1], p[2], p[3], step))[0] / s
                               for (n, t, y, step), s in zip(some, scatter)])
    zero = round(np.mean([p[0] for p in some]))                # counted from the middle of them, where the two errors hardly go together
    some = [(n - zero, *rest) for n, *rest in some]
    got = least_squares(off, [start + zero * period, period, long, 0.3], x_scale=[0.01, 1e-4, 0.01, 0.05], diff_step=1e-9, method="trf",
                        bounds=([-np.inf, 0.9 * period, 0.3 * long, 0.02], [np.inf, 1.1 * period, 3 * long, 0.5]))
    p = got.x
    each = []
    for n, t, y, step in some:
        def alone(d):
            return line(t - p[0] - n * p[1] - d[0], y, blurred(t - p[0] - n * p[1] - d[0], p[2], p[3], step))[0]
        one = least_squares(alone, [0.0], x_scale=[0.01], diff_step=1e-3)
        steps = np.linspace(-0.1, 0.1, 81) * p[2]
        cost = np.array([np.sum(alone([one.x[0] + d]) ** 2) for d in steps])
        curve_ = np.polyfit(steps, cost, 2)[0]                 # the sum of squares about its least gives the error
        left = alone(one.x)
        error = float(np.std(left) / np.sqrt(max(curve_, 1e-12)) * noisy(left, step, p[2]))
        depth = line(t - p[0] - n * p[1], y, blurred(t - p[0] - n * p[1], p[2], p[3], step))[1]
        each.append({"turn": int(n), "late": float(one.x[0]), "error": error, "depth": float(-2.5 * np.log10(1 - depth)), "exposure": step})
    turn, late, error = (np.array([e[k] for e in each]) for k in ("turn", "late", "error"))
    a = np.column_stack([np.ones(len(turn)), turn]) / error[:, None]
    cov = np.linalg.inv(a.T @ a)
    shift = cov @ a.T @ (late / error)
    chi = float(np.sum(((late - shift[0] - turn * shift[1]) / error) ** 2))
    cov = cov * max(1.0, chi / max(len(turn) - 2, 1))
    return {"middle": p[0] + shift[0], "period": p[1] + shift[1], "covariance": cov.tolist(), "length": float(p[2]), "slope": float(p[3]),
            "chi squared": chi, "eclipses": each}


def due(got, turn):
    """(when, its error) in days."""
    c = got["covariance"]
    return got["middle"] + turn * got["period"], float(np.sqrt(c[0][0] + 2 * turn * c[0][1] + turn ** 2 * c[1][1]))


def main(names):
    tess, periods = (json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("tess", "tess_periods"))
    out = {}
    for s, v in periods.items():
        if not v["settled"] or (names and s not in names):
            continue
        curves = []
        for path in sorted((HERE / "tess").glob(f"*{int(tess[s]['TESS number']):016d}*")):
            t, raw, _ = curve("", path)
            curves.append((t, 10 ** (-0.4 * raw)))
        long = max(float(np.median([d[2] for d in eclipses(tess[s]["watched"])])), 0.1)
        got = fit(curves, v["settled"]["start"], v["settled"]["period"], long)
        if not got:
            print(f"{s}: fewer than two eclipses watched well enough to time")
            continue
        out[s] = got
        e = got["eclipses"]
        print(f"{s}: {got['period']:.6f} +- {got['covariance'][1][1] ** 0.5:.6f} days, middle MJD {got['middle']:.5f} +- {got['covariance'][0][0] ** 0.5 * 1440:.1f} minutes, "
              f"{got['length'] * 24:.2f} h long, sides {got['slope'] * got['length'] * 24:.2f} h; chi squared {got['chi squared']:.1f} from {len(e)}; a year on +- "
              f"{due(got, round((61700 - got['middle']) / got['period']))[1] * 1440:.0f} minutes; " + ", ".join(
                  f"{x['turn']}: {x['late'] * 1440:+.1f}+-{x['error'] * 1440:.1f} min {x['depth']:.3f}" for x in e[:14]))
    if not names:
        (HERE / "tess_times.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
