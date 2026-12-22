"""Which star does the dimming TESS saw come from? From TESS's own pixels, in and out of the eclipses.

    python tools/gaia_tess_pixels.py [SOURCE_ID ...]      data/analysis/gaia_overlap/fades/tess_pixels.json, for the stars in tess_times.json

A pixel of TESS's is 21 arcseconds wide, so a light curve is of everything near. The light missing in eclipse, pixel by pixel, is an image of the star that dimmed.
Gaia's list says where every star is and how bright. The image out of eclipse gives the width of a star's image, and how far the sky's place is off in that sector;
the missing light is then put on each star in turn. A star that fits it badly, or would have to lose more light than it has, did not dim. Where several are
left, TESS alone can't say which. The method is the usual one (difference images, as Kepler's and TESS's planet searches make them); the star's image is taken as
round, which TESS's is not quite, so no place is trusted to better than FLOOR.
"""
import io
import json
import sys
import zipfile

import numpy as np
import requests

from gaia_fades_period import HERE
from gaia_ground import around
from gaia_tess import TESS_MJD

CUT = "https://mast.stsci.edu/tesscut/api/v0.1/astrocut"
SIZE, PIXEL = 11, 21.0          # pixels across, arcseconds a pixel
SECTORS = 4                     # looked at for each star
IN, OUT = 0.25, (0.65, 1.6)     # of the eclipse's length from its middle
FLOOR = 0.1                     # pixels
WORSE = 9.0                     # in chi squared, scaled so that the best fit is 1 a pixel


def cutout(star, sector, x):
    """(times, images, quality, the sky's place in them) of one sector."""
    from astropy.io import fits
    from astropy.wcs import WCS
    path = HERE / "tess" / "pixels" / f"{star}-{sector:04d}.fits"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        reply = requests.get(CUT, params={"ra": x["ra"], "dec": x["dec"], "x": SIZE, "y": SIZE, "units": "px", "sector": sector}, timeout=600)
        reply.raise_for_status()
        with zipfile.ZipFile(io.BytesIO(reply.content)) as z:
            path.write_bytes(z.read(z.namelist()[0]))
    with fits.open(path) as f:
        d, where = f[1].data, WCS(f[2].header)
        t, light, bad = np.asarray(d["TIME"], float), np.asarray(d["FLUX"], float), np.asarray(d["QUALITY"])
    k = np.isfinite(t) & (bad == 0) & np.isfinite(light).all((1, 2)) & (light.sum((1, 2)) > 0)
    return t[k] + TESS_MJD, light[k], where


def barycentric(star, sector, x):
    """A function giving, at times in MJD, the days to add to TESS's times from the full images (cutouts, MIT's light curves) to have them at the Sun's
    centre of mass for this star. TESS times an image for the middle of its chip, not for each star in it; up to minutes apart across a camera. The times
    as they reach the craft are those less TIMECORR; for the star, the light's time from the Earth's centre is added, the craft being under 1.3 light
    seconds from it."""
    from astropy import units
    from astropy.coordinates import EarthLocation, SkyCoord
    from astropy.io import fits
    from astropy.time import Time
    path = HERE / "tess" / "pixels" / f"{star}-{sector:04d}.fits"
    if not path.exists():
        path = HERE / "tess" / "pixels" / "times" / f"{star}-{sector:04d}.fits"
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            reply = requests.get(CUT, params={"ra": x["ra"], "dec": x["dec"], "x": 1, "y": 1, "units": "px", "sector": sector}, timeout=600)
            reply.raise_for_status()
            with zipfile.ZipFile(io.BytesIO(reply.content)) as z:
                path.write_bytes(z.read(z.namelist()[0]))
    with fits.open(path) as f:
        t, given = np.asarray(f[1].data["TIME"], float), np.asarray(f[1].data["TIMECORR"], float)
    k = np.isfinite(t) & np.isfinite(given)
    t, given = t[k][np.linspace(0, k.sum() - 1, 30).astype(int)], given[k][np.linspace(0, k.sum() - 1, 30).astype(int)]
    craft = Time(t - given + TESS_MJD, format="mjd", scale="tdb", location=EarthLocation.from_geocentric(0, 0, 0, units.m))
    add = craft.light_travel_time(SkyCoord(x["ra"] * units.deg, x["dec"] * units.deg), "barycentric").to_value("day") - given
    return lambda mjd: np.interp(mjd, t + TESS_MJD, add)


