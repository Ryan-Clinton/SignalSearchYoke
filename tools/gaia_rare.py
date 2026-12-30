"""A star seen to fade a few times in ten years: is there a period behind it, could chance make one, and has it faded since?

    python tools/gaia_rare.py period 370895959591587712               every period from 1.5 to 1,500 days, tried on every fade
    python tools/gaia_rare.py period 370895959591587712 --chance 250  the same for made-up fades, at random and at the real ones' times of year (6 minutes)
    python tools/gaia_rare.py next 370895959591587712 550           the shapes fitted to the eclipses of that period, a verdict on each one due, and the next
    python tools/gaia_rare.py watch                                   new measurements of the stars in WATCH, and any fade among them

Needs docs/environments/gaia-ground-windows.txt. Measurements: ASAS-SN's nights, Gaia's light curve (kept by `gaia_north.py study`) and ZTF's.
A period fits when every fade falls in one of two eclipses no longer than `--longest` days. A contradiction is a normal measurement between
two fades of one eclipse. The best periods are then held against every eclipse due, seen or not, with the whole shape fitted to all the measurements:
observed, contradicted, too little measured, or not measured. Times are BJD (TDB) - 2400000.5 throughout, but for the forecasts, in UTC at Earth.
"""
import argparse
import collections
import io
import json
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from gaia_eclipse import by_night, measurements, shape
from gaia_ground import OUT, ask
from gaia_overlap import GAIA_MJD

SHORT, LONG = 1.5, 1500.0
EDGE = 0.05                     # days an eclipse is taken to last beyond its first and last fade: no pair goes 0.15 mag down and back within the hour
NIGHT = 0.15                    # mag: the least an ASAS-SN night must be down to count. 20 neighbours of the first star below were, by fault, on 2 of 19,937 nights; by 0.10 on 14
# ZTF's unflagged faults. On five nights 12 to 17 of 422 unrelated stars were "faint" in smeared images, and on two more 3 to 6 were through haze
SMEARED = (0.1, 3)              # ZTF's `sharp` above the star's usual by this, with `chi` this many times its usual
HAZY = 18.7                     # mag: an exposure reaching no fainter than this; 99 in 100 reach 18.9
ZTF = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"
# stars with too few fades to explain, or a period to test, and the last day looked at (MJD)
WATCH = {"370895959591587712": 61392, "4322617750005006976": 61357, "1859138579047528576": 61385}


def clean(d):
    """ZTF's measurements without its flagged ones, its smeared images and its hazy exposures."""
    d = d[d.catflags == 0]
    d = d[d.groupby("oid").mag.transform("size") >= 15]
    usual = d.groupby("oid")[["sharp", "chi"]].transform("median")
    return d[~((d.sharp > usual.sharp + SMEARED[0]) & (d.chi > SMEARED[1] * usual.chi)) & (d.limitmag > HAZY)]


def ztf(star, fresh=False, at=None):
    """(times, magnitudes from the usual, errors) of ZTF's sound measurements (`clean`), each field, filter and detector on its own usual. `at`: its (ra, dec), if known."""
    import pandas as pd
    import requests
    path = OUT / "ground" / f"ztf-{star}.csv"
    ra, dec = at or place(star)
    if fresh or not path.exists():
        for k in range(3):
            try:
                got = requests.get(ZTF, params={"POS": f"CIRCLE {ra:.6f} {dec:.6f} 0.0005", "FORMAT": "CSV"}, timeout=90)
                why = f"ZTF answered {got.status_code}"
                if got.ok and got.text.startswith("oid"):
                    path.write_text(got.text, encoding="utf-8")
                    break
            except requests.RequestException as e:
                why = f"ZTF: {type(e).__name__}"
            time.sleep(3 * 2 ** k)
        else:
            if not path.exists():
                raise SystemExit(why)
            print(f"  {star}: {why}; the measurements kept from before are used")
    d = pd.read_csv(io.StringIO(path.read_text(encoding="utf-8")))
    d = clean(d)
    if not len(d):
        return np.empty(0), np.empty(0), np.empty(0)
    return at_the_sun(d.mjd.to_numpy() + d.exptime.to_numpy() / 2 / 86400, ra, dec), (d.mag - d.groupby("oid").mag.transform("median")).to_numpy(), d.magerr.to_numpy()


