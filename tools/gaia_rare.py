"""A star seen to fade a few times in ten years: is there a period behind it, could chance make one, and has it faded since?

    python tools/gaia_rare.py period 370895959591587712               every period from 1.5 to 1,500 days, tried on every fade
    python tools/gaia_rare.py period 370895959591587712 --chance 250  the same for made-up fades, at random and at the real ones' times of year (6 minutes)
    python tools/gaia_rare.py next 370895959591587712 550.05 56625.4  one shape fitted to the eclipses of that period, and the next ones
    python tools/gaia_rare.py watch                                   new measurements of the stars in WATCH, and any fade among them

Needs docs/environments/gaia-ground-windows.txt. Measurements: ASAS-SN's nights, Gaia's light curve (kept by `gaia_north.py study`) and ZTF's.
A period fits when every fade falls in one of two eclipses no longer than `--longest` days. A contradiction is a normal measurement between
two fades of one eclipse. An eclipse seen once can't be contradicted, so what it adds is little.
"""
import argparse
import io
import json
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from gaia_eclipse import by_night, measurements, shape
from gaia_ground import OUT, ask
from gaia_overlap import GAIA_MJD

SHORT, LONG = 1.5, 1500.0
NIGHT = 0.15                    # mag: the least an ASAS-SN night must be down to count. 20 neighbours of the first star below were, by fault, on 2 of 19,937 nights; by 0.10 on 14
ZTF = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"
# stars with too few fades to explain, or a period to test, and the last day looked at (MJD)
WATCH = {"370895959591587712": 61392, "4322617750005006976": 61357, "1859138579047528576": 61385}


def ztf(star, fresh=False):
    """[(MJD, magnitudes from the usual)] of ZTF's unflagged measurements, each field, filter and detector on its own usual."""
    import pandas as pd
    import requests
    path = OUT / "ground" / f"ztf-{star}.csv"
    if fresh or not path.exists():
        r = ask(f"SELECT ra, dec FROM gaiadr4.gaia_source WHERE source_id={int(star)}")[0]
        for k in range(3):
            try:
                got = requests.get(ZTF, params={"POS": f"CIRCLE {float(r['ra']):.6f} {float(r['dec']):.6f} 0.0005", "FORMAT": "CSV"}, timeout=90)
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
    d = d[d.catflags == 0]
    d = d[d.groupby("oid").mag.transform("size") >= 15]
    return d.mjd.to_numpy(), (d.mag - d.groupby("oid").mag.transform("median")).to_numpy()


def seen(star):
    """(times of the fades, how deep, times of normal measurements, every measurement's time and depth)."""
    t, off = measurements(star)
    at, down, many = by_night(t, off)
    usual = 1.4826 * np.median(np.abs(down))
    parts = [(at[many >= 2], down[many >= 2], max(NIGHT, 5 * usual), 2.5 * usual)]
    kept = OUT / "north" / "studied.json"
    curve = np.array(json.loads(kept.read_text(encoding="utf-8"))[star]["curve"]) if kept.exists() else np.empty((0, 2))
    for x, y, least in ((curve[:, 0] + GAIA_MJD, curve[:, 1] - np.median(curve[:, 1]), 0.04), (*ztf(star), 0.2)):
        if len(x):
            usual = max(0.004, 1.4826 * np.median(np.abs(y)))
            parts.append((x, y, max(least, 8 * usual), 2.5 * usual))
    fades = [np.concatenate(x) for x in zip(*((x[y > deep], y[y > deep]) for x, y, deep, _ in parts))]
    order = np.argsort(fades[0])
    return fades[0][order], fades[1][order], np.concatenate([x[np.abs(y) < flat] for x, y, _, flat in parts]), np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])


