"""Could the heavy companion of 2228172687493835392 be two ordinary stars in a close pair? Two tests of their light, fixed on 22 December 2026 before any of it was read.

    python tools/gaia_hidden_pair.py [SOURCE_ID]      data/analysis/gaia_overlap/everyone/hidden_pair.json; TESS's light curves kept in everyone/hidden/

The star's velocities and Gaia's path on the sky give a companion of 2.6 Suns if the star is 1.7, and 2.1 if it is 1.0 (docs/gaia-everyone.md). One ordinary
star so heavy would outshine it, and Gaia's spectra show no second set of lines; a close pair of two stars of half the mass each gives less light, and a pair
whirling in days smears its lines. Each pair is two main-sequence stars of half the companion's mass, their size, brightness and colour from Mamajek's table of
dwarfs (version 2022.04.16, read from his page); the seen star's from Gaia DR4 (temperature, reddening, the parallax with Gaia's correction), its radius from
its light. For the pair to last, its period is at most what keeps a triple stable round the 98-day orbit (Mardling and Aarseth 2001, the eccentricity 0.47 of
the velocities, which allows the longest), and at least what keeps the two stars from touching (each within 0.38 of their distance apart).

Test 1, the pair's own light. Two stars that close pull each other out of round, and their light swings twice an orbit by about 1.3 (R/a)^3 sin^2 i of
their own light (Morris and Naftilan 1993, limb darkening 0.5 and gravity darkening 0.4), diluted by their share of the light in TESS's band and by the
star's share of the light in a TESS pixel. TESS's light curves (MIT's, or the star's own pixels where it has none), each stretch between gaps of over half
a day with its own level and slope taken out, are searched for a swing at every period. Fixed beforehand: at each inner period the pair is ruled out at
the tilts where its swing is larger than the largest swing found within 10% of that half period; the result is the share of tilts, all directions alike,
so ruled out at the worst period, for each mass of the star. Eclipses within the pair would only add to the swing.

Test 2, eclipses round the 98-day orbit. Gaia's sky orbit is seen at 91.25 +- 5.63 degrees, nearly edge on, with the companion passing the star close to
periastron. Bodies that shine and are as wide as stars pass in front of and behind it there; a dark one does not. Each star of the pair, wholly behind
the seen star, takes away its share of the light, and in part where it is partly behind. Taken as in line with the outer orbit, the pair's stars pass at
the distance its middle does: r |cos i|, r their distance apart at that moment (the period of the velocities, the eccentricity 0.47, Gaia's angle of
periastron). ZTF and TESS (each TESS stretch less the median of three days round each point) are searched at every period from 97.5 to 98.8 days and every
moment in the orbit, in a window as long as the crossing at its middle: the deepest dip that could hide there is the mean in the window plus three times
its error, and where nothing fell, anything could. Fixed beforehand: at each tilt the pair is ruled out if the eclipse it gives is deeper than what could
hide at 99% of the periods and moments; the result is the share of Gaia's tilts (normal, 91.25 +- 5.63) so ruled out. Over 0.9 is called "unlikely by its
eclipses", under 0.5 "not tested". A pair not in line with the orbit can pass above or below, so this holds only for one in line.

Both in each star's light at its faintest band used: TESS's, where the pair's share is least.
"""
import json
import sys
from pathlib import Path

import numpy as np
import requests

from gaia_ground import ask, share
from gaia_rare import ztf
from gaia_tess import curve, mast, number

STAR = 2228172687493835392
OUT = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap" / "everyone"
TABLE = "https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt"
CASES = ((1.7, 2.6), (1.0, 2.1))          # (the seen star, the companion) in Suns, from the velocities and the sky (docs/gaia-everyone.md)
PERIOD, ECC = 98.58, 0.47                  # days, from the velocities alone
TILT = (91.25, 5.63)                       # Gaia's sky orbit, degrees
OMEGA = 264.56                             # Gaia's angle of periastron, degrees
ALPHA, ROCHE, WIDE = 1.3, 0.38, 0.1
GAP, SMOOTH = 0.5, 1.5                     # days
SUN_AU, YEAR = 215.032, 365.25