def place(star):
    r = ask(f"SELECT ra, dec FROM gaiadr4.gaia_source WHERE source_id={int(star)}")[0]
    return float(r["ra"]), float(r["dec"])


def at_the_sun(mjd, ra, dec):
    """BJD (TDB) - 2400000.5, the clock ASAS-SN keeps, of times in UTC at Earth. The observatory is taken as Earth's centre: 0.02 seconds."""
    from astropy import units
    from astropy.coordinates import EarthLocation, SkyCoord
    from astropy.time import Time
    from astropy.utils import iers
    iers.conf.auto_download, iers.conf.iers_degraded_accuracy = False, "warn"
    here = Time(mjd, format="mjd", scale="utc", location=EarthLocation.from_geocentric(0, 0, 0, units.m))
    return (here.tdb + here.light_travel_time(SkyCoord(ra * units.deg, dec * units.deg), "barycentric")).mjd


CURVES = [Path(p) for p in os.environ.get("SSY_GAIA_CURVES", "").split(os.pathsep) if p] + [OUT / "fades" / "curves"]
# folders of Gaia's curves, kept by gaia_fades.py: a step on another folder's stars names its own first in SSY_GAIA_CURVES, which
# reaches the worker processes too (on Windows they import this module afresh)


def gaia(star):
    """(times, magnitudes from the usual, errors) of Gaia's light curve, its own clock (TCB) put on ASAS-SN's. Only what `gaia_curves.py` trusts."""
    from astropy.time import Time

    from gaia_curves import BAD_DAYS, sound
    kept = OUT / "north" / "studied.json"
    known = json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else {}
    path = next((c / f"{star}.parquet" for c in CURVES if (c / f"{star}.parquet").exists()), CURVES[-1] / f"{star}.parquet")
    if star in known:
        curve = np.array(known[star]["curve"])
    elif path.exists():
        import pyarrow.parquet as pq
        got = pq.read_table(path)
        curve = np.stack([got[c].to_numpy(zero_copy_only=False).astype(float) for c in ("g_obs_time", "g_mag", "g_n_obs", "g_flux_over_error")], 1)
        curve = curve[np.isfinite(curve).all(1)]
    else:
        curve = np.empty((0, 4))
    if not len(curve):
        return np.empty(0), np.empty(0), np.empty(0)
    curve = curve[~((curve[:, 0] >= BAD_DAYS[0]) & (curve[:, 0] <= BAD_DAYS[1]))]
    curve = curve[sound(*curve[:, 1:4].T)]
    return Time(curve[:, 0] + GAIA_MJD, format="mjd", scale="tcb").tdb.mjd, curve[:, 1] - np.median(curve[:, 1]), 1.0857 / curve[:, 3]


def seen(star, where=None, surveys=False):
    """(times of the fades, how deep, times of normal measurements, (every measurement's time, depth and error)). ASAS-SN's are by the night. All are BJD (TDB) - 2400000.5.
    With `surveys`, a fifth item: each measurement's survey, in the order of the fourth."""
    parts, names = [], []
    try:
        t, off, error = measurements(star, errors=True)
    except ValueError:                                         # no camera of ASAS-SN's has enough of it; the other surveys may
        t = []
    if len(t):
        at, down, many = by_night(t, off)
        usual = 1.4826 * np.median(np.abs(down))
        each = np.array([np.median(error[np.floor(t) == n]) for n in np.floor(at)]) / np.sqrt(many)
        k = many >= 2
        parts.append((at[k], down[k], np.hypot(each[k], 0.01), max(NIGHT, 5 * usual), 2.5 * usual))
        names.append("ASAS-SN")
    try:
        zt = ztf(star, at=where)
    except SystemExit as why:                                  # ZTF not answering, and nothing kept from before: the other surveys go on, and it is said
        print(f"  {star}: {why}; ZTF left out", flush=True)
        zt = (np.empty(0), np.empty(0), np.empty(0))
    for (x, y, e), least, name in ((gaia(star), 0.04, "Gaia"), (zt, 0.2, "ZTF")):
        if len(x):
            usual = max(0.004, 1.4826 * np.median(np.abs(y)))
            parts.append((x, y, np.hypot(e, usual), max(least, 8 * usual), 2.5 * usual))
            names.append(name)
    fades = [np.concatenate(x) for x in zip(*((x[y > deep], y[y > deep]) for x, y, _, deep, _ in parts))]
    order = np.argsort(fades[0])
    every = tuple(np.concatenate([p[i] for p in parts]) for i in range(3))
    out = fades[0][order], fades[1][order], np.concatenate([x[np.abs(y) < flat] for x, y, _, _, flat in parts]), every
    return (*out, np.concatenate([[n] * len(p[0]) for n, p in zip(names, parts)])) if surveys else out


