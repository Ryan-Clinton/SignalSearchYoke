"""6109325588241559296, the southern F star: does TESS show a spin or spots, a period of days its neighbours do not share? (S6)

    .venv-gaia\\Scripts\\python tools/gaia_f_star_tess.py      data/analysis/gaia_overlap/south/f_star_tess.json

MIT's quick-look pipeline has no light curve of it, so its light is made from TESS's full images, as `gaia_tess_images.light` makes it (the 3 by
3 pixels round the star less the sky, bright or fast-changing sky left out, what goes with the sky taken out), but with no slow changes taken out:
only a straight line in time, sector by sector, so that a spin of days stays in. The test, fixed on 23 December 2026 before any of this light was
read for it:

- **The stars:** the F star and the 8 neighbours of like brightness its swing was tested against (`south/f_star_control.json`), Gaia DR4's places.
- **The sectors:** every one TESScut lists for the F star.
- **The search:** Lomb-Scargle (astropy) on all sectors together, periods 0.2 to 13 days; for each star its best period, the semi-amplitude of the
  sine at it in magnitudes, and the false-alarm probability (Baluev's).
- **Verdict.** **A period of its own** if the F star's best has a false-alarm probability under 0.001, its semi-amplitude is greater than every
  neighbour's best, and no neighbour has a period within 2% of it at a false-alarm probability under 0.01; **shared** if one does (the light of
  one scattered into the other's pixels, or the instrument's); **none shown** otherwise; **not testable** with no sector, or fewer than 4 of the
  neighbours measured. A period of its own would favour spots or a spin over dust; none shown leaves both open, since TESS's pixels hold much sky
  at G 14 and a spot signal under its noise would not show.
"""
import json

import numpy as np
import requests

import gaia_north
from gaia_ground import ask
from gaia_tess_images import light
from gaia_tess_pixels import cutout

STAR = "6109325588241559296"
HERE = gaia_north.OUT / "south"
SHORT, LONG = 0.2, 13.0
FAP, NEIGHBOUR_FAP, SAME, FEWEST = 0.001, 0.01, 0.02, 4


def curve(x, sectors):
    """(times, magnitudes from usual) over every sector, each with a straight line in time taken out."""
    ts, ms = [], []
    for sector in sectors:
        try:
            t, images, where = cutout(x["source_id"], sector, x)
        except (requests.RequestException, OSError, ValueError) as e:
            print(f"  {x['source_id']} sector {sector}: {type(e).__name__}"[:120], flush=True)
            continue
        got = light(t, images, where, x)
        if not got:
            continue
        t, off = got[0], got[1]
        off = off - np.polyval(np.polyfit(t - t.mean(), off, 1), t - t.mean())
        ts.append(t)
        ms.append(off)
    return (np.concatenate(ts), np.concatenate(ms)) if ts else None


def search(t, m):
    from astropy.timeseries import LombScargle
    ls = LombScargle(t, m)
    frequency = np.linspace(1 / LONG, 1 / SHORT, 200000)
    power = ls.power(frequency)
    k = int(np.argmax(power))
    model = ls.model(np.linspace(0, 1 / frequency[k], 200), frequency[k])
    return {"period": float(1 / frequency[k]), "semi_amplitude": float((model.max() - model.min()) / 2),
            "false_alarm": float(ls.false_alarm_probability(power[k], minimum_frequency=1 / LONG, maximum_frequency=1 / SHORT)),
            "points": len(t), "scatter": float(1.4826 * np.median(np.abs(m - np.median(m))))}


def main():
    control = list(json.loads((HERE / "f_star_control.json").read_text(encoding="utf-8"))["control"])
    rows = {r["source_id"]: {"source_id": r["source_id"], "ra": float(r["ra"]), "dec": float(r["dec"]), "phot_g_mean_mag": float(r["phot_g_mean_mag"])}
            for r in ask(f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE source_id IN ({', '.join([STAR, *control])})")}
    x = rows[STAR]
    listed = requests.get("https://mast.stsci.edu/tesscut/api/v0.1/sector", params={"ra": x["ra"], "dec": x["dec"], "radius": "0m"}, timeout=180).json().get("results", [])
    sectors = sorted({int(s["sector"]) for s in listed if int(s["sector"]) < 1000})
    out = {"sectors": sectors, "stars": {}}
    for star in [STAR, *control]:
        got = curve(rows[star], sectors)
        out["stars"][star] = search(*got) if got else None
        print(star, out["stars"][star], flush=True)
    mine, theirs = out["stars"][STAR], [v for k, v in out["stars"].items() if k != STAR and v]
    if not sectors or mine is None or len(theirs) < FEWEST:
        verdict = "not testable"
    elif any(abs(v["period"] - mine["period"]) <= SAME * mine["period"] and v["false_alarm"] < NEIGHBOUR_FAP for v in theirs):
        verdict = "shared"
    elif mine["false_alarm"] < FAP and mine["semi_amplitude"] > max(v["semi_amplitude"] for v in theirs):
        verdict = "a period of its own"
    else:
        verdict = "none shown"
    out["verdict"] = verdict
    (HERE / "f_star_tess.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(verdict)


if __name__ == "__main__":
    main()