def dwarfs():
    """{column: values} of Mamajek's table, mass rising."""
    lines = requests.get(TABLE, timeout=60).text.splitlines()
    head = next(x for x in lines if x.startswith("#SpT")).split()
    rows = [x.split() for x in lines[lines.index(next(x for x in lines if x.startswith("#SpT"))) + 1:] if x[:1].isalpha() and x.split()[0].endswith("V")]
    rows = [r for r in rows if len(r) == len(head) and all(r[head.index(c)] != "..." for c in ("Msun", "R_Rsun", "M_G", "Bp-Rp", "BCv", "G-V", "Teff"))]
    out = {c: np.array([float(r[head.index(c)]) for r in rows]) for c in ("Msun", "R_Rsun", "M_G", "Bp-Rp", "BCv", "G-V", "Teff")}
    order = np.argsort(out["Msun"])
    return {c: v[order] for c, v in out.items()}


def tess_band(g, colour):
    """TESS's magnitude from G and BP-RP (Stassun and others, 2019)."""
    return g - 0.00522555 * colour ** 3 + 0.0891337 * colour ** 2 - 0.633923 * colour + 0.0324473


def seen_star(row, table):
    """(absolute G, its own BP-RP, radius in Suns) of the seen star."""
    distance = 1000 / (float(row["parallax"]) - float(row["tentative_parallax_bias"]))
    absolute = float(row["phot_g_mean_mag"]) - 5 * np.log10(distance / 10) - float(row["ag"])
    teff = float(row["teff"])
    k = np.argmin(np.abs(table["Teff"] - teff))
    bolometric = absolute - table["G-V"][k] + table["BCv"][k]
    radius = np.sqrt(10 ** (-0.4 * (bolometric - 4.74))) / (teff / 5772) ** 2
    return absolute, float(row["bp_rp"]) - float(row["ebpminrp"]), radius, distance


def pair(mass, table):
    """(radius, absolute G, BP-RP) of one star of `mass` on the main sequence."""
    return tuple(float(np.interp(mass, table["Msun"], table[c])) for c in ("R_Rsun", "M_G", "Bp-Rp"))


def segments(t):
    return np.split(np.arange(len(t)), np.flatnonzero(np.diff(t) > GAP) + 1)


def levelled(t, y):
    """Each stretch less its own straight line."""
    out = y.copy()
    for s in segments(t):
        if len(s) > 2:
            out[s] = y[s] - np.polyval(np.polyfit(t[s] - t[s].mean(), y[s], 1), t[s] - t[s].mean())
    return out


def smoothed(t, y):
    """Each point less the median of SMOOTH days either side within its stretch."""
    out = y.copy()
    for s in segments(t):
        a, z = np.searchsorted(t[s], t[s] - SMOOTH), np.searchsorted(t[s], t[s] + SMOOTH)
        out[s] = y[s] - np.array([np.median(y[s][i:j]) for i, j in zip(a, z)])
    return out


def tess(x):
    """[(sector, times, magnitudes)] of MIT's light curves of the star."""
    found = number(x)
    if not found:
        return [], None
    rows = mast("Mast.Caom.Filtered", params={"columns": "provenance_name,sequence_number,dataURL", "filters": [
        {"paramName": "obs_collection", "values": ["HLSP"]}, {"paramName": "provenance_name", "values": ["QLP"]}, {"paramName": "target_name", "values": [found[0]]}]})
    keep = OUT / "hidden"
    keep.mkdir(parents=True, exist_ok=True)
    out = []
    for row in sorted(rows, key=lambda r: r["sequence_number"]):
        if row["dataURL"]:
            t, raw, _ = curve(row["dataURL"], keep / row["dataURL"].split("/")[-1])
            out.append((int(row["sequence_number"]), t, raw))
    return out, found[0]