def groups(fades, period, longest):
    """[(first, length)] of the eclipses that the folded fades fall in, or None if one would be too long."""
    z = np.sort((fades - fades[0]) / period % 1 * period)
    cut = np.flatnonzero(np.diff(np.r_[z, z[0] + period]) > longest)
    if not len(cut):
        return None
    starts = z[(cut + 1) % len(z)]
    lengths = (z[np.roll(cut, -1)] - starts) % period
    return list(zip(fades[0] + starts, lengths)) if (lengths <= longest).all() else None


def fits(fades, normal, longest):
    """[(contradictions, period)], best first, of every period at which the fades fall in one or two eclipses no longer than `longest`."""
    span, out = np.ptp(np.r_[fades, normal]), []
    grow = 1 + longest / 5 / span
    periods = SHORT * grow ** np.arange(int(np.log(LONG / SHORT) / np.log(grow)) + 1)
    late = fades - fades[0]
    for some in np.array_split(periods, max(1, len(periods) // 20000)):
        place = np.sort((late / some[:, None]) % 1 * some[:, None], axis=1)
        gaps = np.diff(np.c_[place, place[:, 0] + some], axis=1)
        many, rest = (gaps > longest).sum(1), some - np.where(gaps > longest, gaps, 0).sum(1)      # what is left of the period is the eclipses' own length
        for p in some[(many > 0) & (many <= 2) & (rest <= many * longest + 1e-6)]:
            both = groups(fades, p, longest)
            if both:
                out.append((sum(int((((normal - a + EDGE) % p) < b + 2 * EDGE).sum()) for a, b in both), float(p)))
    return sorted(out)


def apart(found, number=8):
    """The best periods that differ by more than 3 in 1,000."""
    out = []
    for bad, p in found:
        if all(abs(p / q - 1) > 3e-3 for _, q in out):
            out.append((bad, p))
        if len(out) == number:
            break
    return out


def events(fades):
    """One time for each fade: measurements within 3 days are one."""
    return np.array([x.mean() for x in np.split(fades, np.flatnonzero(np.diff(fades) > 3) + 1)])


def scattered(real, normal, seasons, rng):
    """As many fades as the real ones, more than 3 days apart, on nights when the star was measured and normal; `seasons`: at the real ones' times of year.
    None where the star was measured too seldom for it."""
    nights, at = np.unique(np.floor(normal)), []
    for _ in range(50 * len(real)):
        if len(at) == len(real):
            return np.sort(at)
        near = np.abs((nights - real[len(at)] + 182.6) % 365.25 - 182.6) <= 20
        some = nights[near] if seasons else nights
        if not len(some):
            return None
        x = rng.choice(normal[np.floor(normal) == rng.choice(some)])
        if all(abs(x - y) > 3 for y in at):
            at.append(x)
    return np.sort(at) if len(at) == len(real) else None


def made_up(job):
    """The fewest contradictions any period leaves for as many fades put on nights when the star was measured and normal. It tries the first
    search only (`fits`), not the judging against a whole fitted shape, which can only add contradictions."""
    real, normal, longest, seasons, seed = job
    at = scattered(real, normal, seasons, np.random.default_rng(seed))
    if at is None:
        return None
    found = fits(at, normal[np.abs(normal[:, None] - at).min(1) > 0.35], longest)
    return found[0][0] if found else None


def fitted(t, off, error, fades, period, longest, keep=None):
    """[middle, period, then (middle,) depth, half the length and the flat share of each eclipse]: the shapes nearest every measurement, faded or not."""
    from scipy.optimize import least_squares
    both = groups(fades, period, longest)
    middles = [a + b / 2 for a, b in both]
    main = int(np.argmax([np.sum(np.abs((fades - m + period / 2) % period - period / 2) <= longest) for m in middles]))
    middles = [middles[main], *(m for i, m in enumerate(middles) if i != main)]
    near = np.any([np.abs((t - m + period / 2) % period - period / 2) < longest for m in middles], axis=0)
    if keep is not None:
        near &= keep
    x, y, e = t[near], off[near], np.hypot(error[near], 0.01)
    night = np.floor(x)
    e = e * np.sqrt([np.sum(night == n) for n in night])                     # a night counts as one, however many its measurements
    size = max(1, longest / 1.3)                                             # the guesses below are for eclipses of up to 1.3 days
    low, high = [middles[0] - size, period - 1, 0.05, 0.1, 0], [middles[0] + size, period + 1, 3, longest, 0.99]
    for m in middles[1:]:
        low, high = low + [m - size, 0.05, 0.1, 0], high + [m + size, 3, longest, 0.99]
    scale = np.array([0.1 * size, 0.02 * size, 0.1, 0.1 * size, 0.1] + [0.1 * size, 0.1, 0.1 * size, 0.1] * (len(middles) - 1))
    got = []
    for a in (-0.2 * size, 0, 0.2 * size):
        for half in (0.3 * size, 0.5 * size, 0.8 * size):
            start = [middles[0] + a, period, 0.65, half, 0.3]
            for m in middles[1:]:
                start += [m, 0.45, half, 0.3]
            got.append(least_squares(lambda p: (light(p, x) - y) / e, start, loss="soft_l1", f_scale=3, bounds=(low, high), x_scale=scale))
    return min(got, key=lambda g: g.cost).x


def eclipses(p):
    """[(middle, period, depth, half the length, half the flat part)] of each eclipse of a fit."""
    return [(p[0], p[1], p[2], p[3], p[3] * p[4]), *((p[i], p[1], p[i + 1], p[i + 2], p[i + 2] * p[i + 3]) for i in range(5, len(p), 4))]


def light(p, t):
    return sum(shape(x, t) for x in eclipses(p))


def verdicts(t, off, error, p):
    """[(which eclipse, its middle, verdict, measurements where half its depth or more is due, the surest of them in errors from what is due)] for each
    eclipse due in the years measured. "contradicted": one such measurement shows less than a quarter of the depth, with an error under an eighth of it."""
    out = []
    for which, one in enumerate(eclipses(p)):
        middle, period, depth, half, _ = one
        for n in range(int(np.ceil((t.min() - middle) / period)), int((t.max() - middle) / period) + 1):
            at = middle + n * period
            inside = np.abs(t - at) < half
            deep = inside & (shape(one, t) >= depth / 2)
            sure = deep & (error < depth / 8)
            if (inside & (off >= np.maximum(0.15, 4 * error))).any():
                what = "observed"
            elif (sure & (off < depth / 4)).any():
                what = "contradicted"
            else:
                what = "too little" if inside.any() else "not measured"
            # an eclipse both seen and refuted is refuted
            if what == "observed" and (sure & (off < depth / 4)).any():
                what = "contradicted"
            out.append(("main" if which == 0 else "other", at, what, int(deep.sum())))
    return out


def unexplained(fades, deep, p):
    """The fades, one time each, at which a fit has less than a quarter of what was seen: a fit may shrink its eclipses until they miss some."""
    return events(fades[light(p, fades) < deep / 4]) if (light(p, fades) < deep / 4).any() else np.empty(0)


def ahead(t, off, error, fades, period, longest, start, number=4):
    """(fit, the fits without each faded eclipse in turn, [(date, error)] of the main eclipses after `start`). The errors take the period as the true one of those apart."""
    best = fitted(t, off, error, fades, period, longest)
    turn, mine = np.round((t - best[0]) / best[1]), np.round((fades - best[0]) / best[1])
    main = np.abs(fades - best[0] - mine * best[1]) < longest
    others = np.array([fitted(t, off, error, fades, period, longest, turn != n) for n in np.unique(mine[main])])
    n = np.ceil((start - best[0]) / best[1]) + np.arange(number)
    dates, each = best[0] + n * best[1], others[:, :1] + n * others[:, 1:2]
    many = len(others)
    return best, others, list(zip(dates, np.sqrt((many - 1) / many * ((each - each.mean(0)) ** 2).sum(0))))


def watch():
    for star, last in WATCH.items():
        path = OUT / "ground" / f"{star}.csv"
        kept = path.read_bytes() if path.exists() else None
        path.unlink(missing_ok=True)
        try:
            ztf(star, fresh=True)
            measurements(star)
        except (Exception, SystemExit) as e:
            print(f"  {star}: not all new measurements came ({type(e).__name__})")
        if not path.exists():                                    # ASAS-SN didn't answer: the old nights stay
            if not kept:
                continue
            path.write_bytes(kept)
        fades, deep, _, (t, _, _) = seen(star)
        new = fades > last + 1
        print(f"{star}: {(t > last + 1).sum()} new nights or measurements, to MJD {t.max():.1f}; " + (", ".join(f"FADED {d:.2f} mag at {x:.2f}" for x, d in zip(fades[new], deep[new])) or "no fade"))


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("what", choices=("period", "next", "watch"))
    a.add_argument("star", nargs="?")
    a.add_argument("period", nargs="?", type=float)
    a.add_argument("--longest", type=float, default=1.3)
    a.add_argument("--chance", type=int, default=0)
    a.add_argument("--without", type=float, nargs="+", default=[], help="fades to leave out, by their times: a survey's stray nights")
    a.add_argument("--from", dest="start", type=float, default=61420)
    a = a.parse_args()
    if a.what == "watch":
        return watch()
    fades, deep, normal, (t, off, error) = seen(a.star)
    if a.without:
        stray = lambda x: np.abs(np.subtract.outer(x, a.without)).min(1) < 0.02
        fades, deep, t, off, error = fades[~stray(fades)], deep[~stray(fades)], t[~stray(t)], off[~stray(t)], error[~stray(t)]
    if a.what == "next":
        from gaia_eclipse import clock, from_earth
        best, others, dates = ahead(t, off, error, fades, a.period, a.longest, a.start)
        spread = others.std(0) * np.sqrt(len(others) - 1)
        for name, x, e in zip(("middle, BJD (TDB) - 2400000.5", "period", "depth", "half the length", "flat share", "other: middle", "depth", "half the length", "flat share"), best, spread):
            print(f"{name}: {x:.3f} +- {e:.3f}")
        print("without each eclipse in turn, the period:", others[:, 1].round(3))
        for which, at, what, many in verdicts(t, off, error, best):
            print(f"  {which} {at:.2f}: {what}, {many} measurements at half its depth or deeper")
        sky = place(a.star)
        for x, e in dates:
            print(f"next, if the period is right: {clock(from_earth(x, *sky)[0])} UTC +- {24 * e:.0f} hours")
        return
    print(f"{len(normal)} normal measurements or nights; fades: " + ", ".join(f"{x:.2f} ({d:.2f})" for x, d in zip(fades, deep)))
    best = apart(fits(fades, normal, a.longest))
    print("contradictions and period:", [(n, round(p, 2)) for n, p in best])
    for bad, p in best[:6]:
        if bad > 40:
            break
        fit = fitted(t, off, error, fades, p, a.longest)
        got = collections.Counter((which, what) for which, _, what, _ in verdicts(t, off, error, fit))
        print(f"  {p:.2f} days, every eclipse due, against the whole fitted shape: " + ", ".join(f"{which} {what} {n}" for (which, what), n in sorted(got.items()))
              + f"; fades left unexplained {len(unexplained(fades, deep, fit))}")
    if a.chance:
        real = events(fades)
        print("one time for each fade:", apart(fits(real, normal[np.abs(normal[:, None] - real).min(1) > 0.35], a.longest), 3))
        with ProcessPoolExecutor(9) as pool:
            for seasons in (False, True):
                got = [x for x in pool.map(made_up, [(real, normal, a.longest, seasons, k) for k in range(a.chance)], chunksize=4)]
                some = [x for x in got if x is not None]
                print(f"made up {'at the same times of year' if seasons else 'at random'}: {sum(x == 0 for x in some)} of {len(got)} have a period with no contradiction; the fewest in any is {min(some, default=None)}")


if __name__ == "__main__":
    main()
