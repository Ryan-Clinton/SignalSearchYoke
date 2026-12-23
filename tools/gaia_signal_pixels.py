"""Which star does a periodic signal between eclipses come from? TESS's own pixels, a sine at the signal's period fitted to each.

    .venv-gaia\\Scripts\\python tools/gaia_signal_pixels.py      data/analysis/gaia_overlap/signal_pixels.json

Two unlisted pairs (S7) have a strong signal of their own between their eclipses, not their orbit's (docs/gaia-everyone.md): 1980070465679633920
at 0.8122 days and 3365334101665268736 at 0.3322 days. The second has a Gaia DR3 delta Scuti or gamma Doradus variable 43 arcseconds off. As
gaia_tess_pixels.py puts an eclipse's missing light on the stars near, this puts the signal's light. The test, fixed on 23 December 2026 before any
of these pixels was read for it:

- **The sectors:** the last 4 that TESScut lists for the star, 11 by 11 pixels each.
- **The signal, pixel by pixel:** each pixel's light in time, the cadences of eclipses left out (the summed light more than 3 median absolute
  deviations below its median), fitted with a sine and a cosine at the fixed period plus a quadratic in time; its amplitude is taken at the phase
  of the summed light's own fit, so it keeps its sign, and its error from the fit's scatter.
- **Whose:** `gaia_tess_pixels.whose` on that image, with the mean image for the star's shape and Gaia DR4's places and red magnitudes for the
  stars to G 19 within the cut; a star fits where its chi squared is under 9 and the share of its light that would have to vary is between 0 and
  1.1. **The star itself** if, in every sector read, it fits and no other does; **another star** if, in every sector, it does not fit and one
  other does; **not told apart** otherwise.
"""
import json

import numpy as np
import requests

from gaia_ground import OUT, around
from gaia_tess_pixels import PIXEL, SIZE, ask_places, cutout, possible, whose

STARS = {"1980070465679633920": 0.8122, "3365334101665268736": 0.3322}
SECTORS = 4
LIST = "https://mast.stsci.edu/tesscut/api/v0.1/sector"


def signal(t, light, period):
    """(the signed amplitude image, its error, the mean image) of a sine at `period`, eclipses left out."""
    total = light.sum((1, 2))
    mad = np.median(np.abs(total - np.median(total)))
    k = total > np.median(total) - 3 * 1.4826 * mad
    t, light, total = t[k], light[k], total[k]
    u = (t - t.mean()) / (np.ptp(t) or 1)
    w = 2 * np.pi * t / period
    a = np.column_stack([np.sin(w), np.cos(w), np.ones_like(t), u, u * u])
    c = np.linalg.lstsq(a, total, rcond=None)[0]
    phase = np.arctan2(c[1], c[0])
    each = light.reshape(len(t), -1)
    coef, *_ = np.linalg.lstsq(a, each, rcond=None)
    rest = each - a @ coef
    cov = np.linalg.pinv(a.T @ a)
    sd = rest.std(0) * np.sqrt(cov[0, 0])
    signed = coef[0] * np.cos(phase) + coef[1] * np.sin(phase)
    shape = (SIZE, SIZE)
    return signed.reshape(shape), sd.reshape(shape), light.mean(0), float(np.hypot(c[0], c[1]) / np.median(total))


def main():
    out = {}
    for s, period in STARS.items():
        x = ask_places([s])[0]
        sectors = sorted(n for n in (int(r["sector"]) for r in requests.get(LIST, params={"ra": x["ra"], "dec": x["dec"]}, timeout=120).json()["results"]) if n < 1000)  # TESScut also lists numbers that are not sectors
        near = [r for r in around(x, 1.6 * SIZE * PIXEL / 2 / 3600, "AND phot_g_mean_mag < 19") if r["phot_g_mean_mag"]]
        places = {r["source_id"]: r for r in ask_places([r["source_id"] for r in near])}
        order = sorted(near, key=lambda r: r["source_id"] != s)
        seen = {}
        for sector in sectors[-SECTORS:]:
            t, light, where = cutout(s, sector, x)
            if len(t) < 100:
                continue
            amp, err, usual, frac = signal(t, light, period)
            stars = []
            for r in order:
                p = places[r["source_id"]]
                px, py = where.all_world2pix(float(p["ra"]), float(p["dec"]), 0)
                red = float(p["phot_rp_mean_mag"] or p["phot_g_mean_mag"])
                stars.append((r["source_id"], float(px), float(py), 10 ** (-0.4 * (red - 10))))
            got = whose(amp, err, usual, stars)
            seen[sector] = got | {"cadences": len(t), "semi-amplitude of the summed light": round(frac, 5), "could be": possible(got["each"])}
            own = got["each"][s]
            print(f"{s} sector {sector}: signal {own['pixels from it']} px from the star (error {max(got['error'])}), share of its light {own['share of its light lost']}, "
                  f"could be {seen[sector]['could be']}", flush=True)
        fits = [set(v["could be"]) for v in seen.values()]
        if fits and all(f == {s} for f in fits):
            verdict = "the star itself"
        elif fits and all(s not in f and f for f in fits) and len(set.intersection(*fits)) == 1:
            verdict = "another star: " + next(iter(set.intersection(*fits)))
        else:
            verdict = "not told apart"
        out[s] = {"period": period, "sectors": seen, "verdict": verdict}
        print(f"{s} at {period} days: {verdict}", flush=True)
        (OUT / "signal_pixels.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
