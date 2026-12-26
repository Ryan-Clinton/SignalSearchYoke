"""Orbits beside odd light (S25): every star of the fade lists held against OpenOrbit's whole catalogue, and fades timed against conjunction.

    python tools/gaia_orbit_light.py      fades/openorbit_ours.json and fades/openorbit_conjunctions.json, read from the local copy that
                                          `gaia_open_orbits.py get` makes (data/catalogues/openorbit/OpenOrbit_v2.4.fits)
    python tools/gaia_orbit_light.py whole  DR4's own astrometric orbits for every northern star brighter than G 14 (north/orbit, kept by
                                          `gaia_everyone.py fetch north`) against OpenOrbit's: north/openorbit_vs_dr4.json
    python tools/gaia_orbit_light.py vsx  those that differ and the eclipsing pairs with another wobble, against the whole of VSX (north/
                                          vsx_whole, within 3 arcseconds of OpenOrbit's place) and the fade lists: north/openorbit_vs_dr4_vsx.json
    python tools/gaia_orbit_light.py spots  every sound OpenOrbit orbit of the northern G < 14 stars held by DR4 against VSX's spotted and
                                          active stars (ROT, BY, RS) with a period: how many orbits sit near the rotation: north/openorbit_spots.json

OpenOrbit (arXiv:2612.30798) refits every DR4 epoch-astrometry orbit with gaiamock's DR4 module; flag_bits 0 is an orbit that passes all
its tests. A companion that passes in front of the star, with a disc or dust about it, would dim the star near conjunction, which the
orbit foretells: conjunction comes when the true anomaly plus the argument of periastron is 90 or 270 degrees. An astrometric orbit
cannot tell which of the two is the companion in front (the photocentre's periastron is the star's, or 180 degrees from it, as the
companion is dark or bright), so both count. OpenOrbit's t_periastron_days is counted from J2017.5, DR4's reference epoch (checked on
Gaia BH3: 57936.4 + 242.0 = MJD 58178.4, the paper's 58176.5 within its error).

For each graded "not explained" star with a sound orbit and fade times (fades/events.json), the median distance of its fades from the
nearest conjunction, in parts of the period, against DRAWS sets of as many times drawn evenly over the same span. Fades of one night are
not independent, so a small chance here is a reason to look, not a result.

`whole`: for each star with an astrometric orbit from DR4 (Orbital, AstroSpectroSB1, OrbitalAlternative, OrbitalPoorlyConstrained; the
first of these kinds a star has) and each with a sound OpenOrbit orbit: the two agree when their periods lie within AGREE of their joint
errors or 2 per cent; otherwise they differ, and a ratio within 2 per cent of a whole number or its inverse (2 to 5) is marked as a
harmonic. A star with an eclipsing solution in DR4 and a sound OpenOrbit orbit of another period is listed apart: the eclipses and the
wobble may be two orbits, a triple. Two fitting methods on the same measurements, not an independent check.
"""
import json
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FADES = ROOT / "data" / "analysis" / "gaia_overlap" / "fades"
CATALOGUE = ROOT / "data" / "catalogues" / "openorbit" / "OpenOrbit_v2.4.fits"
REF = 57936.375                   # J2017.5 as MJD
NORTH = ROOT / "data" / "analysis" / "gaia_overlap" / "north"
ASTROMETRIC = ("Orbital", "AstroSpectroSB1", "OrbitalAlternative", "OrbitalPoorlyConstrained")
AGREE = 3.0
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


def harmonic(ratio):
    """The whole number n (2 to 5) with ratio within 2 per cent of n or 1/n, else None."""
    for n in range(2, 6):
        if abs(ratio / n - 1) < 0.02 or abs(ratio * n - 1) < 0.02:
            return n
    return None