def swings(t, y, periods):
    """The largest swing (half its range, magnitudes) at each period's band, by least squares at every frequency."""
    from astropy.timeseries import LombScargle
    lowest, highest = 1 / periods.max() / (1 + WIDE), 1 / periods.min() / (1 - WIDE)
    step = 0.2 / np.ptp(t)
    freq = np.arange(lowest, highest, step)
    power = LombScargle(t, y, fit_mean=True, center_data=True, normalization="psd").power(freq, method="fast", assume_regular_frequency=True)
    amp = np.sqrt(4 * np.clip(power, 0, None) / len(t))
    return np.array([amp[(freq >= 1 / p / (1 + WIDE)) & (freq <= 1 / p / (1 - WIDE))].max() for p in periods]), float(np.median(amp))


def dips(t, y, error, periods, width):
    """The deepest dip (magnitudes) that could hide at each (period, moment): the window's mean plus three of its errors, inf where nothing fell."""
    out = np.full((len(periods), int(np.ceil(PERIOD / (width / 4)))), np.inf)
    w = 1 / error ** 2
    for i, p in enumerate(periods):
        phase = (t % p) / p
        starts = np.arange(out.shape[1]) / out.shape[1]
        order = np.argsort(phase)
        ph, yy, ww = phase[order], (y * w)[order], w[order]
        ph2 = np.r_[ph, ph + 1]
        cy, cw = np.r_[0, np.cumsum(np.r_[yy, yy])], np.r_[0, np.cumsum(np.r_[ww, ww])]
        a, z = np.searchsorted(ph2, starts), np.searchsorted(ph2, starts + width / p)
        sw = cw[z] - cw[a]
        ok = sw > 0
        out[i, ok] = (cy[z] - cy[a])[ok] / sw[ok] + 3 / np.sqrt(sw[ok])
    return out


def overlap(d, big, small):
    """Share of the small disc hidden behind the big one, their middles d apart."""
    d = np.abs(d)
    if d >= big + small:
        return 0.0
    if d <= big - small:
        return 1.0
    a = small ** 2 * np.arccos((d ** 2 + small ** 2 - big ** 2) / (2 * d * small))
    b = big ** 2 * np.arccos((d ** 2 + big ** 2 - small ** 2) / (2 * d * big))
    c = 0.5 * np.sqrt((-d + small + big) * (d + small - big) * (d - small + big) * (d + small + big))
    return float((a + b - c) / (np.pi * small ** 2))


