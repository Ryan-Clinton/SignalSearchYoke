"""Was a star's unseen companion in front of it when it faded, and what could the
companion be? Gaia DR4's orbit for one star, drawn many times from its errors and
how they go together.

    python tools/gaia_orbit.py 5888663397135458688 58363.7 58387.4 --longest 150 --dimming 0.031

Gaia sees the orbit of the light's centre, not which of the two stars is nearer,
so both crossings are given. The orbit's errors are taken as normal, which is
rough for a period as long as the survey, so the dates are rough too.

Three companions are tried beside a star of Gaia's mass for it:
  dark      gives no light: the lightest companion that swings the light's centre
            as far as was seen. A white dwarf, say, or two faint stars close together
  ordinary  one main-sequence star no heavier than the star, with the light that
            goes with its mass: is there any at which the light's centre swings as
            far as was seen? The star is given the light of its own mass, and then
            the light it is seen to have, for it may be older or heavier
  wide      a dark one with something round it: how far out that must reach to
            cover the star for as long as the fading, beside its Roche lobe, the
            most it could hold
A companion and star that only eclipse each other do so for at most `plain
eclipse` days. Last: how far the light's centre could move if the fading were
all in one of the two stars, beside the orbit's size.
"""
import argparse

import numpy as np

from gaia_rank import ask

# the order of the correlations of an `Orbital` solution, the table's own (nss_two_body_orbit, bit_index), and the code of all twelve fitted
NAMES = ("ra", "dec", "parallax", "pmra", "pmdec", "semi_major_axis", "arg_periastron", "pos_ascending_node", "inclination", "eccentricity",
         "period", "t_periastron")
# each kind of solution read here: its parameters in the order of its correlations, and the code of all of them fitted (the manual's entry for bit_index)
ORDERS = {"Orbital": (NAMES, 8191), "AstroSpectroSB1": ((*NAMES[:9], "semi_amplitude_primary", "center_of_mass_velocity", *NAMES[9:]), 32767)}
EPOCH = 57936.375               # MJD of J2017.5, from which DR4's times of closest approach are counted
SUN_AU = 0.00465
MAIN_SEQUENCE = np.array([      # Suns, absolute G: Pecaut and Mamajek's table, version of the web page read 19 December 2026
    (0.162, 12.45), (0.23, 11.21), (0.37, 10.05), (0.44, 9.29), (0.50, 8.82), (0.57, 8.16), (0.64, 7.57), (0.70, 6.83), (0.78, 6.20),
    (0.82, 5.83), (0.88, 5.553), (0.94, 5.098), (0.98, 4.801), (1.00, 4.635), (1.06, 4.325), (1.13, 4.105), (1.21, 3.66), (1.33, 3.26)])


def spread(row):
    """(names, covariance matrix) of one solution with every parameter fitted, in the order its correlations are kept."""
    names, fitted = ORDERS.get(row["solution_type"], ((), None))
    if int(row["bit_index"]) != fitted:
        raise SystemExit(f"{row['solution_type']} solution, bit_index {row['bit_index']}: its correlations are in another order")
    together = np.eye(len(names))
    upper = [(i, j) for j in range(len(names)) for i in range(j)]              # column by column, as the table says
    for (i, j), c in zip(upper, map(float, row["correlations"].strip("()").split(",")), strict=True):
        together[i, j] = together[j, i] = c
    errors = np.array([float(row[f"{n}_error"]) for n in names])
    return names, together * errors * errors[:, None]


def draws(row, number=200000, seed=1):
    """{parameter: values} drawn from the solution's errors, those that are orbits, and the share that are."""
    names, together = spread(row)
    values, turns = np.linalg.eigh(together)
    drawn = np.random.default_rng(seed).normal(size=(number, len(names))) @ (turns * np.sqrt(np.clip(values, 0, None))).T
    x = {n: float(row[n]) + drawn[:, k] for k, n in enumerate(names)}
    ok = (x["period"] > 0) & (x["eccentricity"] >= 0) & (x["eccentricity"] < 0.95) & (x["semi_major_axis"] > 0) & (x["parallax"] > 0)
    return {n: v[ok] for n, v in x.items()}, float(ok.mean())


def crossing(period, closest, e, argument, degrees, near):
    """The date nearest `near` when the companion is `degrees` (90 or 270) round from the sky's plane."""
    true = np.radians(degrees - argument)
    ecc = 2 * np.arctan(np.sqrt((1 - e) / (1 + e)) * np.tan(true / 2))
    at = EPOCH + closest + period * (ecc - e * np.sin(ecc)) / (2 * np.pi)
    return at + np.round((near - at) / period) * period


def there(apart, e, argument, degrees, days):
    """(the two stars' distance, their speed across the sky a day) at that crossing, for an orbit whose mean distance is `apart`."""
    near = 1 + e * np.cos(np.radians(degrees - argument))
    return apart * (1 - e ** 2) / near, 2 * np.pi * apart / days / np.sqrt(1 - e ** 2) * near


def dark_mass(own, size_au, years):
    """The mass, in Suns, of a companion without light that swings a star of `own` Suns round an orbit of that size."""
    low, high = np.zeros_like(size_au), np.full_like(size_au, 100.0)
    for _ in range(60):
        m = (low + high) / 2
        big = m ** 3 / (own + m) ** 2 > size_au ** 3 / years ** 2
        low, high = np.where(big, low, m), np.where(big, m, high)
    return (low + high) / 2


