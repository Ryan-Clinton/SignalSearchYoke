"""Which star does a periodic signal between eclipses come from? TESS's own pixels, a sine at the signal's period fitted to each.

    .venv-gaia\\Scripts\\python tools/gaia_signal_pixels.py [run]     data/analysis/gaia_overlap/signal_pixels.json
    .venv-gaia\\Scripts\\python tools/gaia_signal_pixels.py inject     data/analysis/gaia_overlap/signal_pixels_inject.json

Two unlisted pairs (S7) have a strong signal between their eclipses (docs/gaia-everyone.md): 1980070465679633920 at 0.8122 days and
3365334101665268736 at 0.3322 days, the 8th and 12th harmonics of their orbits (6.498 and 3.986 days). As gaia_tess_pixels.py puts an eclipse's
missing light on the stars near, this puts the signal's light. The test, fixed on 23 December 2026 (3cbb33e) before any of these pixels was read:

- **The sectors:** the last 4 that TESScut lists for the star, 11 by 11 pixels each.
- **The signal, pixel by pixel:** each pixel's light in time, the eclipses' cadences left out, fitted with a sine and a cosine at the fixed period
  plus a quadratic in time; its amplitude is taken at the phase of the summed light's own fit, so it keeps its sign, and its error from the fit's
  scatter.
- **Whose:** `gaia_tess_pixels.whose` on that image, with the mean image for the star's shape and Gaia DR4's places and red magnitudes for the
  stars to G 19 within the cut; a star fits where its chi squared is under 9 and the share of its light that would have to vary is between 0 and
  1.1. **The star itself** if, in every sector read, it fits and no other does; **another star** if, in every sector, it does not fit and one
  other does; **not told apart** otherwise.

Corrected after the first run, the verdict's rule unchanged (its result is kept in `signal_pixels_first.json`):
- only TESS's own sector numbers are taken (TESScut's list held a 1751, which the first run read);
- the eclipses are left out by their times, not by a cut in brightness: every cadence within EDGE of a turn of either eclipse, at the orbit's
  period and the dips' own times (`north/pairs_periods.json`). EDGE is 0.12, wider than the 0.08 the search between eclipses used, since at 0.08
  1980070465679633920's light is still 3 mmag low at the eclipses' edges;
- the error at the summed light's phase is taken from the sine's and cosine's whole covariance, not the sine's alone.

`inject` asks whether the method finds a signal of known place: into each sector read, a sine at 0.73 of the star's period (no harmonic of the
orbit or the signal) is added to the real pixels, as a share of 0.005 of the light of the star, and then of its brightest neighbour within 2
pixels; the run is made at that period and the verdict of each sector compared with the star the sine was put on.
"""
import json
import sys

import numpy as np
import requests

from gaia_ground import OUT, around
from gaia_tess_pixels import PIXEL, SIZE, ask_places, cutout, image, possible, whose

STARS = {"1980070465679633920": 0.8122, "3365334101665268736": 0.3322}
SECTORS = 4
EDGE = 0.12
LIST = "https://mast.stsci.edu/tesscut/api/v0.1/sector"
PLANT, SHARE = 0.73, 0.005


def eclipses(s):
    """(the orbit's period, the first dip's time, the second eclipse's phase or None), from the dips TESS's light gave."""
    v = json.loads((OUT / "north" / "pairs_periods.json").read_text(encoding="utf-8"))["stars"][s]
    times, period = np.array(v["dip times"]), v["eclipse period"]
    others = ((times - times[0]) / period) % 1
    off = others[np.minimum(others, 1 - others) > 0.05]
    return period, times[0], (float(np.median(off)) if len(off) else None)


def out_of_eclipse(t, orbit):
    period, first, second = orbit
    phase = ((t - first) / period) % 1
    keep = np.minimum(phase, 1 - phase) > EDGE
    if second is not None:
        keep &= np.abs(phase - second) > EDGE
    return keep


def signal(t, light, period, keep):
    """(the signed amplitude image, its error, the mean image, the summed light's semi-amplitude as a share) of a sine at `period`."""
    t, light = t[keep], light[keep]
    total = light.sum((1, 2))
    u = (t - t.mean()) / (np.ptp(t) or 1)
    w = 2 * np.pi * t / period
    a = np.column_stack([np.sin(w), np.cos(w), np.ones_like(t), u, u * u])
    c = np.linalg.lstsq(a, total, rcond=None)[0]
    phase = np.arctan2(c[1], c[0])
    each = light.reshape(len(t), -1)
    coef, *_ = np.linalg.lstsq(a, each, rcond=None)
    rest = each - a @ coef
    cov = np.linalg.pinv(a.T @ a)
    cs, sn = np.cos(phase), np.sin(phase)
    sd = rest.std(0) * np.sqrt(cs * cs * cov[0, 0] + sn * sn * cov[1, 1] + 2 * cs * sn * cov[0, 1])
    signed = coef[0] * cs + coef[1] * sn
    shape = (SIZE, SIZE)
    return signed.reshape(shape), sd.reshape(shape), light.mean(0), float(np.hypot(c[0], c[1]) / np.median(total))