def main(star):
    row = ask(f"SELECT * FROM gaiadr4.gaia_source WHERE source_id={star}")[0]
    x = {"source_id": str(star), **{k: float(row[k]) for k in ("ra", "dec", "phot_g_mean_mag", "bp_rp")}}
    table = dwarfs()
    absolute, colour, radius, distance = seen_star(row, table)
    own = share(x, 21)
    print(f"seen star: absolute G {absolute:.2f}, own BP-RP {colour:.2f}, radius {radius:.1f} Suns, {distance:.0f} pc; its share of a TESS pixel {own}")
    sectors, tic = tess(x)
    t = np.concatenate([s[1] for s in sectors]) if sectors else np.empty(0)
    y1 = np.concatenate([levelled(s[1], s[2]) for s in sectors]) if sectors else np.empty(0)
    y2 = np.concatenate([smoothed(s[1], s[2]) for s in sectors]) if sectors else np.empty(0)
    print(f"TESS {tic}: {len(sectors)} sectors, {len(t)} measurements")
    zt, zy, ze = ztf(star, at=(x["ra"], x["dec"]))
    print(f"ZTF: {len(zt)} measurements")
    result = {"seen star": {"absolute G": round(absolute, 3), "own BP-RP": round(colour, 3), "radius": round(radius, 2), "distance": round(distance)},
              "TESS": {"number": tic, "sectors": [s[0] for s in sectors], "measurements": len(t), "own share of a pixel": own}, "ZTF measurements": len(zt), "cases": []}
    for mass, heavy in CASES:
        each = heavy / 2
        r2, g2, c2 = pair(each, table)
        light_g = 2 * 10 ** (-0.4 * g2)
        seen_t, pair_t = 10 ** (-0.4 * tess_band(absolute, colour)), 2 * 10 ** (-0.4 * tess_band(g2, c2))
        f_t = pair_t / (pair_t + seen_t)
        f_g = light_g / (light_g + 10 ** (-0.4 * absolute))
        q_out = mass / heavy
        stable = 2.8 * (1 + q_out) ** 0.4 * (1 + ECC) ** 0.4 * (1 - ECC) ** -1.2
        longest = PERIOD * stable ** -1.5 * np.sqrt((mass + heavy) / heavy)
        closest = r2 / ROCHE
        shortest = YEAR * np.sqrt((closest / SUN_AU) ** 3 / heavy)
        periods = np.geomspace(shortest, longest, 60)
        apart = SUN_AU * np.cbrt(heavy * (periods / YEAR) ** 2)
        edge_on = ALPHA * (r2 / apart) ** 3 * f_t * own
        found, usual = swings(t, y1, periods / 2) if len(t) else (np.full(len(periods), np.inf), np.nan)
        ruled = [float(np.sqrt(1 - f / e)) if f < e else 0.0 for e, f in zip(edge_on, found)]          # all directions alike: cos i spread evenly
        test1 = {"pair": f"two of {each:.2f} Suns, {r2:.2f} Suns across each", "pair's share of the light in G": round(f_g, 3), "in TESS": round(f_t, 3),
                 "inner periods, days": [round(shortest, 2), round(longest, 2)],
                 "by period": [{"days": round(float(p), 3), "swing edge on": float(f"{e:.3g}"), "largest found": float(f"{f:.3g}"), "tilts ruled out": round(r, 3)}
                               for p, e, f, r in zip(periods[::6], edge_on[::6], found[::6], ruled[::6])],
                 "usual swing found": float(f"{usual:.3g}"), "tilts ruled out at the worst period": round(min(ruled), 3)}
        a_out = SUN_AU * np.cbrt((mass + heavy) * (PERIOD / YEAR) ** 2)
        conj = []
        for nu in np.radians([90 - OMEGA, 270 - OMEGA]):
            r = a_out * (1 - ECC ** 2) / (1 + ECC * np.cos(nu))
            speed = 2 * np.pi * a_out / PERIOD * (1 + ECC * np.cos(nu)) / np.sqrt(1 - ECC ** 2)
            conj.append((r, speed))
        test2 = {"conjunctions": [{"apart, Suns": round(r, 1), "crossing, days": round(2 * (radius + r2) / v, 2)} for r, v in conj]}
        near = min(conj)
        width = 2 * (radius + r2) / near[1]
        every = np.r_[zt, t]
        periods2 = np.arange(97.5, 98.8, width / 4 / (np.ptp(every) / PERIOD))
        hide = []
        for name, tt, yy, ee in (("ZTF", zt, zy, ze), ("TESS", t, y2, np.full(len(t), 1.4826 * np.median(np.abs(y2 - np.median(y2))) if len(t) else 1.0))):
            if len(tt):
                hide.append(dips(tt, yy, ee, periods2, width))
        deepest = np.minimum.reduce(hide) if hide else None
        allowed = np.quantile(deepest, 0.99) if deepest is not None else np.inf
        test2.update({"window, days": round(width, 2), "periods tried": len(periods2), "dip that could hide at 99% of them, mag": float(f"{allowed:.3g}"),
                      "where nothing fell": round(float(np.mean(~np.isfinite(deepest))), 4) if deepest is not None else 1.0})
        drawn = np.random.default_rng(7).normal(*TILT, 20000)
        depth = []
        for i in drawn:
            d = near[0] * abs(np.cos(np.radians(i)))
            lost = overlap(d, radius, r2) * (f_t / 2)
            depth.append(-2.5 * np.log10(1 - lost) if lost < 1 else np.inf)
        depth = np.array(depth)
        test2["tilts ruled out"] = round(float(np.mean(depth > allowed)), 3)
        test2["verdict"] = "unlikely by its eclipses" if test2["tilts ruled out"] > 0.9 else "not tested" if test2["tilts ruled out"] < 0.5 else "partly tested"
        result["cases"].append({"seen star, Suns": mass, "companion, Suns": heavy, "test 1": test1, "test 2": test2})
        print(json.dumps(result["cases"][-1], indent=1))
    (OUT / "hidden_pair.json").write_text(json.dumps(result, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else STAR)
