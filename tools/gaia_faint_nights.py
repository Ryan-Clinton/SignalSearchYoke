"""1861222084858776576: its faint nights outside its eclipses, put against the other stars the same ASAS-SN cameras measured those nights (S10).

    python tools/gaia_faint_nights.py      data/analysis/gaia_overlap/fades/faint_nights.json

Its eclipses (TESS, 3.267355 days, 0.06 mag) are its own, and Gaia's fade of August 2016 fell outside them; ASAS-SN saw that night faint too, and 11
more nights besides (gaia-fades.md; found by looking, 22 December 2026). The test, fixed before any other star's measurements are read:

- **Its faint nights:** nights (whole MJD) more than half an eclipse and 0.05 days from any of its eclipses, with 2 measurements or more, whose
  median is over 0.08 mag below each camera and filter's usual.
- **The control:** every other star whose ASAS-SN measurements are kept (data/analysis/gaia_overlap/ground/*.csv, not ztf-), each camera and
  filter less its median; for each faint night and each camera that saw the star faint, the share of the others it measured that night whose median
  is over 0.08 mag faint.
- **Verdict per night:** **the star's** if the camera measured 10 others or more that night and under 5% of them were faint; **the camera's** if 5% or
  more were; **not checked** if under 10 others.
"""
import csv
import json

import numpy as np

from gaia_fades_period import HERE

STAR = "1861222084858776576"
FAINT, ENOUGH, SHARE = 0.08, 10, 0.05
GROUND = HERE.parent / "ground"


def nights(path):
    """{(night, camera+band): median off the usual}."""
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    by = {}
    for r in rows:
        by.setdefault(r["camera"] + r["band"], []).append((float(r["bjd"]) - 2400000.5, float(r["mag"])))
    out = {}
    for cam, v in by.items():
        usual = np.median([m for _, m in v])
        each = {}
        for t, m in v:
            each.setdefault(int(np.floor(t)), []).append(m - usual)
        out.update({(n, cam): float(np.median(ms)) for n, ms in each.items() if len(ms) >= 2})
    return out


def main():
    fit = json.loads((HERE / "two_sets_fit.json").read_text(encoding="utf-8"))[STAR]
    period, middle, length = fit["period"], fit["middle"], fit["length, hours"] / 24
    own = nights(GROUND / f"{STAR}.csv")
    faint = {}
    for (n, cam), m in own.items():
        d = abs(((n + 0.5 - middle) / period + 0.5) % 1 - 0.5) * period
        if m > FAINT and d > length / 2 + 0.05 + 0.5:
            faint.setdefault(n, {})[cam] = m
    others = {}
    for p in GROUND.glob("*.csv"):
        if p.name.startswith("ztf-") or p.stem == STAR:
            continue
        for (n, cam), m in nights(p).items():
            if n in faint and cam in faint[n]:
                others.setdefault((n, cam), []).append(m)
    out = {}
    for n, cams in sorted(faint.items()):
        each = {}
        for cam, m in cams.items():
            o = others.get((n, cam), [])
            share = float(np.mean(np.array(o) > FAINT)) if o else None
            each[cam] = {"star": round(m, 3), "others": len(o), "share faint": share,
                         "verdict": "not checked" if len(o) < ENOUGH else "the camera's" if share >= SHARE else "the star's"}
        out[str(n)] = each
        print(n, each, flush=True)
    (HERE / "faint_nights.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
