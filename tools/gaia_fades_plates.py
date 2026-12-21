"""A century of photographic plates: Harvard's DASCH light curves of the short fades no ordinary explanation fits.

    python tools/gaia_fades_plates.py [SOURCE_ID ...]      data/analysis/gaia_overlap/fades/plates.json; the curves in fades/dasch/

Tabby's star was first said to fade over the last century from these plates. DASCH DR7's public web API (no key, lower rate limits;
https://dasch.cfa.harvard.edu/dr7/web-apis) finds the star in its APASS-based catalogue within MATCH arcseconds of Gaia's place, and gives every plate's
measurement. Kept, as DASCH's reduction guide has it: a calibrated magnitude (magcal_magdep), not rejected (reject_flag 0), and a plate whose local limit
is LIMIT or more fainter than the star, so that a fade could be seen. Said for each star: the median and scatter of each decade, the change from the first
decade with SOME plates to the last, and the plates FAINT scatters or more fainter than the star's median, with their years. A plate is noisy: one faint
plate is a lead, never a fade, and a trend of a tenth of a magnitude can be the calibration's.
"""
import csv
import io
import json
import sys
import time

import numpy as np
import requests

from gaia_fades_period import HERE

API = "https://api.starglass.cfa.harvard.edu/public/dasch/dr7/"
MATCH = 5.0
LIMIT = 0.75
SOME = 10
FAINT = 4.0
DEEP = 0.08


def post(endpoint, body):
    for wait in (0, 10, 60, 180):
        time.sleep(wait)
        try:
            got = requests.post(API + endpoint, json=body, timeout=600)
            if got.ok:
                return got.json()
        except requests.RequestException:
            continue
    return None


def curve(star, ra, dec):
    """The star's DASCH rows as dicts, or a reason there are none."""
    path = HERE / "dasch" / f"{star}.csv"
    if not path.exists():
        found = post("querycat", {"refcat": "apass", "ra_deg": ra, "dec_deg": dec, "radius_arcsec": MATCH})
        if found is None:
            return "DASCH gave no answer"
        rows = list(csv.DictReader(io.StringIO("\n".join(found))))
        if not rows:
            return f"nothing in DASCH's catalogue within {MATCH} arcseconds"
        near = min(rows, key=lambda r: float(r["dra_asec"]) ** 2 + float(r["ddec_asec"]) ** 2)
        got = post("lightcurve", {"refcat": "apass", "ref_number": int(near["ref_number"]), "gsc_bin_index": int(near["gsc_bin_index"])})
        if got is None:
            return "DASCH gave no light curve"
        path.parent.mkdir(exist_ok=True)
        path.write_text("\n".join(got), encoding="utf-8")
    return list(csv.DictReader(io.StringIO(path.read_text(encoding="utf-8"))))


def summary(rows):
    def num(r, k):
        return float(r[k]) if r[k] not in ("", None) else np.nan
    rows = [r for r in rows if r["magcal_magdep"] not in ("", None)]
    if not rows:
        return {"plates kept": 0}
    jd, mag, limit = (np.array([num(r, k) for r in rows]) for k in ("date_jd", "magcal_magdep", "limiting_mag_local"))
    reject = np.array([int(r["reject_flag"] or 0) for r in rows])
    keep = (reject == 0) & np.isfinite(mag) & (limit > mag + LIMIT)
    year, mag = 2000 + (jd[keep] - 2451545) / 365.25, mag[keep]
    if len(mag) < SOME:
        return {"plates kept": int(len(mag))}
    middle = float(np.median(mag))
    spread = 1.4826 * float(np.median(np.abs(mag - middle)))
    decades = {}
    for a in range(int(year.min() // 10 * 10), int(year.max()) + 1, 10):
        s = (year >= a) & (year < a + 10)
        if s.sum() >= SOME:
            decades[str(a)] = {"plates": int(s.sum()), "median": round(float(np.median(mag[s])), 3)}
    faint = mag > middle + FAINT * spread
    ends = list(decades.values())
    return {"plates kept": int(len(mag)), "years": [round(float(year.min()), 1), round(float(year.max()), 1)], "median": round(middle, 3),
            "scatter": round(spread, 3), "decades": decades, "first to last decade": round(ends[-1]["median"] - ends[0]["median"], 3) if len(ends) > 1 else None,
            "faint plates": [round(float(y), 2) for y in year[faint]]}


def main(names):
    graded = json.loads((HERE / "confidence.json").read_text(encoding="utf-8"))
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    left = names or [s for s, v in graded.items() if v["level"] == "not explained" and s in stars and "over a day apart" not in stars[s]["kind"]
                     and max(f["depth"] for f in stars[s]["fades"]) >= DEEP]
    path = HERE / "plates.json"
    out = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    for s in left:
        got = curve(s, stars[s]["ra"], stars[s]["dec"])
        out[s] = {"why none": got} if isinstance(got, str) else summary(got)
        path.write_text(json.dumps(out, indent=1), encoding="utf-8")
        v = out[s]
        print(f"{s}: {v.get('why none') or str(v['plates kept']) + ' plates'}" + (f", {v['years']}, median {v['median']} scatter {v['scatter']}, "
              f"first to last decade {v['first to last decade']}, {len(v['faint plates'])} faint plates {v['faint plates'][:8]}" if "median" in v else ""), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