def missing(t, light, middles, long):
    """(the light missing in eclipse, its error, the light out of eclipse), each an image, from the eclipses with light on both sides."""
    sky = np.median(np.sort(light.reshape(len(t), -1), 1)[:, :light[0].size // 5], 1)
    light = light - sky[:, None, None]
    lost, error, usual = [], [], []
    for m in middles:
        x = (t - m) / long
        inside, before, after = np.abs(x) < IN, (x > -OUT[1]) & (x < -OUT[0]), (x > OUT[0]) & (x < OUT[1])
        if min(inside.sum(), before.sum(), after.sum()) < 4:
            continue
        a, b, c = light[inside], light[before], light[after]
        lost.append((b.mean(0) + c.mean(0)) / 2 - a.mean(0))
        error.append(np.sqrt((b.var(0) / len(b) + c.var(0) / len(c)) / 4 + a.var(0) / len(a)))
        usual.append((b.mean(0) + c.mean(0)) / 2)
    if not lost:
        return None
    return np.mean(lost, 0), np.sqrt(np.sum(np.square(error), 0)) / len(error), np.mean(usual, 0), len(lost)


def image(x, y, wide):
    """A star's image: the share of its light in each pixel."""
    from scipy.special import erf
    e = np.arange(SIZE + 1) - 0.5
    a, b = (np.diff(erf((e - c) / (np.sqrt(2) * wide))) / 2 for c in (x, y))
    return np.outer(b, a)


def whose(lost, error, usual, stars, long=None):
    """{the width, the shift, the place of the missing light, and for each star how well it fits}. `stars` is [(name, x, y, light)], the one asked about first."""
    from scipy.optimize import least_squares
    xy, light = np.array([s[1:3] for s in stars], float), np.array([s[3] for s in stars], float)

    def field(p):
        model = np.sum([f * image(x + p[0], y + p[1], p[2]) for (x, y), f in zip(xy, light)], 0)
        a = np.column_stack([model.ravel(), np.ones(model.size)])
        c = np.linalg.lstsq(a, usual.ravel(), rcond=None)[0]
        return (usual.ravel() - a @ c) / np.sqrt(np.abs(usual).mean()), c[0]
    got = least_squares(lambda p: field(p)[0], [0, 0, 0.8], bounds=([-1.5, -1.5, 0.3], [1.5, 1.5, 2.0]), loss="soft_l1", f_scale=1.0)
    dx, dy, wide = got.x
    scale = field(got.x)[1]                                    # TESS's counts for a star of light 1
    w = 1 / np.hypot(error, 0.02 * np.abs(lost).max()).ravel()

    def placed(x, y):
        a = np.column_stack([image(x, y, wide).ravel(), np.ones(lost.size)])
        c = np.linalg.lstsq(a * w[:, None], lost.ravel() * w, rcond=None)[0]
        return (lost.ravel() - a @ c) * w, c[0]
    tries = [least_squares(lambda p: placed(*p)[0], [x + dx, y + dy]) for x, y in xy[:1]] + [least_squares(lambda p: placed(*p)[0], np.unravel_index(np.argmax(lost), lost.shape)[::-1])]
    free = min(tries, key=lambda g: g.cost)
    per = max(2 * free.cost / (lost.size - 3), 1.0)
    cov = np.linalg.pinv(free.jac.T @ free.jac) * per
    at, sure = free.x - [dx, dy], np.hypot(np.sqrt(np.diag(cov)), FLOOR)
    each = {}
    for (name, x, y, f) in stars:
        chi = float(np.sum((((np.array([x, y]) - at) / sure) ** 2)))
        each[name] = {"pixels from it": round(float(np.hypot(x - at[0], y - at[1])), 2), "chi squared": round(chi, 1),
                      "share of its light lost": round(float(placed(x + dx, y + dy)[1] / (scale * f)), 4)}
    return {"shift": [round(float(dx), 2), round(float(dy), 2)], "width": round(float(wide), 2), "place": [round(float(v), 2) for v in at],
            "error": [round(float(v), 2) for v in sure], "each": each}


def possible(each):
    return [s for s, v in each.items() if v["chi squared"] < WORSE and 0 < v["share of its light lost"] < 1.1]


def main(names):
    kept = {n: json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("tess", "tess_times")}
    known = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    path = HERE / "tess_pixels.json"
    out = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    for s, both in kept["tess_times"].items():
        if names and s not in names:
            continue
        x = known[s]
        near = [r for r in around(x, 1.6 * SIZE * PIXEL / 2 / 3600, "AND phot_g_mean_mag < 19") if r["phot_g_mean_mag"]]
        places = {r["source_id"]: r for r in ask_places([r["source_id"] for r in near])}
        order = sorted(near, key=lambda r: r["source_id"] != s)
        kinds = [(both, "")] + ([(both["other kind"], "other kind")] if both.get("other kind") else [])
        for got, kind in kinds:                 # each kind of eclipse is put to the pixels by itself
            whose_kind(s, got, kind, x, places, order, kept, out, path)


def whose_kind(s, got, kind, x, places, order, kept, out, path):
    """Puts one kind of a star's eclipses to its pixels, and keeps the answer in out[s] (or out[s]["other kind"])."""
    middles = [got["middle"] + e["turn"] * got["period"] for e in got["eclipses"]]
    seen = {}
    sectors = [w["sector"] for w in kept["tess"][s]["watched"] if any(w["mjd"][0] < m < w["mjd"][1] for m in middles)]
    for sector in sectors[-SECTORS:]:
        try:
            t, light, where = cutout(s, sector, x)
        except (requests.RequestException, OSError, zipfile.BadZipFile) as e:
            print(f"  {s} sector {sector}: {type(e).__name__} {e}"[:160], flush=True)
            continue
        if not len(t):
            print(f"  {s} sector {sector}: the cutout holds no times", flush=True)
            continue
        t = t + barycentric(s, sector, x)(t)
        lost = missing(t, light, [m for m in middles if t[0] < m < t[-1]], got["length"])
        if not lost:
            continue
        stars = []
        for r in order:
            p = places[r["source_id"]]
            px, py = where.all_world2pix(float(p["ra"]), float(p["dec"]), 0)
            red = float(p["phot_rp_mean_mag"] or p["phot_g_mean_mag"])
            stars.append((r["source_id"], float(px), float(py), 10 ** (-0.4 * (red - 10))))
        seen[sector] = whose(*lost[:3], stars) | {"eclipses": lost[3]}
    if not seen:
        return
    both = [set(possible(v["each"])) for v in seen.values()]
    left = sorted(set.intersection(*both), key=lambda n: n != s)
    if kind:
        out.setdefault(s, {})[kind] = {"sectors": seen, "could be it": left}
    else:
        out[s] = {"sectors": seen, "could be it": left, **({k: out[s][k]} if s in out and (k := "other kind") in out[s] else {})}
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"{s}{', ' + kind if kind else ''}: {'the star itself' if left == [s] else 'the star or others: ' + ', '.join(left) if s in left else 'NOT the star: ' + (', '.join(left) or 'none fits')}")
    for k, v in seen.items():
        own = v["each"][s]
        print(f"   sector {k}, {v['eclipses']} eclipses: missing light {own['pixels from it']} pixels from the star (error {max(v['error'])}), width {v['width']}, shift {v['shift']}, "
              f"loses {own['share of its light lost']}; could be {possible(v['each'])}", flush=True)


def ask_places(names):
    from gaia_ground import ask
    return ask(f"SELECT source_id, ra, dec, phot_g_mean_mag, phot_rp_mean_mag FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(names)})")


if __name__ == "__main__":
    main(sys.argv[1:])
