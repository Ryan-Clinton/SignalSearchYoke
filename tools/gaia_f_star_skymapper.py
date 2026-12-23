"""6109325588241559296, the southern F star: the colour of its fade in SkyMapper's six bands, against its neighbours (S6)

    .venv-gaia\\Scripts\\python tools/gaia_f_star_skymapper.py      data/analysis/gaia_overlap/south/f_star_skymapper.json

Gaia's own colours have it fading more in blue (BP about 1.4 times RP, 2019 to 2020; looked at, not a test). SkyMapper DR4 imaged it in u, v, g, r,
i and z from 2014 to 2021, before the fade and in it (only the dates were looked at before this was written). The test, fixed before any of its
magnitudes or its neighbours' were read:

- **Stars:** the star and the 8 control neighbours of `gaia_f_star_control.py` (`south/f_star_control.json`), each the nearest SkyMapper DR4
  object within 2″ of its Gaia position.
- **Measurements:** `dr4.photometry`'s PSF magnitudes with an error under 0.05 and none of SExtractor's flags 4 to 128 (saturated, truncated,
  blended badly, and the like). In each image, a star's offset is its magnitude less the median of the other stars' in that image (at least 4).
- **The change,** in each band: the median offset of 2019 to 2021 less that of 2014 to 2018 (at least one image in each), for the star and for each
  control star against the others. Its error: 1.4826 times the median absolute change of the control stars, or 0.01, whichever is more.
- **Verdict by band:** **fainter** if the star's change is over 3 errors, **brighter** if under −3, **not seen** otherwise.
- **The colour:** R = the change in g over the change in i, if both are fainter, with its error carried from both. The ratio expected of interstellar
  dust (Wolf and others 2018's SkyMapper coefficients, R_V 3.1) is 1.88; of grey matter, 1.00; of cool spots of 5,000 K over a star of 6,300 K
  (black bodies at g's 510 nm and i's 779 nm), worked out below. **Points to** one if it alone lies within 2 errors of R; **not settled** if more
  than one does or none; **not testable** if g or i is not fainter.
"""
import json
import sys

import numpy as np
import requests

import gaia_ground
from gaia_ground import OUT

HERE = OUT / "south"
TAP = "https://api.skymapper.nci.org.au/public/tap/sync"
STAR = "6109325588241559296"
BANDS = ("u", "v", "g", "r", "i", "z")
BEFORE, DURING = (2014, 2018), (2019, 2021)
DUST = 1.88
GREY = 1.00
SPOT, PHOT = 5000.0, 6300.0
LAMBDA = {"g": 510e-9, "i": 779e-9}
FEWEST = 4


def spots():
    """The g over i ratio of the light lost to cool spots covering a small part of the star."""
    h, c, k = 6.626e-34, 2.998e8, 1.381e-23
    planck = lambda lam, t: 1 / (np.exp(h * c / (lam * k * t)) - 1)                            # noqa: E731
    lost = {b: 1 - planck(lam, SPOT) / planck(lam, PHOT) for b, lam in LAMBDA.items()}
    return float(lost["g"] / lost["i"])


def ask(adql):
    r = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": adql}, timeout=300)
    r.raise_for_status()
    lines = r.text.strip().splitlines()
    if not lines or lines[0].startswith("<"):
        raise RuntimeError(r.text[:300])
    head = lines[0].split(",")
    return [dict(zip(head, line.split(","))) for line in lines[1:]]


def matched(ids):
    rows = gaia_ground.ask(f"SELECT source_id, ra, dec FROM gaiadr4.gaia_source WHERE source_id IN ({', '.join(ids)})")
    out = {}
    for row in rows:
        found = ask(f"SELECT object_id, raj2000, dej2000, DISTANCE(POINT('ICRS', raj2000, dej2000), POINT('ICRS', {row['ra']}, {row['dec']})) AS d "
                    f"FROM dr4.master WHERE 1 = CONTAINS(POINT('ICRS', raj2000, dej2000), CIRCLE('ICRS', {row['ra']}, {row['dec']}, {2 / 3600})) ORDER BY d")
        if found:
            out[str(row["source_id"])] = found[0]["object_id"]
    return out


def year(mjd):
    return int(np.floor((mjd - 51544.5) / 365.25 + 2000))


def main(argv):
    control = list(json.loads((HERE / "f_star_control.json").read_text(encoding="utf-8"))["control"])
    objects = matched([STAR, *control])
    rows = ask("SELECT p.object_id, p.image_id, p.filter, p.mag_psf, p.e_mag_psf, p.flags, i.date FROM dr4.photometry p "
               f"JOIN dr4.images i ON p.image_id = i.image_id WHERE p.object_id IN ({', '.join(objects.values())})")
    gaia_of = {v: k for k, v in objects.items()}
    good = {}
    for r in rows:
        if r["mag_psf"] and r["e_mag_psf"] and float(r["e_mag_psf"]) < 0.05 and not int(r["flags"]) & 252:
            good.setdefault((r["image_id"], r["filter"], year(float(r["date"]))), {})[gaia_of[r["object_id"]]] = float(r["mag_psf"])
    stars = [s for s in [STAR, *control] if s in objects]

    def change(who, band):
        offs = {"before": [], "during": []}
        for (_, b, y), mags in good.items():
            others = [m for s, m in mags.items() if s != who]
            if b != band or who not in mags or len(others) < FEWEST:
                continue
            when = "before" if BEFORE[0] <= y <= BEFORE[1] else "during" if DURING[0] <= y <= DURING[1] else None
            if when:
                offs[when].append(mags[who] - np.median(others))
        if not offs["before"] or not offs["during"]:
            return None, {k: len(v) for k, v in offs.items()}
        return float(np.median(offs["during"]) - np.median(offs["before"])), {k: len(v) for k, v in offs.items()}

    bands = {}
    for b in BANDS:
        star, n = change(STAR, b)
        theirs = [c for c in (change(s, b)[0] for s in stars if s != STAR) if c is not None]
        err = max(1.4826 * float(np.median(np.abs(theirs))), 0.01) if theirs else None
        verdict = "not testable" if star is None or err is None else "fainter" if star > 3 * err else "brighter" if star < -3 * err else "not seen"
        bands[b] = {"change": star, "error": err, "images": n, "controls": theirs, "verdict": verdict}
    expected = {"interstellar dust": DUST, "grey": GREY, f"cool spots ({SPOT:.0f} K)": round(spots(), 3)}
    g, i = bands["g"], bands["i"]
    if g["verdict"] == "fainter" and i["verdict"] == "fainter":
        ratio = g["change"] / i["change"]
        err = abs(ratio) * np.hypot(g["error"] / g["change"], i["error"] / i["change"])
        near = [k for k, v in expected.items() if abs(v - ratio) <= 2 * err]
        colour = {"ratio": ratio, "error": float(err), "within 2 errors": near,
                  "verdict": f"points to {near[0]}" if len(near) == 1 else "not settled"}
    else:
        colour = {"verdict": "not testable"}
    out = {"matched": objects, "expected g over i": expected, "bands": bands, "colour": colour}
    (HERE / "f_star_skymapper.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({b: {k: v for k, v in x.items() if k != "controls"} for b, x in bands.items()}, indent=1))
    print(json.dumps(colour), expected)


if __name__ == "__main__":
    main(sys.argv[1:])
