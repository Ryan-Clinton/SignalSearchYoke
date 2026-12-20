"""What could have crossed the giant 4474736351929729024 in April and May 2017? (docs/gaia-fades.md)

    python tools/gaia_crossing.py

An opaque round body crosses the giant in a straight line at a steady speed. Every size, speed and height of crossing that fits the nights of the fade is
drawn (Metropolis), for a dark body, and for a star that shines as brightly, area for area, as the giant. The giant's size comes from its light, by Gaia's
distance, reddening and temperature; where both shine the light is shared between them.

How heavy can it be? A dark body swings the giant, and with it all the light there is: Gaia's velocities and its path on the sky, pass by pass, are fitted
together with the pull of a body on the same orbit. Neither says anything of a star that shines: the light's middle hardly moves where both are alike, and the
lines of two stars in one spectrum hide each other's movement. For that one the question is whether its own eclipse, half an orbit off, would have been seen.
"""
import io

import numpy as np
import requests

from gaia_fades_period import HERE
from gaia_rare import gaia, measurements

STAR = "4474736351929729024"
PARALLAX, ERROR = 0.5005 + 0.0481, 0.0079     # milliarcseconds, with Gaia's own tentative bias taken off
G, REDDENED, HOT, GRAVITY = 11.349, 0.207, 4654.0, 2.29        # G, E(BP-RP), kelvin, log g
TO_G, WARMTH = 1.89, -0.23      # the fall in G for that reddening, and what G misses of all the light at that temperature
SUN = 695700.0                  # km
WINDOW = (57800, 57940)
MIDDLE = 57868.0
MASSES = (0.1, 0.3, 0.5, 1, 2.3)
GIANTS = (1.1, 2.3, 4.0)        # Suns: the giant's own mass is known to about a factor of two
FLOOR = 0.015                   # magnitudes, for what the errors leave out
STEPS, KEEP = 120_000, 30_000
PULL = 887.0                    # (km/s)^2 AU per Sun
AU_A_DAY = 1731.457             # km/s


def giant(other=0.0):
    """(radius in Suns, mass in Suns), with a star of `other` times its radius and as hot giving some of the light."""
    away = 1000 / PARALLAX
    bright = G - TO_G * REDDENED - 5 * np.log10(away / 10) + WARMTH
    radius = np.sqrt(10 ** (0.4 * (4.74 - bright))) * (5772 / HOT) ** 2 / np.sqrt(1 + other ** 2)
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


def swung(d, speed, both, e, w):
    """How far the two are apart along the body's way across (AU), at the days d."""
    f0 = np.pi / 2 - w
    a = PULL * both * (1 + e * np.cos(f0)) ** 2 / speed ** 2 / (1 - e * e)
    e0 = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(f0 / 2))
    mean = e0 - e * np.sin(e0) + 2 * np.pi * (d - MIDDLE) / (365.25 * np.sqrt(a ** 3 / both))
    x = mean + e * np.sin(mean)
    for _ in range(60):
        x = x - (x - e * np.sin(x) - mean) / (1 - e * np.cos(x))
    f = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(x / 2), np.sqrt(1 - e) * np.cos(x / 2))
    return a * (1 - e * np.cos(x)) * np.cos(f + w), a


def table(kind):
    """Gaia's own table of one kind for the star, by DataLink, kept."""
    from astropy.io.votable import parse
    path = HERE / "crossing" / f"{STAR}_{kind}.vot"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        reply = requests.get("https://gea.esac.esa.int/data-server/data", params={"ID": f"Gaia DR4 {STAR}", "RETRIEVAL_TYPE": kind, "LINKING_PARAMETER": "SOURCE_ID", "FORMAT": "votable"}, timeout=300)
        reply.raise_for_status()
        path.write_bytes(reply.content)
    return parse(io.BytesIO(path.read_bytes())).get_first_table().to_table()


