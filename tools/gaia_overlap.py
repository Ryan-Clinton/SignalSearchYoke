"""Stars already reported as strange in Gaia that lie in a radio beam aimed at a
named star: the first, partial count (docs/gaia-dr4-proposal.md, step 1). It
leaves out the sky fields and the 28,408 stars of the catalogue's run list that
its own file gives no place for; tools/gaia_census.py counts both, and uses this
file's inputs and helpers.

The catalogue's first and last event times are those of its first and last
marked measurements, not a dip's beginning and end.

    python tools/gaia_overlap.py        downloads the inputs once, prints and saves the counts

Inputs, both pinned: SETI Commons' list of Breakthrough Listen pointings at
named stars (Apache 2.0, a fixed commit), and the Gaia DR4 dip candidate
catalogue v1.0.0 (Zenodo 25324447, CC BY-NC 4.0), checked by SHA-256.

The archive's records give most southern targets a wrong declination, by a
few known sign mistakes. Where the list names one of those, the star's own
position is used; any other pointing keeps its recorded position. Pointings at
fields rather than named stars (the Galactic plane survey) are not in the list.
A star is in a beam within half the half-power width of its centre. Gaia's
times are barycentric and the recordings' UTC: minutes apart, not corrected,
and the counts are of days.
"""
import csv
import hashlib
import json
from pathlib import Path

import numpy as np
import requests

OUT = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap"
COMMONS = "66b0d2d49475fc56a77f676b9b96f587cf0abdbf"
INPUTS = {
    "pointings.csv": (f"https://raw.githubusercontent.com/torlakciksahin/seticommons/{COMMONS}"
                      "/searches/bl-pointing-audit/results/pointings.csv",
                      "d3c6c1088919ec307863250ed418fb3bd35d9915a753691066520199dbfd55c7"),
    "01_candidates_v1.csv": ("https://zenodo.org/api/records/25324447/files/01_candidates_v1.csv/content",
                             "446f0ce71afbd82bd7fe37ac0db4ac66a2cfc9b59b4eca03ee3616184e490127"),
}
SIGN_ERRORS = "ABF"             # the list's names for the declination sign mistakes start with these
GAIA_MJD = 55197.0              # MJD of Gaia's time zero, BJD 2455197.5
SPAN = (56863.0, 58868.0)       # DR4's observations, 25 July 2014 to 20 January 2020
WITHIN_DAYS = (0, 1, 10, 30, 100)


def fetch(name):
    url, sha = INPUTS[name]
    path = OUT / "inputs" / name
    if not path.exists():
        reply = requests.get(url, timeout=600)
        reply.raise_for_status()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(reply.content)
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != sha:
        raise SystemExit(f"{name}: SHA-256 {got}, expected {sha}")
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def unit(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec)
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], -1)


def days_outside(start, end, mjd):
    """Days from the nearest time in mjd to the stretch from start to end, 0 inside it."""
    return float(np.maximum(np.maximum(start - mjd, mjd - end), 0).min())


def main():
    looks = [p for p in fetch("pointings.csv") if p["telescope"] in ("GBT", "Parkes") and p["fwhm_arcmin"]]
    fixed = [p["error_family"][:1] in tuple(SIGN_ERRORS) for p in looks]
    beam = unit(np.array([float(p["star_ra" if f else "ra"]) for p, f in zip(looks, fixed)]),
                np.array([float(p["star_dec" if f else "dec"]) for p, f in zip(looks, fixed)]))
    edge = np.cos(np.radians([float(p["fwhm_arcmin"]) / 120 for p in looks]))
    mjd = np.array([float(p["mjd"]) for p in looks])
    targets = {p["gaia_dr4_source_id"] for p in looks} - {""}

    stars = [s for s in fetch("01_candidates_v1.csv") if s["ra_icrs_deg"] and s["dec_icrs_deg"]]
    places = unit(np.array([float(s["ra_icrs_deg"]) for s in stars]), np.array([float(s["dec_icrs_deg"]) for s in stars]))
    found = []
    for star, place in zip(stars, places):
        at = np.flatnonzero(beam @ place >= edge)
        if not len(at):
            continue
        start, end = star["t_first_event"], star["t_last_event"] or star["t_first_event"]
        away = days_outside(float(start) + GAIA_MJD, float(end) + GAIA_MJD, mjd[at]) if start else None
        found.append({"source_id": star["source_id"], "class": star["candidate_class"], "recordings": len(at),
                      "in_gaia_span": bool(((mjd[at] >= SPAN[0]) & (mjd[at] <= SPAN[1])).any()),
                      "is_target": star["source_id"] in targets, "days_from_marks": away})
    timed = [f["days_from_marks"] for f in found if f["days_from_marks"] is not None]
    result = {"pointings": len(looks), "positions_corrected": sum(fixed), "target_stars": len(targets),
              "catalogue_stars": len(stars), "in_a_beam": len(found),
              "in_a_beam_in_gaia_span": sum(f["in_gaia_span"] for f in found),
              "in_a_beam_as_target": sum(f["is_target"] for f in found), "with_marked_times": len(timed),
              "recorded_within_days_of_marks": {str(d): sum(t <= d for t in timed) for d in WITHIN_DAYS},
              "stars": sorted(found, key=lambda f: int(f["source_id"]))}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "result.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "stars"}, indent=1))


if __name__ == "__main__":
    main()