def whole():
    import pyarrow as pa
    import pyarrow.parquet as pq
    from astropy.io import fits
    t = pa.concat_tables([pq.read_table(f, columns=["source_id", "solution_type", "period", "period_error"])
                          for f in sorted((NORTH / "orbit").glob("*.parquet"))], promote_options="permissive").to_pydict()
    dr4, eclipsing = {}, {}
    rank = {k: n for n, k in enumerate(ASTROMETRIC)}
    for s, kind, p, e in zip(t["source_id"], t["solution_type"], t["period"], t["period_error"]):
        if p is None:
            continue
        if kind in rank and (s not in dr4 or rank[kind] < rank[dr4[s][0]]):
            dr4[s] = (kind, p, e or 0.0)
        elif kind.startswith("Eclipsing"):
            eclipsing[s] = p
    data = fits.open(CATALOGUE, memmap=True)[1].data
    sid = np.asarray(data["source_id"])
    flag = np.asarray(data["flag_bits"])
    period = np.asarray(data["period_days"], float)
    error = np.asarray(data["sigma_period_days"], float)
    wanted = np.array(sorted(set(dr4) | set(eclipsing)), dtype=np.int64)
    at = np.searchsorted(sid, wanted)
    there = (at < len(sid)) & (sid[np.minimum(at, len(sid) - 1)] == wanted)
    oo = {int(s): (int(flag[i]), float(period[i]), float(error[i])) for s, i in zip(wanted[there], at[there])}
    count = Counter()
    differ, triples, oo_only = [], [], []
    for s, (kind, p, e) in dr4.items():
        mine = oo.get(s)
        if not mine or mine[0] != 0:
            count["DR4 only (no sound OpenOrbit orbit)"] += 1
            continue
        q, eq = mine[1], mine[2]
        if abs(p - q) <= max(AGREE * (e ** 2 + eq ** 2) ** 0.5, 0.02 * p):
            count["agree"] += 1
        else:
            n = harmonic(p / q)
            count["differ, harmonic" if n else "differ"] += 1
            differ.append({"source_id": str(s), "DR4 kind": kind, "DR4 period": p, "DR4 error": e, "OpenOrbit period": q,
                           "OpenOrbit error": eq, "harmonic": n})
    for s, (f, q, eq) in oo.items():
        if f == 0 and s not in dr4:
            if s in eclipsing:
                ratio = q / eclipsing[s]
                (oo_only if harmonic(ratio) or abs(ratio - 1) < 0.02 else triples).append(
                    {"source_id": str(s), "OpenOrbit period": q, "OpenOrbit error": eq, "eclipse period": eclipsing[s], "ratio": ratio})
                count["sound OpenOrbit orbit, DR4 eclipsing only" + ("" if harmonic(ratio) or abs(ratio - 1) < 0.02 else ", another period")] += 1
            else:
                count["sound OpenOrbit orbit, nothing from DR4"] += 1
    out = {"count": dict(count), "differ": differ, "eclipses and another wobble": sorted(triples, key=lambda x: -x["ratio"]),
           "eclipses and the same wobble": oo_only}
    (NORTH / "openorbit_vs_dr4.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out["count"], indent=1))


def vsx():
    from astropy.coordinates import SkyCoord, match_coordinates_sky
    import astropy.units as u
    from astropy.io import fits
    o = json.loads((NORTH / "openorbit_vs_dr4.json").read_text(encoding="utf-8"))
    groups = {"eclipses and another wobble": {int(x["source_id"]): x for x in o["eclipses and another wobble"]},
              "differ": {int(x["source_id"]): x for x in o["differ"]}}
    want = np.array(sorted(set().union(*groups.values())), dtype=np.int64)
    data = fits.open(CATALOGUE, memmap=True)[1].data
    sid = np.asarray(data["source_id"])
    at = np.searchsorted(sid, want)
    ra, dec = np.asarray(data["ra"], float)[at], np.asarray(data["dec"], float)[at]
    table = [x for f in sorted((NORTH / "vsx_whole").glob("*.json")) for x in json.loads(f.read_text(encoding="utf-8"))]
    near, apart, _ = match_coordinates_sky(SkyCoord(ra * u.deg, dec * u.deg),
                                           SkyCoord([x[0] for x in table] * u.deg, [x[1] for x in table] * u.deg))
    listed = {int(s): table[k] for s, k, d in zip(want, near, apart.arcsec) if d < 3}
    lists, _ = ours()
    out = {}
    for name, group in groups.items():
        kinds = Counter(str(listed[s][3]) for s in group if s in listed)
        print(f"{name}: {len(group)}, in VSX {sum(s in listed for s in group)}, on the fade lists {sum(s in lists for s in group)};",
              kinds.most_common(8))
        out[name] = {str(s): {**v, "VSX": listed.get(s), "on the fade lists": sorted(lists.get(s, []))} for s, v in group.items()}
    (NORTH / "openorbit_vs_dr4_vsx.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


SPOTTED = ("ROT", "BY", "RS")


def spots():
    """Sound OpenOrbit orbits of stars with a DR4 orbit, beside VSX's spotted stars: the ratio of the orbit's period to the rotation's."""
    import pyarrow.parquet as pq
    from astropy.coordinates import SkyCoord, match_coordinates_sky
    import astropy.units as u
    from astropy.io import fits
    held = np.unique(np.concatenate([pq.read_table(f, columns=["source_id"]).column(0).to_numpy()
                                     for f in sorted((NORTH / "orbit").glob("*.parquet"))]))
    data = fits.open(CATALOGUE, memmap=True)[1].data
    sid = np.asarray(data["source_id"])
    sound = np.asarray(data["flag_bits"]) == 0
    at = np.searchsorted(sid, held)
    ok = (at < len(sid)) & (sid[np.minimum(at, len(sid) - 1)] == held)
    at = at[ok][sound[at[ok]]]
    ra, dec = np.asarray(data["ra"], float)[at], np.asarray(data["dec"], float)[at]
    period = np.asarray(data["period_days"], float)[at]
    table = []
    for f in sorted((NORTH / "vsx_whole").glob("*.json")):
        for x in json.loads(f.read_text(encoding="utf-8")):
            kind = str(x[3]).split(":")[0]
            try:
                p = float(x[4])
            except (TypeError, ValueError):
                continue
            if p > 0 and any(k in kind.split("|") or k in kind.split("+") or kind == k for k in SPOTTED):
                table.append((x[0], x[1], x[2], kind, p))
    print(f"{len(at)} sound OpenOrbit orbits among the stars DR4 gives an orbit; {len(table)} spotted stars in VSX with a period", flush=True)
    near, apart, _ = match_coordinates_sky(SkyCoord([x[0] for x in table] * u.deg, [x[1] for x in table] * u.deg),
                                           SkyCoord(ra * u.deg, dec * u.deg))
    rows = []
    for x, k, d in zip(table, near, apart.arcsec):
        if d < 3:
            ratio = period[k] / x[4]
            rows.append({"source_id": str(sid[at[k]]), "VSX": x[2], "kind": x[3], "rotation": x[4], "OpenOrbit period": float(period[k]),
                         "ratio": float(ratio)})
    ratios = np.array([x["ratio"] for x in rows])
    bands = {"0.5 to 1.1 of the rotation": int(((ratios > 0.5) & (ratios < 1.1)).sum()), "1.1 to 3": int(((ratios >= 1.1) & (ratios < 3)).sum()),
             "3 or more": int((ratios >= 3).sum()), "under 0.5": int((ratios <= 0.5).sum())}
    print(f"{len(rows)} spotted stars with a sound OpenOrbit orbit:", bands)
    (NORTH / "openorbit_spots.json").write_text(json.dumps({"bands": bands, "stars": rows}, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys
    {"whole": whole, "vsx": vsx, "spots": spots}.get((sys.argv[1:] or [""])[0], main)()
