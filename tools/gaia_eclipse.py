"""When an eclipsing star next fades, from ASAS-SN's years of nights, and whether its eclipses drift early or late.

    python tools/gaia_eclipse.py 1827796970057388416 --period 19.5757 --middle 58718.9 --from 61393

Needs docs/environments/gaia-ground-windows.txt. `--period` and `--middle` are a first guess (Gaia's light curve gives them).
One shape is fitted to every eclipse: straight in and out with a flat floor between. The errors come from fitting
again to the eclipses drawn at random with repeats, whole eclipses at a time. A third star would carry the pair to and
fro, and its eclipses would come early and late: each few years' are timed apart to see. Times are at the
Sun's centre (BJD), within 8.4 minutes of a clock on Earth.
"""
import argparse
import datetime

import numpy as np

from gaia_ground import ERROR, LEAST, OUT, nights

NEAR = 1.0                      # days either side of mid-eclipse that are fitted
DRAWS = 300


def measurements(star):
    """(MJD, magnitudes from the usual) of every good measurement, each camera and band on its own usual."""
    import pandas as pd
    from asassnV3 import Client
    nights(star, Client())                                        # keeps the answer
    d = pd.read_csv(OUT / "ground" / f"{star}.csv")
    d = d[(d.quality == 0) & (d.flux > 0) & (d.flux_err < ERROR * d.flux)]
    parts = [(x.bjd.to_numpy() - 2400000.5, -2.5 * np.log10(x.flux / x.flux.median()).to_numpy()) for _, x in d.groupby(["camera", "field", "band"]) if len(x) >= LEAST]
    t, off = (np.concatenate(x) for x in zip(*parts))
    k = np.argsort(t)
    return t[k], off[k]


def shape(p, t):
    """Magnitudes lost at t: p is the middle, the period, the depth, and half the whole and the flat parts' lengths in days."""
    middle, period, depth, whole, flat = p
    away = np.abs((t - middle + period / 2) % period - period / 2)
    return depth * np.clip((whole - away) / max(whole - flat, 1e-3), 0, 1)


def fitted(t, off, guess, reach=NEAR):
    """The shape nearest the measurements within `reach` days of mid-eclipse, which is also the longest an eclipse may last each way."""
    from scipy.optimize import least_squares
    middle, period = guess[:2]
    low, high = [middle - 0.5 * reach, period - 0.02 * reach, 0.01, 0.05, 0.0], [middle + 0.5 * reach, period + 0.02 * reach, 5.0, reach, reach]
    near = np.abs((t - middle + period / 2) % period - period / 2) < reach
    t, off = t[near], off[near]
    starts = [(middle + a * reach, period, 0.5, w * reach, w * reach / 2) for a in ((-0.15, 0, 0.15) if reach == NEAR else np.linspace(-0.3, 0.3, 13)) for w in ((0.2, 0.35) if reach == NEAR else (0.2, 0.3, 0.4, 0.5))] if len(guess) == 2 else [guess]
    got = [least_squares(lambda p: shape(p, t) - off, np.clip(s, np.array(low) + 1e-6, np.array(high) - 1e-6), bounds=(low, high), loss="soft_l1", f_scale=0.05,
                         x_scale=[0.05 * reach, 0.001 * reach, 0.1, 0.1 * reach, 0.1 * reach]) for s in starts]
    return min(got, key=lambda r: r.cost).x


def timed(t, off, guess, draws=DRAWS, seed=1, reach=NEAR):
    """The fit, and one from each random draw of whole eclipses; of whole nights where an eclipse lasts for days, since few are then seen."""
    best = fitted(t, off, guess, reach)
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
        others.append(fitted(t[k], off[k], best, reach))
    return best, np.array(others)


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
            tries.append(late[np.argmin([np.abs(shape([best[0] + x, *best[1:]], t[rows]) - off[rows]).sum() for x in late])])
        out.append((round(float(t[mine].mean())), int(((np.abs(off[mine]) > 0.2)).sum()), round(float(tries[0]), 3), round(float(np.std(tries[1:])), 3)))
    return out


def clock(mjd):
    return (datetime.datetime(1858, 11, 17) + datetime.timedelta(days=float(mjd))).strftime("%d %b %Y %H:%M")


def main():
    ask = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ask.add_argument("source_id")
    ask.add_argument("--period", type=float, required=True)
    ask.add_argument("--middle", type=float, required=True, help="MJD of one eclipse")
    ask.add_argument("--from", dest="start", type=float, required=True, help="MJD from which to say the next ones")
    ask.add_argument("--reach", type=float, default=NEAR, help="days either side of mid-eclipse to fit, for eclipses that last days")
    a = ask.parse_args()
    t, off = measurements(a.source_id)
    best, others = timed(t, off, (a.middle, a.period), reach=a.reach)
    spread = others.std(axis=0)
    if not spread[[0, 3]].all():
        raise SystemExit("the fit never moved: too few measurements on the way in and out")
    print(f"{len(t)} measurements, MJD {t[0]:.0f} to {t[-1]:.0f}")
    for name, value, error in zip(("middle, MJD", "period, days", "depth, mag", "half of the whole, days", "half of the flat part, days"), best, spread):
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
        print(f"  next: {clock(best[0] + n * best[1])} UTC +- {error * 24:.1f} hours; begins {clock(best[0] + n * best[1] - best[3])}, ends {clock(best[0] + n * best[1] + best[3])}")


if __name__ == "__main__":
    main()
