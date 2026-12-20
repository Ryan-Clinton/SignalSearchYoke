"""What could have crossed the giant 4474736351929729024 in April and May 2017? (docs/gaia-fades.md)

    python tools/gaia_crossing.py VELOCITIES.json      [[MJD], [km/s], [error]] as gaia_velocity.velocities() gives them

The giant's size comes from its light: Gaia's distance, reddening and temperature. An opaque round body then crosses it in a straight line at a steady
speed. Every size, speed and height of crossing that fits the nights of the fade is drawn (Metropolis), for a dark body and for a star that shines as
brightly, area for area, as the giant. The speed and the giant's own velocities then say how heavy it can be.
"""
import json
import sys

import numpy as np

from gaia_rare import gaia, measurements

STAR = "4474736351929729024"
PARALLAX, ERROR = 0.5005 + 0.0481, 0.0079     # milliarcseconds, with Gaia's own tentative bias taken off
G, REDDENED, HOT, GRAVITY = 11.349, 0.207, 4654.0, 2.29        # G, E(BP-RP), kelvin, log g
TO_G, WARMTH = 1.89, -0.23      # the fall in G for that reddening, and what G misses of all the light at that temperature
SUN = 695700.0                  # km
WINDOW = (57800, 57940)
MIDDLE = 57868.0
MASSES = (0.01, 0.1, 0.3, 0.5, 1, 2.3)
FLOOR = 0.015                   # magnitudes, for what the errors leave out
STEPS, KEEP = 120_000, 30_000
PULL = 887.0                    # (km/s)^2 AU per Sun


def giant():
    """(radius in Suns, mass in Suns)."""
    away = 1000 / PARALLAX
    bright = G - TO_G * REDDENED - 5 * np.log10(away / 10) + WARMTH
    radius = np.sqrt(10 ** (0.4 * (4.74 - bright))) * (5772 / HOT) ** 2
    return radius, 10 ** (GRAVITY - 4.438) * radius ** 2


def covered(d, r):
    """The share of a disc of radius 1 hidden by one of radius r whose middle is d away."""
    d = np.maximum(d, 1e-9)
    a = np.arccos(np.clip((d * d + 1 - r * r) / (2 * d), -1, 1))
    b = np.arccos(np.clip((d * d + r * r - 1) / (2 * d * r), -1, 1))
    lens = a + r * r * b - 0.5 * np.sqrt(np.maximum((-d + 1 + r) * (d + 1 - r) * (d - 1 + r) * (d + 1 + r), 0))
    return np.where(d >= 1 + r, 0.0, np.where(d <= abs(1 - r), min(1.0, r * r), lens / np.pi))


def light(p, t, shines):
    """Magnitudes lost: p is the middle, the log of the speed in the giant's radii a day, the height of the crossing, and the log of the body's radius in the giant's."""
    r = np.exp(p[3])
    lost = covered(np.hypot(p[2], (t - p[0]) * np.exp(p[1])), r) / (1 + shines * r * r)
    return -2.5 * np.log10(np.maximum(1 - lost, 1e-4))


def drawn(t, m, e, shines, seed=1):
    """(draws, least chi squared)."""
    def chi(p):
        if not (0 <= p[2] <= 1 + np.exp(p[3]) and -4 < p[1] < 2 and np.log(0.05) < p[3] < np.log(20)):
            return np.inf
        return float((((light(p, t, shines) - m) / e) ** 2).sum())
    r, best = np.random.default_rng(seed), None
    for _ in range(20_000):
        p = np.array([r.uniform(57862, 57874), r.uniform(-3.5, 0), r.uniform(0, 2), r.uniform(np.log(0.5), np.log(5))])
        c = chi(p)
        if best is None or c < best[0]:
            best = c, p
    size, (c, p), out, least = np.array([0.3, 0.1, 0.1, 0.1]), best, [], best[0]
    for k in range(STEPS):
        new = p + size * r.normal(size=4) * r.choice([0.1, 0.5, 1.5])
        cn = chi(new)
        if cn < c or r.random() < np.exp((c - cn) / 2):
            p, c = new, cn
        least = min(least, c)
        if k >= STEPS - KEEP * 3 and k % 3 == 0:
            out.append(p)
    return np.array(out), least


def straight(d, v, s, slope):
    """(chi squared, change a year, its error) of a velocity that is steady or changes evenly."""
    x = np.c_[np.ones(len(d)), (d - MIDDLE) / 365.25][:, :1 + slope] / s[:, None]
    p, *_ = np.linalg.lstsq(x, v / s, rcond=None)
    return float(((x @ p - v / s) ** 2).sum()), float(p[-1]), float(np.sqrt(np.linalg.inv(x.T @ x)[-1, -1]))


