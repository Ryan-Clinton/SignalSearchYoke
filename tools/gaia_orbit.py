"""Was a star's unseen companion in front of it when it faded? Gaia DR4's orbit
for one star, drawn many times from its errors and how they go together.

    python tools/gaia_orbit.py 5888663397135458688 58375 --dimming 0.031

Gaia sees the orbit of the light's centre, not which of the two stars is nearer,
so both crossings are given. The companion's mass is for one that gives no
light; a companion that shines is heavier or the orbit of the two is wider. The
orbit's errors are taken as normal, which is rough for a period as long as the
survey, so the dates are rough too. Last: how far the light's centre could move
if the fading were all in one of the two stars, beside the orbit's size.
"""
import argparse

import numpy as np

from gaia_rank import ask

NAMES = ("ra", "dec", "parallax", "pmra", "pmdec", "period", "t_periastron", "eccentricity", "inclination", "arg_periastron",
         "pos_ascending_node", "semi_major_axis")
EPOCH = 57936.0                 # MJD of J2017.5, from which DR4's times of closest approach are counted


def crossing(period, closest, e, argument, degrees, near):
    """The date nearest `near` when the companion is `degrees` (90 or 270) round from the sky's plane."""
    true = np.radians(degrees - argument)
    ecc = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(true / 2))
    at = EPOCH + closest + period * (ecc - e * np.sin(ecc)) / (2 * np.pi)
    return at + np.round((near - at) / period) * period


def dark_mass(own, size_au, years):
    """The mass, in Suns, of a companion without light that swings a star of `own` Suns round an orbit of that size."""
    low, high = np.zeros_like(size_au), np.full_like(size_au, 100.0)
    for _ in range(60):
        m = (low + high) / 2
        big = m ** 3 / (own + m) ** 2 > size_au ** 3 / years ** 2
        low, high = np.where(big, low, m), np.where(big, m, high)
    return (low + high) / 2


def main():
    args = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    args.add_argument("source_id")
    args.add_argument("mjd", type=float)
    args.add_argument("--dimming", type=float, default=0.03, help="share of the light lost")
    args.add_argument("--within", type=float, default=60)
    a = args.parse_args()
    r = ask(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id={int(a.source_id)}")[0]
    own = float(ask(f"SELECT m1 FROM gaiadr4.nss_masses WHERE source_id={int(a.source_id)}")[0]["m1"])
    together = np.eye(len(NAMES))
    upper = [(i, j) for j in range(len(NAMES)) for i in range(j)]              # column by column, as the table says
    for (i, j), c in zip(upper, map(float, r["correlations"].strip("()").split(",")), strict=True):
        together[i, j] = together[j, i] = c
    values, turns = np.linalg.eigh(together)
    rng = np.random.default_rng(1)
    drawn = rng.normal(size=(200000, len(NAMES))) @ (turns * np.sqrt(np.clip(values, 0, None))).T
    x = {n: float(r[n]) + float(r[f"{n}_error"]) * drawn[:, k] for k, n in enumerate(NAMES)}
    ok = (x["period"] > 0) & (x["eccentricity"] >= 0) & (x["eccentricity"] < 0.95) & (x["semi_major_axis"] > 0) & (x["parallax"] > 0)
    x = {n: v[ok] for n, v in x.items()}
    print(f"goodness of fit {float(r['gof']):.2f}, significance {float(r['significance']):.1f}, flags {r['flags']}, {ok.mean():.0%} of draws are orbits")
    for degrees in (90, 270):
        at = crossing(x["period"], x["t_periastron"], x["eccentricity"], x["arg_periastron"], degrees, a.mjd)
        print(f"crossing at {degrees}: MJD {np.percentile(at, [2.5, 50, 97.5]).round()}, within {a.within:.0f} days of {a.mjd:.0f} in "
              f"{(np.abs(at - a.mjd) <= a.within).mean():.0%} of draws; {2 * a.within / float(r['period']):.0%} for any date at all")
    years, seen = x["period"] / 365.25, x["semi_major_axis"] / x["parallax"]
    mass = dark_mass(own, seen, years)
    apart = ((own + mass) * years ** 2) ** (1 / 3)
    for what, v in (("companion's mass without light, Suns", mass), ("between the two, au", apart),
                    ("from the star's centre at a crossing, au", apart * np.abs(np.cos(np.radians(x["inclination"]))))):
        print(f"{what}: {np.percentile(v, [16, 50, 84]).round(2)}")
    print(f"the fading can move the light's centre {a.dimming * np.median(apart * x['parallax']):.2f} mas; the orbit is {float(r['semi_major_axis']):.2f} mas")


if __name__ == "__main__":
    main()