def moved():
    """The velocities Gaia calls valid: (days, km/s, errors), and how many it does not."""
    t = table("EPOCH_PARAMETERS_RVS_SINGLE")
    d, v, e = (np.ma.filled(t[c].astype(float), np.nan) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
    good = np.isfinite(d + v + e) & np.ma.filled(t["rv_validity_flag"], False) & ~np.ma.filled(t["rv_assumed_sb2"], True)
    return d[good] + 55197.0, v[good], e[good], int((~good).sum())


def path():
    """The star's place on the sky along each scan, one a pass: (days, mas, errors, the scan's angle, the share of the parallax)."""
    out = []
    for x in table("EPOCH_ASTROMETRY"):
        k = np.asarray(np.ma.filled(x["used_by_agis_al"], False), bool)
        if k.sum() < 3:
            continue
        at, e = np.asarray(x["centroid_pos_al"], float)[k], np.asarray(x["centroid_pos_error_al"], float)[k]
        out.append(((np.asarray(x["obs_time_tcb"], float)[k].mean() + x["obs_time_bary_corr"]) / 86400e9 + 55197.0, np.average(at, weights=e ** -2), np.sum(e ** -2) ** -0.5,
                    np.radians(np.mean(np.asarray(x["scan_pos_angle"], float)[k])), x["parallax_factor_al"]))
    return np.array(out).T


def evened(chi, free):
    """The error to add so that chi squared is what chance gives, the model without a companion taken as right."""
    low, high = 0.0, 10.0
    for _ in range(60):
        middle = (low + high) / 2
        low, high = (middle, high) if chi(middle) > free else (low, middle)
    return low


class Sky:
    """The path on the sky: a place, a parallax and a steady motion, and what a dark body of some swing would add."""
    def __init__(self, d, at, error, angle, factor):
        years = (d - 57936.375) / 365.25
        self.d, self.side = d, np.c_[np.sin(angle), np.cos(angle)]
        five = np.c_[self.side, factor, years[:, None] * self.side]
        self.more = evened(lambda x: self.set(five, at, np.hypot(error, x)), len(d) - 5)
        self.alone = self.set(five, at, np.hypot(error, self.more))

    def set(self, five, at, error):
        q, _ = np.linalg.qr(five / error[:, None])
        self.error, self.rest = error, lambda x: x - q @ (q.T @ x)
        self.left = self.rest(at / error)
        return float(self.left @ self.left)

    def with_body(self, swing):
        """The least chi squared over the directions on the sky, the size of the swing (mas, by day) being given."""
        two = np.c_[tuple(self.rest(swing * self.side[:, k] / self.error) for k in (0, 1))]
        turn = np.arange(0, 2 * np.pi, np.pi / 60)
        way = np.c_[np.sin(turn), np.cos(turn)]
        return self.alone + float((np.einsum("ij,jk,ik->i", way, two.T @ two, way) - 2 * way @ (two.T @ self.left)).min())


def weighed(m, giant_mass, speeds, sky, moves, most):
    """The least chi squared of velocities and path, (of both on one orbit, of the velocities alone, of the path alone), for a dark body of m Suns."""
    d, v, s = moves
    least = [np.inf] * 3
    for q in np.linspace(speeds[0], speeds[2], 5):
        for e in np.arange(0, most + 0.01, 0.1) if most else (0.0,):
            for w in np.arange(0, 2 * np.pi, np.pi / 18) if e else (0.0,):
                one = straight(d, v - carried(d, m, giant_mass, q, e, w), s, 0)[0]
                two = sky.with_body(-m / (giant_mass + m) * swung(sky.d, q, giant_mass + m, e, w)[0] * PARALLAX)
                least = [min(a, b) for a, b in zip(least, (one + two, one, two))]
    return least


def unseen(p, nights, round_only, seed=5):
    """The share of the orbits of a star that shines, for the draws p of the fade, on which neither its own eclipse nor a repeat fell where ASAS-SN would have seen it."""
    r, left, many = np.random.default_rng(seed), 0, 4000
    for q in p[r.integers(0, len(p), many)]:
        size = np.exp(q[3])
        radius, mass = giant(size)
        both, speed = mass * (1 + size ** 2), np.exp(q[1]) * radius * SUN / 86400                 # the same gravity
        e, w = (0.0, 0.0) if round_only else (r.uniform(0, 0.9), r.uniform(0, 2 * np.pi))
        f1, f2 = np.pi / 2 - w, 3 * np.pi / 2 - w
        a = PULL * both * (1 + e * np.cos(f1)) ** 2 / speed ** 2 / (1 - e * e)
        period = 365.25 * np.sqrt(a ** 3 / both)
        ecc = [2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(f / 2)) for f in (f1, f2)]
        mean = [x - e * np.sin(x) for x in ecc]
        away = (1 + e * np.cos(f1)) / (1 + e * np.cos(f2))                                          # how much further apart they are then
        height, pace = q[2] * away, speed / away / (radius * SUN / 86400)
        half = np.sqrt(max((0.8 * (1 + size)) ** 2 - height ** 2, 0)) / pace                        # the touch itself is too faint to see
        times = [(q[0] + k * period, (0.8 * (1 + size)) / np.exp(q[1])) for k in (-1, 1, 2, 3)]
        times += [(q[0] + ((mean[1] - mean[0]) / (2 * np.pi) % 1 + k) * period, half) for k in (-2, -1, 0, 1, 2)]
        left += not any(h > 0 and ((nights > t - h) & (nights < t + h)).sum() >= 2 for t, h in times)
    return left / many


