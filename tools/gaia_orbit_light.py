"""Orbits beside odd light (S25): every star of the fade lists held against OpenOrbit's whole catalogue, and fades timed against conjunction.

    python tools/gaia_orbit_light.py      fades/openorbit_ours.json and fades/openorbit_conjunctions.json, read from the local copy that
                                          `gaia_open_orbits.py get` makes (data/catalogues/openorbit/OpenOrbit_v2.4.fits)

OpenOrbit (arXiv:2612.30798) refits every DR4 epoch-astrometry orbit with gaiamock's DR4 module; flag_bits 0 is an orbit that passes all
its tests. A companion that passes in front of the star, with a disc or dust about it, would dim the star near conjunction, which the
orbit foretells: conjunction comes when the true anomaly plus the argument of periastron is 90 or 270 degrees. An astrometric orbit
cannot tell which of the two is the companion in front (the photocentre's periastron is the star's, or 180 degrees from it, as the
companion is dark or bright), so both count. OpenOrbit's t_periastron_days is counted from J2017.5, DR4's reference epoch (checked on
Gaia BH3: 57936.4 + 242.0 = MJD 58178.4, the paper's 58176.5 within its error).

For each graded "not explained" star with a sound orbit and fade times (fades/events.json), the median distance of its fades from the
nearest conjunction, in parts of the period, against DRAWS sets of as many times drawn evenly over the same span. Fades of one night are
not independent, so a small chance here is a reason to look, not a result.
"""
import json
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FADES = ROOT / "data" / "analysis" / "gaia_overlap" / "fades"
CATALOGUE = ROOT / "data" / "catalogues" / "openorbit" / "OpenOrbit_v2.4.fits"
REF = 57936.375                   # J2017.5 as MJD
DRAWS, SEED = 2000, 20261226


def ours():
    """{source_id: set of lists it is on}, and {source_id: grade}."""
    lists, grades = {}, {}
    for f in [FADES / "list.json", *FADES.glob("guard*/list.json"), *FADES.glob("guard*/supported/list.json")]:
        name = f.parent.relative_to(FADES).as_posix() if f.parent != FADES else "main"
        for x in json.loads(f.read_text(encoding="utf-8"))["stars"]:
            lists.setdefault(int(x["source_id"]), set()).add(name)
    for f in [FADES / "confidence.json", *FADES.glob("guard*/supported/confidence.json")]:
        for s, v in json.loads(f.read_text(encoding="utf-8")).items():
            grades[int(s)] = v.get("level")
    return lists, grades


def conjunctions(period, e, omega, t_peri, start, end):
    """The times in [start, end] when true anomaly + omega is 90 or 270 degrees."""
    out = []
    for target in (90.0, 270.0):
        nu = np.radians(target - omega)
        ecc = 2 * np.arctan2(np.sqrt(1 - e) * np.sin(nu / 2), np.sqrt(1 + e) * np.cos(nu / 2))
        t0 = t_peri + (ecc - e * np.sin(ecc)) / (2 * np.pi) * period
        k = np.arange(np.floor((start - t0) / period) - 1, np.ceil((end - t0) / period) + 2)
        out += [t for t in t0 + k * period if start <= t <= end]
    return np.array(sorted(out))


def main():
    from astropy.io import fits
    lists, grades = ours()
    data = fits.open(CATALOGUE, memmap=True)[1].data
    sid = np.asarray(data["source_id"])
    ids = np.array(sorted(lists))
    at = np.searchsorted(sid, ids)
    found = (at < len(sid)) & (sid[np.minimum(at, len(sid) - 1)] == ids)
    rows = []
    for s, i in zip(ids[found], at[found]):
        r = data[i]
        rows.append({"source_id": str(s), "lists": sorted(lists[s]), "grade": grades.get(int(s)), "flag_bits": int(r["flag_bits"]),
                     "period": float(r["period_days"]), "period_error": float(r["sigma_period_days"]), "e": float(r["eccentricity"]),
                     "omega": float(r["arg_periastron_deg"]), "t_peri": REF + float(r["t_periastron_days"]),
                     "inclination": float(r["inclination_deg"]), "a0_over_error": float(r["a0_over_error"]),
                     "mass_function": float(r["mass_function_msun"]), "G": float(r["phot_g_mean_mag"])})
    sound = [x for x in rows if x["flag_bits"] == 0]
    print(f"{len(lists)} stars on the lists, {len(rows)} with an OpenOrbit row, {len(sound)} sound; by grade:",
          dict(Counter(x["grade"] for x in sound)))
    (FADES / "openorbit_ours.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8")
    events = json.loads((FADES / "events.json").read_text(encoding="utf-8"))
    rng, out = np.random.default_rng(SEED), {}
    for x in sound:
        fades = (events.get(x["source_id"]) or {}).get("fades") or []
        if x["grade"] != "not explained" or not fades:
            continue
        t = np.array([f[0] for f in fades])
        c = conjunctions(x["period"], x["e"], x["omega"], x["t_peri"], t.min() - 2 * x["period"], t.max() + 2 * x["period"])
        apart = lambda ts: np.median([np.min(np.abs(c - u)) for u in ts]) / x["period"]   # noqa: E731
        seen = apart(t)
        lo, hi = (t.min(), t.max()) if len(t) > 1 and np.ptp(t) > x["period"] else (t.min() - x["period"], t.min() + x["period"])
        drawn = np.array([apart(rng.uniform(lo, hi, len(t))) for _ in range(DRAWS)])
        out[x["source_id"]] = {"period": x["period"], "e": x["e"], "inclination": x["inclination"], "fades": t.tolist(),
                               "nearest conjunction, days": [float(np.min(np.abs(c - u))) for u in t],
                               "median apart, parts of the period": float(seen), "chance": float((drawn <= seen).mean())}
    (FADES / "openorbit_conjunctions.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    for s, v in sorted(out.items(), key=lambda kv: kv[1]["chance"]):
        print(s, f"P {v['period']:.1f} d, e {v['e']:.2f}, i {v['inclination']:.0f}", [round(d, 1) for d in v["nearest conjunction, days"]],
              f"chance {v['chance']:.3f}")


if __name__ == "__main__":
    main()