def fits(fades, normal, longest):
    """[(contradictions, period)], best first, of every period at which the fades fall in one or two eclipses no longer than `longest`."""
    span, out = np.ptp(np.r_[fades, normal]), []
    grow = 1 + longest / 5 / span
    periods = SHORT * grow ** np.arange(int(np.log(LONG / SHORT) / np.log(grow)) + 1)
    late = fades - fades[0]
    for some in np.array_split(periods, max(1, len(periods) // 20000)):
        place = np.sort((late / some[:, None]) % 1 * some[:, None], axis=1)
        gaps = np.diff(np.c_[place, place[:, 0] + some], axis=1)
        for p in some[((gaps > longest).sum(1) <= 2) & ((gaps > longest).sum(1) > 0)]:
            z = np.sort((late / p) % 1 * p)
            cut = np.flatnonzero(np.diff(np.r_[z, z[0] + p]) > longest)
            starts = z[(cut + 1) % len(z)]
            lengths = (z[np.roll(cut, -1)] - starts) % p
            if (lengths <= longest).all():
                out.append((sum(int((((normal - fades[0] - a) % p) < b).sum()) for a, b in zip(starts, lengths)), float(p)))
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


def made_up(job):
    """The fewest contradictions any period leaves for as many fades put on nights when the star was measured and normal."""
    real, normal, longest, seasons, seed = job
    rng, nights, at = np.random.default_rng(seed), np.unique(np.floor(normal)), []
    while len(at) < len(real):
        near = np.abs((nights - real[len(at)] + 182.6) % 365.25 - 182.6) <= 20
        x = rng.choice(normal[np.floor(normal) == rng.choice(nights[near] if seasons else nights)])
        if all(abs(x - y) > 3 for y in at):
            at.append(x)
    at = np.sort(at)
    found = fits(at, normal[np.abs(normal[:, None] - at).min(1) > 0.35], longest)
    return found[0][0] if found else None


def ahead(t, off, period, middle, longest, start, number=4):
    """(shape, [(date, error)]) of the eclipses next after `start`. Each error is from leaving out one eclipse at a time."""
    from scipy.optimize import least_squares
    turn = np.round((t - middle) / period)
    near = np.abs(t - middle - turn * period) < longest
    t, off, turn = t[near], off[near], turn[near]

    def fit(k):
        # measurements of one night count as one night, however many
        weight = 1 / np.sqrt([np.sum(np.floor(t[k]) == n) for n in np.floor(t[k])])
        got = [least_squares(lambda p: (shape([p[0], p[1], p[2], p[3], p[3] * p[4]], t[k]) - off[k]) * weight, (middle + a, period, 0.65, w, 0.3), loss="soft_l1", f_scale=0.05,
                             bounds=((middle - 1, period - 1, 0.05, 0.1, 0), (middle + 1, period + 1, 3, longest, 0.99)), x_scale=(0.1, 0.1, 0.1, 0.1, 0.3)) for a in (-0.2, 0, 0.2) for w in (0.5, 0.8)]
        return min(got, key=lambda r: r.cost).x
    best = fit(np.ones(len(t), bool))
    faded = [n for n in np.unique(turn) if off[turn == n].max() > 0.15]
    others = np.array([fit(turn != n) for n in faded])
    n = np.ceil((start - best[0]) / best[1]) + np.arange(number)
    dates, each = best[0] + n * best[1], others[:, :1] + n * others[:, 1:2]
    return best, others, list(zip(dates, np.sqrt((len(faded) - 1) / len(faded) * ((each - each.mean(0)) ** 2).sum(0))))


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
        fades, deep, _, t, _ = seen(star)
        new = fades > last + 1
        print(f"{star}: {(t > last + 1).sum()} new nights or measurements, to MJD {t.max():.1f}; " + (", ".join(f"FADED {d:.2f} mag at {x:.2f}" for x, d in zip(fades[new], deep[new])) or "no fade"))


def main():
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("what", choices=("period", "next", "watch"))
    a.add_argument("star", nargs="?")
    a.add_argument("period", nargs="?", type=float)
    a.add_argument("middle", nargs="?", type=float)
    a.add_argument("--longest", type=float, default=1.3)
    a.add_argument("--chance", type=int, default=0)
    a.add_argument("--from", dest="start", type=float, default=61420)
    a = a.parse_args()
    if a.what == "watch":
        return watch()
    fades, deep, normal, t, off = seen(a.star)
    if a.what == "next":
        from gaia_eclipse import clock
        best, others, dates = ahead(t, off, a.period, a.middle, a.longest, a.start)
        for name, x, e in zip(("middle, MJD", "period", "depth", "half the length", "flat share"), best, others.std(0) * np.sqrt(len(others) - 1)):
            print(f"{name}: {x:.3f} +- {e:.3f}")
        print("without each eclipse in turn, the period:", others[:, 1].round(3))
        for x, e in dates:
            print(f"next: {clock(x)} +- {24 * e:.0f} hours")
        return
    print(f"{len(normal)} normal measurements or nights; fades: " + ", ".join(f"{x:.2f} ({d:.2f})" for x, d in zip(fades, deep)))
    print("contradictions and period:", [(n, round(p, 2)) for n, p in apart(fits(fades, normal, a.longest))])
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