def field(s):
    x = ask_places([s])[0]
    sectors = sorted(n for n in (int(r["sector"]) for r in requests.get(LIST, params={"ra": x["ra"], "dec": x["dec"]}, timeout=120).json()["results"])
                     if n < 1000)                       # TESScut also lists numbers that are not TESS's sectors
    near = [r for r in around(x, 1.6 * SIZE * PIXEL / 2 / 3600, "AND phot_g_mean_mag < 19") if r["phot_g_mean_mag"]]
    places = {r["source_id"]: r for r in ask_places([r["source_id"] for r in near])}
    order = sorted(near, key=lambda r: r["source_id"] != s)
    return x, sectors[-SECTORS:], places, order


def placed(order, places, where):
    stars = []
    for r in order:
        p = places[r["source_id"]]
        px, py = where.all_world2pix(float(p["ra"]), float(p["dec"]), 0)
        red = float(p["phot_rp_mean_mag"] or p["phot_g_mean_mag"])
        stars.append((r["source_id"], float(px), float(py), 10 ** (-0.4 * (red - 10))))
    return stars


def verdict(s, fits):
    if fits and all(f == {s} for f in fits):
        return "the star itself"
    if fits and all(s not in f and f for f in fits) and len(set.intersection(*fits)) == 1:
        return "another star: " + next(iter(set.intersection(*fits)))
    return "not told apart"


def run():
    out = {}
    for s, period in STARS.items():
        x, sectors, places, order = field(s)
        orbit = eclipses(s)
        seen = {}
        for sector in sectors:
            t, light, where = cutout(s, sector, x)
            if len(t) < 100:
                continue
            keep = out_of_eclipse(t, orbit)
            amp, err, usual, frac = signal(t, light, period, keep)
            got = whose(amp, err, usual, placed(order, places, where))
            seen[sector] = got | {"cadences": int(keep.sum()), "of": len(t), "semi-amplitude of the summed light": round(frac, 5),
                                  "could be": possible(got["each"])}
            own = got["each"][s]
            print(f"{s} sector {sector}: signal {own['pixels from it']} px from the star (error {max(got['error'])}), share of its light "
                  f"{own['share of its light lost']}, could be {seen[sector]['could be']}", flush=True)
        out[s] = {"period": period, "sectors": seen, "verdict": verdict(s, [set(v["could be"]) for v in seen.values()])}
        print(f"{s} at {period} days: {out[s]['verdict']}", flush=True)
        (OUT / "signal_pixels.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def inject():
    out = {}
    for s, period in STARS.items():
        x, sectors, places, order = field(s)
        orbit = eclipses(s)
        q = PLANT * period
        out[s] = {"period planted": q, "share planted": SHARE, "tries": []}
        for sector in sectors:
            t, light, where = cutout(s, sector, x)
            if len(t) < 100:
                continue
            keep = out_of_eclipse(t, orbit)
            stars = placed(order, places, where)
            base = whose(*signal(t, light, period, keep)[:3], stars)
            dx, dy, wide = *base["shift"], base["width"]
            model = np.sum([f * image(px + dx, py + dy, wide) for (_, px, py, f) in stars], 0)
            a = np.column_stack([model.ravel(), np.ones(model.size)])
            scale = np.linalg.lstsq(a, light[keep].mean(0).ravel(), rcond=None)[0][0]
            within = [st for st in stars[1:] if np.hypot(st[1] - stars[0][1], st[2] - stars[0][2]) <= 2]
            for target in [stars[0]] + ([max(within, key=lambda st: st[3])] if within else []):
                name, px, py, f = target
                put = SHARE * scale * f * image(px + dx, py + dy, wide)
                planted = light + np.sin(2 * np.pi * t / q)[:, None, None] * put[None]
                got = whose(*signal(t, planted, q, keep)[:3], stars)
                could = possible(got["each"])
                row = {"sector": sector, "put on": name, "the star": name == s, "could be": could, "found alone": could == [name],
                       "share found": got["each"][name]["share of its light lost"], "pixels off": got["each"][name]["pixels from it"]}
                out[s]["tries"].append(row)
                print(f"{s} sector {sector}: put on {'the star' if name == s else name}, could be {could}, share found {row['share found']}", flush=True)
        (OUT / "signal_pixels_inject.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    inject() if sys.argv[1:] == ["inject"] else run()
