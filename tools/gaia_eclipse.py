"""When an eclipsing star next fades, from ASAS-SN's years of nights, and whether its eclipses drift early or late.

    python tools/gaia_eclipse.py 1827796970057388416 --period 19.5757 --middle 58718.9 --from 61393

Needs docs/environments/gaia-ground-windows.txt. `--period` and `--middle` are a first guess (Gaia's light curve gives them).
One shape is fitted to every eclipse: straight in and out with a flat floor between. The errors come from fitting
again to the eclipses drawn at random with repeats, whole eclipses at a time. A third star would carry the pair to and
fro, and its eclipses would come early and late: each few years' are timed apart to see. Where an eclipse lasts for days
(`--reach`) few have been seen, and nights drawn at random would make the period look surer than it is: each eclipse is
timed by itself, and the period and its error come from those times. One seen well only once gives no period: `--orbit DAYS ERROR`
takes the period from the pair's other eclipse, which must come round just as often, and both errors go into the dates.

ASAS-SN's times are BJD (TDB): at the solar system's centre, by a clock 69 seconds ahead of UTC. The fit is made in them. The
eclipses to come are given in UTC as seen from Earth, up to 8.3 minutes and 69 seconds away, and the epoch in HJD (UTC) too, which VSX uses.
"""
import argparse
import datetime

import numpy as np

from gaia_ground import ERROR, LEAST, OUT, nights
from gaia_ground import ask as gaia

NEAR = 1.0                      # days either side of mid-eclipse that are fitted
DRAWS = 300


def measurements(star, errors=False):
    """(MJD, magnitudes from the usual) of every good measurement, each camera and band on its own usual; with `errors`, each one's too."""
    import pandas as pd
    from asassnV3 import Client
    nights(star, Client())                                        # keeps the answer
    d = pd.read_csv(OUT / "ground" / f"{star}.csv")
    d = d[(d.quality == 0) & (d.flux > 0) & (d.flux_err < ERROR * d.flux)]
    parts = [(x.bjd.to_numpy() - 2400000.5, -2.5 * np.log10(x.flux / x.flux.median()).to_numpy(), 1.0857 * (x.flux_err / x.flux).to_numpy())
             for _, x in d.groupby(["camera", "field", "band"]) if len(x) >= LEAST]
    t, off, error = (np.concatenate(x) for x in zip(*parts))
    k = np.argsort(t)
    return (t[k], off[k], error[k]) if errors else (t[k], off[k])


def shape(p, t):
    """Magnitudes lost at t: p is the middle, the period, the depth, and half the whole and the flat parts' lengths in days."""
    middle, period, depth, whole, flat = p
    away = np.abs((t - middle + period / 2) % period - period / 2)
    return depth * np.clip((whole - away) / max(whole - flat, 1e-3), 0, 1)