def main():
    t, m, e = [], [], []
    asassn = measurements(int(STAR), errors=True)
    for a, b, c in (asassn, gaia(STAR)):
        k = (a > WINDOW[0]) & (a < WINDOW[1])
        visit = np.round(a[k] * 4)                             # what was taken within six hours is one
        for v in np.unique(visit):
            j = visit == v
            t.append(a[k][j].mean())
            m.append(np.median(b[k][j]))
            e.append(np.hypot(np.median(c[k][j]) / np.sqrt(j.sum()), FLOOR))
    t, m, e = map(np.array, (t, m, e))
    print(f"{len(t)} nights and passes between MJD {WINDOW[0]} and {WINDOW[1]}; the faint ones:", [(round(float(a), 1), round(float(b), 3)) for a, b in sorted(zip(t, m)) if b > 0.05])
    kept = {}
    for name, shines in (("a dark body", 0), ("a star as bright for its size as the giant", 1)):
        p, least = drawn(t, m, e, shines)
        ratio = np.exp(p[:, 3])
        radius, mass = giant(ratio * shines)
        speed = np.exp(p[:, 1]) * radius * SUN / 86400
        lasts = 2 * np.sqrt(np.maximum((1 + ratio) ** 2 - p[:, 2] ** 2, 0)) / np.exp(p[:, 1])
        print(f"{name}: least chi squared {least:.1f} of {len(t) - 4}")
        rows = [("the giant's own radius", radius * np.ones(len(p)), "Suns"), ("its mass", mass * np.ones(len(p)), "Suns"), ("the body's radius", ratio * radius, "Suns"), ("speed across", speed, "km/s"),
                ("first to last touch", lasts, "days")]
        if shines:
            both = mass * (1 + ratio ** 2)
            orbit = PULL * both / speed ** 2
            rows += [("a round orbit at that speed", orbit, "AU"), ("its period", np.sqrt(orbit ** 3 / both), "years")]
        for what, x, unit in rows:
            print(f"   {what}: {np.percentile(x, 50):.3g} ({np.percentile(x, 2.5):.3g} to {np.percentile(x, 97.5):.3g}) {unit}")
        kept[name] = p, np.percentile(speed, [2.5, 50, 97.5])
    nights = np.unique(np.floor(asassn[0])) + 0.5
    print(f"a star that shines: no other eclipse would have been seen on {unseen(kept[name][0], nights, True):.0%} of its round orbits, {unseen(kept[name][0], nights, False):.0%} of orbits of any oval to 0.9")
    d, v, s, bad = moved()
    more = evened(lambda x: straight(d, v, np.hypot(s, x), 0)[0], len(d) - 1)
    print(f"{len(d)} velocities, {bad} more that Gaia rejects or calls double: steady, if {more:.2f} km/s is added to their errors; " + "they change by {1:+.2f} +- {2:.2f} km/s a year".format(*straight(d, v, np.hypot(s, more), 1)))
    s, sky = np.hypot(s, more), Sky(*path())
    alone = straight(d, v, s, 0)[0], sky.alone
    print(f"{len(sky.d)} passes on the sky: steady, if {sky.more:.3f} mas is added to their errors")
    print("a dark body on an orbit. How much worse than none (chi squared): both on one orbit / the velocities alone / the path on the sky alone")
    for heavy in GIANTS:
        for m in MASSES:
            (a, b) = (weighed(m, heavy, kept["a dark body"][1], sky, (d, v, s), most) for most in (0, 0.9))
            print(f"  the giant {heavy:g} Suns, the body {m:g}: round {a[0] - sum(alone):.0f} / {a[1] - alone[0]:.0f} / {a[2] - alone[1]:.0f}; the best of any oval to 0.9 {b[0] - sum(alone):.0f} / {b[1] - alone[0]:.0f} / {b[2] - alone[1]:.0f}", flush=True)


if __name__ == "__main__":
    main()