def swing(own, other, share, years):
    """How far, in au, the light's centre goes round, when the companion gives `share` of the light."""
    return (own + other) ** (1 / 3) * years ** (2 / 3) * np.abs(other / (own + other) - share)


def ordinary(own, seen=None):
    """(masses, shares of the light) of main-sequence companions no heavier than the star, whose absolute G is `seen` or
    what goes with its mass."""
    masses = np.linspace(MAIN_SEQUENCE[0, 0], min(own, MAIN_SEQUENCE[-1, 0]), 200)
    light = 10 ** (-0.4 * (np.interp(masses, *MAIN_SEQUENCE.T) - (np.interp(own, *MAIN_SEQUENCE.T) if seen is None else seen)))
    return masses, light / (1 + light)


def lobe(q, apart):
    """The radius of the Roche lobe of the one that is q times the other's mass (Eggleton)."""
    return apart * 0.49 * q ** (2 / 3) / (0.6 * q ** (2 / 3) + np.log(1 + q ** (1 / 3)))


def said(what, v):
    print(f"{what}: {np.percentile(v, [16, 50, 84]).round(2)}")


def main():
    args = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    args.add_argument("source_id")
    args.add_argument("first", type=float, help="MJD of the fading's first measurement")
    args.add_argument("last", type=float)
    args.add_argument("--longest", type=float, help="days between the normal measurements round it")
    args.add_argument("--dimming", type=float, default=0.03, help="share of the light lost")
    args.add_argument("--within", type=float, default=60)
    a = args.parse_args()
    r = ask(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id={int(a.source_id)}")[0]
    masses = ask(f"SELECT m1, m1_lower, m1_upper FROM gaiadr4.nss_masses WHERE source_id={int(a.source_id)}")[0]
    own = float(masses["m1"])
    star = ask(f"SELECT phot_g_mean_mag, ag FROM gaiadr4.gaia_source WHERE source_id={int(a.source_id)}")[0]
    x, ok = draws(r)
    middle = (a.first + a.last) / 2
    print(f"goodness of fit {float(r['gof']):.2f}, significance {float(r['significance']):.1f}, flags {r['flags']}, {ok:.0%} of draws are orbits")
    years, seen = x["period"] / 365.25, x["semi_major_axis"] / x["parallax"]
    mass = dark_mass(own, seen, years)
    apart = ((own + mass) * years ** 2) ** (1 / 3)
    said("dark companion, Suns", mass)
    said("between the two on average, au", apart)
    said("its Roche lobe at their closest, au", lobe(mass / own, apart * (1 - x["eccentricity"])))
    for degrees in (90, 270):
        at = crossing(x["period"], x["t_periastron"], x["eccentricity"], x["arg_periastron"], degrees, middle)
        print(f"crossing at {degrees}: MJD {np.percentile(at, [2.5, 50, 97.5]).round()}, within {a.within:.0f} days of {middle:.0f} in "
              f"{(np.abs(at - middle) <= a.within).mean():.0%} of draws; {2 * a.within / float(r['period']):.0%} for any date at all; "
              f"one turn later {np.percentile(at + x['period'], [2.5, 50, 97.5]).round()}")
        gap, speed = there(apart, x["eccentricity"], x["arg_periastron"], degrees, x["period"])
        miss = gap * np.abs(np.cos(np.radians(x["inclination"])))
        said("  the two apart then, au", gap)
        said("  passing this far from the star's centre, au", miss)
        print(f"  a plain eclipse, two stars of 1.3 Suns' radius: {(miss < 2.6 * SUN_AU).mean():.0%} of draws, and {np.median(5.2 * SUN_AU / speed):.1f} days at most")
        for days, which in ((a.last - a.first, "at least"), (a.longest, "at most")):
            if days:
                said(f"  to cover the star for {days:.0f} days ({which} the fading) it reaches out, au", np.hypot(miss, speed * days / 2))
    absolute = float(star["phot_g_mean_mag"]) - float(star["ag"] or 0) + 5 * np.log10(float(r["parallax"]) / 100)
    print(f"the light's centre swings {np.median(seen):.2f} au; with one ordinary companion it would swing at most")
    for mass_of_star in (float(masses["m1_lower"]), own, float(masses["m1_upper"])):
        for what, light in (("the light of its mass", None), (f"the light it has (absolute G {absolute:.2f})", absolute)):
            others, shares = ordinary(mass_of_star, light)
            far = swing(mass_of_star, others, shares, 1.0)
            k = int(np.argmax(far))
            print(f"  {far[k] * np.median(years ** (2 / 3)):.2f} au, at {others[k]:.2f} Suns, for a star of {mass_of_star:.2f} with {what}: "
                  f"enough in {(seen <= far[k] * years ** (2 / 3)).mean():.1%} of draws")
    print(f"the fading can move the light's centre {a.dimming * np.median(apart * x['parallax']):.2f} mas; the orbit is {float(r['semi_major_axis']):.2f} mas")


if __name__ == "__main__":
    main()