def least(tries, costs):
    """The try with the smallest cost, and whether the smallest is reached at either end of the tries. Where several tie (a cost of absolute
    misfits is flat while no measurement crosses an eclipse's edge), the middle one of them: the first of them would be decided by rounding,
    which differs between computers."""
    costs = np.asarray(costs)
    tied = np.flatnonzero(costs <= costs.min() + 1e-9)
    return tries[tied[(len(tied) - 1) // 2]], bool(tied[0] == 0 or tied[-1] == len(tries) - 1)


SHARES = np.round(np.arange(0, 0.99, 0.01), 2)         # the flat part's share of an eclipse, stepped by profiled()


def loose(t, middle, period, reach):
    """How far the period may move in a fit: 2% of the reach, or next to nothing where the measurements hold one eclipse, which cannot
    fix a period. Free there, it wanders wherever rounding takes it, different on each computer, and takes some fits of random draws
    with it to another of several equally good shapes (the giant's shallow eclipse, from 2018 alone)."""
    one = len(t) == 0 or np.ptp(np.round((t - middle) / period)) == 0
    return 1e-5 if one else 0.02 * reach


def profiled(misfit, best, low, high, scale, depth):
    """(fit, (least depth, greatest depth)) of an eclipse whose measurements may leave its bottom open. `misfit(p)` is the shape less the
    measurements, `best` a fit with the flat part's share last, `depth` the index of the depth in it. The share is stepped through SHARES
    with the rest refitted from `best`, by the same robust misfit as fitted(); the fit is the step that fits least badly, or the middle
    of several that tie (a shelf of equal misfit). The share is not freed after, for a free fit on a shelf stops wherever rounding leaves it;
    so the share is known to a step, 0.01, and the steps are the same on any computer. The depths are those of the fits whose misfit is within cost / (n - k) of the least, n measurements
    and k numbers fitted: the profile's rule of a chi-square 1 higher, with the measurements' scatter taken from the fit itself, by the same
    misfit, rather than from their stated errors (which ASAS-SN understates: 2.5 times the chi-square they predict, for 519576350012736640).
    It is the range of depths the measurements hardly tell apart, not a confidence interval: the depth's error is the spread of the fits to
    eclipses drawn at random, each made this same way."""
    from scipy.optimize import least_squares
    low, high, scale, best = (np.asarray(x, float) for x in (low, high, scale, best))
    inside = (np.clip(best, low + 1e-9, high - 1e-9))

    def fit(start, fixed=None):
        free = slice(None) if fixed is None else slice(0, -1)
        r = least_squares(lambda q: misfit(q if fixed is None else np.append(q, fixed)), start[free], bounds=(low[free], high[free]), loss="soft_l1",
                          f_scale=0.05, x_scale=scale[free])
        return (r.x if fixed is None else np.append(r.x, fixed)), float(r.cost)
    steps = [fit(np.append(inside[:-1], f), f) for f in SHARES]
    costs = np.array([c for _, c in steps])
    start = least(np.arange(len(SHARES)), costs)[0]
    p, cost = steps[start]                     # the share is not freed after: on the shelf a free fit slides wherever rounding leaves it,
                                               # which differed between computers (519576350012736640 on GitHub's Windows machine)
    allowed = cost * (1 + 1 / (len(misfit(p)) - len(p)))
    depths = [q[depth] for q, c in steps if c <= allowed] + [p[depth]]
    return p, (float(min(depths)), float(max(depths)))


def shelf(t, off, best, reach=NEAR):
    """profiled() for a fit of fitted(): (middle, period, depth, half the whole and the flat part), and the depths that fit about as well."""
    middle, period = best[:2]
    near = np.abs((t - middle + period / 2) % period - period / 2) < reach
    swing = loose(t[near], middle, period, reach)
    low, high = [middle - 0.5 * reach, period - swing, 0.01, 0.05, 0.0], [middle + 0.5 * reach, period + swing, 5.0, reach, 0.99]
    t, off = t[near], off[near]
    p, depths = profiled(lambda q: shape([*q[:4], q[3] * q[4]], t) - off, [*best[:4], best[4] / best[3]], low, high,
                         [0.05 * reach, 0.001 * reach, 0.1, 0.1 * reach, 0.3], 2)
    return np.array([*p[:4], p[3] * p[4]]), depths


def fitted(t, off, guess, reach=NEAR):
    """The shape nearest the measurements within `reach` days of mid-eclipse, which is also the longest an eclipse may last each way.
    The flat part is fitted as a share of the whole, so it can't outlast it."""
    from scipy.optimize import least_squares
    middle, period = guess[:2]
    near = np.abs((t - middle + period / 2) % period - period / 2) < reach
    swing = loose(t[near], middle, period, reach)
    low, high = [middle - 0.5 * reach, period - swing, 0.01, 0.05, 0.0], [middle + 0.5 * reach, period + swing, 5.0, reach, 0.99]
    t, off = t[near], off[near]
    starts = [(middle + a * reach, period, 0.5, w * reach, f) for f in (0.05, 0.5) for a in ((-0.15, 0, 0.15) if reach == NEAR else np.linspace(-0.3, 0.3, 13)) for w in ((0.2, 0.35) if reach == NEAR else (0.2, 0.3, 0.4, 0.5))] if len(guess) == 2 else [(*guess[:4], f) for f in (guess[4] / guess[3], 0.02, 0.3, 0.6)]
    got = [least_squares(lambda p: shape([*p[:4], p[3] * p[4]], t) - off, np.clip(s, np.array(low) + 1e-6, np.array(high) - 1e-6), bounds=(low, high), loss="soft_l1", f_scale=0.05,
                         x_scale=[0.05 * reach, 0.001 * reach, 0.1, 0.1 * reach, 0.3]) for s in starts]
    p = min(got, key=lambda r: r.cost).x
    return np.array([*p[:4], p[3] * p[4]])


def timed(t, off, guess, draws=DRAWS, seed=1, reach=NEAR, profile=False):
    """The fit, and one from each random draw of whole eclipses; of whole nights where an eclipse lasts for days, since few are then seen.
    With `profile`, each fit, the draws' too, is settled by shelf(), and the depths that fit about as well come third."""
    best = fitted(t, off, guess, reach)
    if profile:
        best, depths = shelf(t, off, best, reach)
    turn = np.round((t - best[0]) / best[1]).astype(int)
    group = turn if reach == NEAR else np.floor(t)
    if reach != NEAR:
        near = np.abs(t - best[0] - turn * best[1]) < reach
        t, off, group = t[near], off[near], group[near]
    by_turn = [np.flatnonzero(group == n) for n in np.unique(group)]
    rng = np.random.default_rng(seed)
    others = []
    for _ in range(draws):
        k = np.concatenate([by_turn[i] for i in rng.integers(0, len(by_turn), len(by_turn))])
        x = fitted(t[k], off[k], best, reach)
        others.append(shelf(t[k], off[k], x, reach)[0] if profile else x)
    return (best, np.array(others), depths) if profile else (best, np.array(others))


def early_or_late(t, off, best, parts=5):
    """Each stretch of years: its middle (MJD), and how many days late its eclipses are with the shape and period held fixed."""
    late = np.arange(-0.3, 0.301, 0.005)
    turn = np.round((t - best[0]) / best[1])
    near = np.abs(t - best[0] - turn * best[1]) < NEAR
    out = []
    for k in np.array_split(np.unique(turn[near]), parts):
        mine = near & np.isin(turn, k)
        rng, tries = np.random.default_rng(2), []
        for draw in range(101):
            pick = k if draw == 0 else rng.choice(k, len(k))
            rows = np.concatenate([np.flatnonzero(mine & (turn == n)) for n in pick])
            tries.append(least(late, [np.abs(shape([best[0] + x, *best[1:]], t[rows]) - off[rows]).sum() for x in late])[0])
        out.append((round(float(t[mine].mean())), int(((np.abs(off[mine]) > 0.2)).sum()), round(float(tries[0]), 3), round(float(np.std(tries[1:])), 3)))
    return out


def by_night(t, off):
    """(middle time, median, measurements) of each night."""
    night = np.floor(t)
    rows = [np.flatnonzero(night == n) for n in np.unique(night)]
    return np.array([t[k].mean() for k in rows]), np.array([np.median(off[k]) for k in rows]), np.array([len(k) for k in rows])


def windows(t, off, best, reach):
    """{turn: (what, nights due at least half faded, nights seen so)} for each eclipse due in the years measured. A night is seen faded when its median is
    down by half the depth and by 3 times the nights' usual scatter, wherever in the window it falls: "seen" needs three. "not faded" had three nights due and none down."""
    at, down, _ = by_night(t, off)
    turn = np.round((at - best[0]) / best[1]).astype(int)
    away = np.abs(at - best[0] - turn * best[1])
    needed = max(best[2] / 2, 3 * 1.4826 * np.median(np.abs(down[away > best[3]])))
    out = {}
    for n in range(turn.min(), turn.max() + 1):
        due = int(((turn == n) & (away < (best[3] + best[4]) / 2)).sum())
        seen = int(((turn == n) & (away < reach) & (down >= needed)).sum())
        out[n] = "seen" if seen >= 3 else "not faded" if due >= 3 and not seen else "too few nights", due, seen
    return out


def alone(t, off, best, shapes, reach, draws=600, seed=3):
    """[(turn, middle, error)] of each eclipse seen faded on three nights or more, timed by itself with the shape held as fitted. The
    error is from nights drawn at random with repeats, each time with one of `shapes`, the (depth, half the whole, half the flat part) that `timed` drew. One whose time, or that of more than
    1 draw in 20, could as well be at the edge of the search is not fixed by its nights and is left out."""
    rng, out = np.random.default_rng(seed), []
    turn = np.round((t - best[0]) / best[1]).astype(int)
    for n, (what, _, _) in windows(t, off, best, reach).items():
        if what != "seen":
            continue
        middle = best[0] + n * best[1]
        k = (turn == n) & (np.abs(t - middle) < reach)
        tt, oo, night = t[k], off[k], np.floor(t[k])
        tries = middle + np.arange(-reach / 3, reach / 3, reach / 750)

        def when(a, b, form):
            return least(tries, [np.abs(shape([m, 1e6, *form], a) - b).sum() for m in tries])
        names, drawn = np.unique(night), []
        for _ in range(draws):
            rows = np.concatenate([np.flatnonzero(night == x) for x in rng.choice(names, len(names))])
            drawn.append(when(tt[rows], oo[rows], shapes[rng.integers(len(shapes))]))
        at, edge = when(tt, oo, best[2:])
        if np.mean([edge] * draws + [e for _, e in drawn]) > 0.05:
            continue
        out.append((int(n), float(at), max(float(np.std([m for m, _ in drawn])), reach / 750)))
    return out


def explained(t, off, period, widths, least):
    """(faded measurements caught, all the faded ones, normal ones in the same places) when the light is folded on a period and two eclipses of those
    widths (days, at half depth) are put where they catch the most. `least` is the fading, in magnitudes, that counts."""
    phase, down, left, caught, normal = (t / period) % 1, off >= least, off >= least, 0, 0
    places = np.unique(np.round(phase[down], 5))
    for width in sorted(widths, reverse=True):
        half = width / 2 / period
        inside = [np.abs((phase[left] - x + 0.5) % 1 - 0.5) <= half for x in places]
        best = places[int(np.argmax([i.sum() for i in inside]))]
        mine = np.abs((phase - best + 0.5) % 1 - 0.5) <= half
        caught, normal, left = caught + int((mine & left).sum()), normal + int((mine & ~down).sum()), left & ~mine
    return caught, int(down.sum()), normal


def line(events):
    """((middle of turn 0, period), their covariance) from the eclipses' own times; the errors are widened if the times disagree by more than them."""
    n, at, error = (np.array(x, float) for x in zip(*events))
    a = np.stack([np.ones(len(n)), n], 1) / error[:, None]
    cov = np.linalg.inv(a.T @ a)
    best = cov @ a.T @ (at / error)
    free = len(n) - 2
    worse = (((at - best[0] - best[1] * n) / error) ** 2).sum() / free if free else 1.0
    return best, cov * max(1.0, worse)


def shared(events, period, error, draws, seed=5):
    """Draws of (middle of turn 0, period) for an eclipse whose period and its error come from the pair's other eclipse."""
    rng = np.random.default_rng(seed)
    n, at, off = (np.array(x, float) for x in zip(*events))
    periods = rng.normal(period, error, draws)
    each = at + rng.normal(0, off, (draws, len(n))) - n * periods[:, None]
    return np.stack([np.average(each, axis=1, weights=1 / off ** 2), periods], 1)


def second(t, off, middle, period, draws=200, seed=1, profile=False):
    """(fit, draws) of (middle, depth, half the whole, half the flat part) of one eclipse of a pair, its period held. Whole eclipses are drawn.
    With `profile`, each fit, the draws' too, is settled by profiled(), and the depths that fit about as well come third."""
    from scipy.optimize import least_squares
    away = (t - middle + period / 2) % period - period / 2
    k = np.abs(away) < NEAR
    away, off, turn = away[k], off[k], np.round((t[k] - middle) / period)

    low, high, scale = (-0.5, 0.02, 0.05, 0), (0.5, 3, 1, 0.99), (0.05, 0.1, 0.1, 0.3)

    def fit(x, y, starts):
        p = min((least_squares(lambda p: shape([p[0], 1e6, p[1], p[2], p[2] * p[3]], x) - y, s, bounds=(low, high), loss="soft_l1",
                               f_scale=0.05, x_scale=scale) for s in starts), key=lambda r: r.cost).x
        depths = None
        if profile:
            p, depths = profiled(lambda q: shape([q[0], 1e6, q[1], q[2], q[2] * q[3]], x) - y, p, low, high, scale, 1)
        return np.array([*p[:3], p[2] * p[3]]), depths
    wide = [(m, 0.4, h, f) for m in (-0.1, 0, 0.1) for h in (0.1, 0.15, 0.25) for f in (0.02, 0.4)]
    best, depths = fit(away, off, wide)
    rng, names, others = np.random.default_rng(seed), np.unique(turn), []
    for _ in range(draws):
        rows = np.concatenate([np.flatnonzero(turn == n) for n in rng.choice(names, len(names))])
        others.append(fit(away[rows], off[rows], wide)[0])
    shift = np.array([middle, 0, 0, 0])
    return (best + shift, np.array(others) + shift, depths) if profile else (best + shift, np.array(others) + shift)


def from_earth(mjd, ra, dec):
    """(MJD in UTC as seen from Earth, HJD in UTC) of a time given as BJD - 2400000.5 in TDB."""
    from astropy import units
    from astropy.coordinates import EarthLocation, SkyCoord
    from astropy.time import Time
    from astropy.utils import iers
    iers.conf.auto_download, iers.conf.iers_degraded_accuracy = False, "warn"
    star, middle = SkyCoord(ra * units.deg, dec * units.deg), EarthLocation.from_geocentric(0, 0, 0, units.m)
    there = Time(mjd, format="mjd", scale="tdb", location=middle)
    here = there
    for _ in range(3):
        here = there - here.light_travel_time(star, "barycentric")
    return float(here.utc.mjd), float((here.utc + here.light_travel_time(star, "heliocentric")).jd)


def clock(mjd):
    return (datetime.datetime(1858, 11, 17) + datetime.timedelta(days=float(mjd))).strftime("%d %b %Y %H:%M")


def main():
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("source_id")
    ask.add_argument("--period", type=float, required=True)
    ask.add_argument("--middle", type=float, required=True, help="MJD of one eclipse")
    ask.add_argument("--from", dest="start", type=float, required=True, help="MJD from which to say the next ones")
    ask.add_argument("--reach", type=float, default=NEAR, help="days either side of mid-eclipse to fit, for eclipses that last days")
    ask.add_argument("--orbit", type=float, nargs=2, metavar=("DAYS", "ERROR"), help="with --reach: the period, from the pair's other eclipse")
    a = ask.parse_args()
    t, off = measurements(a.source_id)
    best, others = timed(t, off, (a.middle, a.period), reach=a.reach)
    ra, dec = (float(gaia(f"SELECT ra, dec FROM gaiadr4.gaia_source WHERE source_id={int(a.source_id)}")[0][c]) for c in ("ra", "dec"))
    spread = others.std(axis=0)
    if not spread[[0, 3]].all():
        raise SystemExit("the fit never moved: too few measurements on the way in and out")
    if a.reach != NEAR:
        events = alone(t, off, best, others[:, 2:], a.reach)
        for n, (what, due, seen) in windows(t, off, best, a.reach).items():
            what = "seen, but its time is not fixed by its nights" if what == "seen" and n not in [e[0] for e in events] else what
            print(f"  eclipse {n}: {what} ({due} nights due half faded, {seen} seen so)")
        for event in events:
            print("  eclipse %d by itself: BJD - 2400000.5 = %.2f +- %.2f" % event)
        if len(events) < (1 if a.orbit else 2):
            raise SystemExit("too few eclipses seen well enough: give the other eclipse's period with --orbit")
        if a.orbit:
            others[:, :2] = shared(events, *a.orbit, len(others))
            best[:2] = others[:, 0].mean(), a.orbit[0]
        else:
            best[:2], cov = line(events)
            others[:, :2] = np.random.default_rng(5).multivariate_normal(best[:2], cov, len(others))
        spread = others.std(axis=0)
    print(f"{len(t)} measurements, MJD {t[0]:.0f} to {t[-1]:.0f}")
    print(f"  epoch, HJD (UTC): {from_earth(best[0], ra, dec)[1]:.4f}")
    for name, value, error in zip(("middle, BJD (TDB) - 2400000.5", "period, days", "depth, mag", "half of the whole, days", "half of the flat part, days"), best, spread):
        print(f"  {name}: {value:.5f} +- {error:.5f}")
    for odd in (0, 1):
        turn = np.round((t - best[0]) / best[1]).astype(int)
        floor = (np.abs(t - best[0] - turn * best[1]) < max(best[4], 0.05)) & (turn % 2 == odd)
        print(f"  {'odd' if odd else 'even'} eclipses: {floor.sum()} measurements at the floor, median {np.median(off[floor]):.3f} mag, scatter {np.std(off[floor]):.3f}") if floor.any() else None
    for row in early_or_late(t, off, best) if a.reach == NEAR else ():
        print("  about MJD %d: %d measurements over 0.2 mag down, late by %.3f +- %.3f days" % row)
    first = int(np.ceil((a.start - best[0]) / best[1]))
    for n in range(first, first + 5):
        error = (others[:, 0] + n * others[:, 1]).std()
        middle = from_earth(best[0] + n * best[1], ra, dec)[0]
        print(f"  next: {clock(middle)} UTC +- {error * 24:.1f} hours; begins {clock(middle - best[3])}, ends {clock(middle + best[3])}")


if __name__ == "__main__":
    main()