def carried(d, m, giant_mass, speed, e, w):
    """The giant's velocity (km/s, away from us) at the days d, were a body of mass m in front of it at MIDDLE and crossing at this speed."""
    both, f0 = giant_mass + m, np.pi / 2 - w
    a = PULL * both * (1 + e * np.cos(f0)) ** 2 / speed ** 2 / (1 - e * e)
    turn = 2 * np.pi / (365.25 * np.sqrt(a ** 3 / both))
    e0 = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(f0 / 2))
    mean = e0 - e * np.sin(e0) + turn * (d - MIDDLE)
    x = mean + e * np.sin(mean)
    for _ in range(60):
        x = x - (x - e * np.sin(x) - mean) / (1 - e * np.cos(x))
    f = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(x / 2), np.sqrt(1 - e) * np.cos(x / 2))
    return np.sqrt(PULL / (both * a * (1 - e * e))) * m * (np.cos(f + w) + e * np.cos(w))


def pulled(d, v, s, m, giant_mass, speeds, most):
    """(the least chi squared of any orbit up to this oval, (its eccentricity, size in AU and period in years))."""
    best = None
    for q in np.linspace(speeds[0], speeds[2], 5):
        for e in np.arange(0, most + 0.01, 0.1) if most else (0.0,):
            for w in np.arange(0, 2 * np.pi, np.pi / 18) if e else (0.0,):
                c = straight(d, v - carried(d, m, giant_mass, q, e, w), s, 0)[0]
                if best is None or c < best[0]:
                    a = PULL * (giant_mass + m) * (1 + e * np.sin(w)) ** 2 / q ** 2 / (1 - e * e)
                    best = c, (e, a, np.sqrt(a ** 3 / (giant_mass + m)))
    return best


def main(path):
    speeds = {}
    radius, mass = giant()
    print(f"the giant: {radius:.1f} Suns across its radius, {mass:.1f} Suns of mass")
    t, m, e = [], [], []
    for a, b, c in (measurements(int(STAR), errors=True), gaia(STAR)):
        k = (a > WINDOW[0]) & (a < WINDOW[1])
        visit = np.round(a[k] * 4)                             # what was taken within six hours is one
        for v in np.unique(visit):
            j = visit == v
            t.append(a[k][j].mean())
            m.append(np.median(b[k][j]))
            e.append(np.hypot(np.median(c[k][j]) / np.sqrt(j.sum()), FLOOR))
    t, m, e = map(np.array, (t, m, e))
    print(f"{len(t)} nights and passes between MJD {WINDOW[0]} and {WINDOW[1]}; the faint ones:", [(round(float(a), 1), round(float(b), 3)) for a, b in sorted(zip(t, m)) if b > 0.05])
    for name, shines in (("a dark body", 0), ("a star as bright for its size as the giant", 1)):
        p, least = drawn(t, m, e, shines)
        size, speed = np.exp(p[:, 3]) * radius, np.exp(p[:, 1]) * radius * SUN / 86400
        lasts = 2 * np.sqrt(np.maximum((1 + np.exp(p[:, 3])) ** 2 - p[:, 2] ** 2, 0)) / np.exp(p[:, 1])
        orbit = PULL * 2 * mass / speed ** 2                   # a round orbit, the body as heavy as the giant
        years = np.sqrt(orbit ** 3 / (2 * mass))
        print(f"{name}: least chi squared {least:.1f} of {len(t) - 4}")
        for what, x, unit in (("radius", size, "Suns"), ("speed across", speed, "km/s"), ("first to last touch", lasts, "days"), ("a round orbit at that speed, if as heavy as the giant", orbit, "AU"), ("its period", years, "years")):
            print(f"   {what}: {np.percentile(x, 50):.3g} ({np.percentile(x, 2.5):.3g} to {np.percentile(x, 97.5):.3g}) {unit}")
        speeds[name] = np.percentile(speed, [2.5, 50, 97.5])
    d, v, s = map(np.array, json.load(open(path, encoding="utf-8")))
    flat, steady = straight(d, v, s, 0), straight(d, v, s, 1)
    print(f"{len(d)} velocities: chi squared {flat[0]:.0f} for a steady one, {steady[0]:.0f} for one that changes evenly, by {steady[1]:+.2f} +- {steady[2]:.2f} km/s a year (plus is away from us)")
    print("a body in front pulls the giant towards us. Chi squared of the velocities with that pull and nothing else:")
    for name, some in speeds.items():
        for m in MASSES:
            (a, _), (b, how) = pulled(d, v, s, m, mass, some, 0), pulled(d, v, s, m, mass, some, 0.9)
            print(f"  {name}, {m:g} Suns: {a:.0f} on a round orbit, {b:.0f} on the best of any (oval {how[0]:.1f}, {how[1]:.0f} AU across, {how[2]:.0f} years)")


if __name__ == "__main__":
    main(sys.argv[1])
