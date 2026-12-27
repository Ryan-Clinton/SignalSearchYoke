"""Where Gaia DR4 and OpenOrbit fit different periods to the same wobble, which do the star's velocities follow?

    python tools/gaia_orbit_rv.py [dr4 | rejected | ooonly | pole]

Reads APOGEE DR17's visit velocities (data/catalogues/apogee/allVisit-dr17-synspec_rev1.fits, a public table) and OpenOrbit
(data/catalogues/openorbit/OpenOrbit_v2.4.fits), against the northern DR4 orbits (north of -5 degrees, any magnitude: `gaia_everyone.py fetch north` reads the orbit table without
the G 14 limit it puts on the stars) that `gaia_orbit_light.py whole` compared.
Writes data/analysis/gaia_overlap/north/openorbit_vs_dr4_rv.json.

The velocities are measured by a spectrograph, apart from Gaia's astrometry, so they are an independent check of which period is right,
where both fits use the same astrometry. The test, fixed before any velocity was read:

- A star is matched to APOGEE within 3 arcseconds of OpenOrbit's position. Its visits count where the velocity and its error are finite,
  the error is under 5 km/s and the velocity within 1000 km/s; a floor of 0.2 km/s is added to each error in quadrature. A star needs
  6 such visits.
- At a period P the velocities are fitted with a circular orbit (a constant plus a sine and a cosine at P, weighted least squares), and
  chi2(P) is its chi-square. A star's velocities show an orbit when chi2 of a constant less the smaller of chi2(DR4) and chi2(OpenOrbit)
  is over 25. Where they do, they prefer the period whose chi2 is lower by more than 10; otherwise neither.
- The test is calibrated on the stars where DR4 and OpenOrbit agree: each one's shared period against a decoy, that period times a ratio
  drawn at random from the differing stars' own ratios (seed fixed). The share of decided calibration stars where the shared period wins
  is how far a preference among the differing stars can be trusted.
- The circular fit is the same for both periods, so an eccentric orbit fitted badly is fitted badly at each.
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
NORTH = ROOT / "data" / "analysis" / "gaia_overlap" / "north"
VISITS = ROOT / "data" / "catalogues" / "apogee" / "allVisit-dr17-synspec_rev1.fits"
CATALOGUE = ROOT / "data" / "catalogues" / "openorbit" / "OpenOrbit_v2.4.fits"
WITHIN = 3.0            # arcseconds
MIN_VISITS = 6
FLOOR = 0.2             # km/s
SHOWN = 25.0            # chi2 of a constant less the better orbit's
PREFER = 10.0           # chi2 between the two periods
SEED = 20261227


def chi2(t, v, e, period):
    """Chi-square of a constant plus a circular orbit at period, or of a constant alone when period is None."""
    w = 1 / e
    cols = [np.ones_like(t)]
    if period is not None:
        ph = 2 * np.pi * t / period
        cols += [np.sin(ph), np.cos(ph)]
    a = np.column_stack(cols) * w[:, None]
    coef, *_ = np.linalg.lstsq(a, v * w, rcond=None)
    return float(np.sum((a @ coef - v * w) ** 2))


def verdict(t, v, e, p1, p2):
    """'first', 'second', 'neither' or 'no orbit seen', with the three chi-squares."""
    c0, c1, c2 = chi2(t, v, e, None), chi2(t, v, e, p1), chi2(t, v, e, p2)
    if c0 - min(c1, c2) <= SHOWN:
        word = "no orbit seen"
    elif c2 - c1 > PREFER:
        word = "first"
    elif c1 - c2 > PREFER:
        word = "second"
    else:
        word = "neither"
    return word, c0, c1, c2


def visits():
    """APOGEE's good visits: positions, then for each matched star its times (MJD), velocities and errors."""
    from astropy.io import fits
    d = fits.open(VISITS, memmap=True)[1].data
    ra, dec = np.asarray(d["RA"], float), np.asarray(d["DEC"], float)
    jd, vel, err = np.asarray(d["JD"], float), np.asarray(d["VHELIO"], float), np.asarray(d["VRELERR"], float)
    ok = (ra >= 0) & (ra < 360) & (np.abs(dec) <= 90) & np.isfinite(jd) & np.isfinite(vel) & np.isfinite(err) & (err > 0) & (err < 5) \
        & (np.abs(vel) < 1000)
    return ra[ok], dec[ok], jd[ok] - 2400000.5, vel[ok], np.sqrt(err[ok] ** 2 + FLOOR ** 2)


def joined():
    """The DR4 orbits (north of -5 degrees, any magnitude) with a sound OpenOrbit orbit: ids, OpenOrbit's places, periods and errors, and DR4's {id: (kind, period, error)}."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    from astropy.io import fits
    from gaia_orbit_light import ASTROMETRIC
    t = pa.concat_tables([pq.read_table(f, columns=["source_id", "solution_type", "period", "period_error"])
                          for f in sorted((NORTH / "orbit").glob("*.parquet"))], promote_options="permissive").to_pydict()
    rank = {k: n for n, k in enumerate(ASTROMETRIC)}
    dr4 = {}
    for s, kind, p, e in zip(t["source_id"], t["solution_type"], t["period"], t["period_error"]):
        if p is not None and kind in rank and (s not in dr4 or rank[kind] < rank[dr4[s][0]]):
            dr4[s] = (kind, p, e or 0.0)
    oo = fits.open(CATALOGUE, memmap=True)[1].data
    sid = np.asarray(oo["source_id"])
    want = np.array(sorted(dr4), dtype=np.int64)
    at = np.searchsorted(sid, want)
    there = (at < len(sid)) & (sid[np.minimum(at, len(sid) - 1)] == want)
    want, at = want[there], at[there]
    sound = np.asarray(oo["flag_bits"])[at] == 0
    want, at = want[sound], at[sound]
    ora, odec = np.asarray(oo["ra"], float)[at], np.asarray(oo["dec"], float)[at]
    operiod, oerror = np.asarray(oo["period_days"], float)[at], np.asarray(oo["sigma_period_days"], float)[at]
    print(f"{len(want)} DR4 orbits with a sound OpenOrbit orbit", flush=True)
    return want, ora, odec, operiod, oerror, dr4


def group_of(p, e, q, eq):
    from gaia_orbit_light import AGREE, harmonic
    return "agree" if abs(p - q) <= max(AGREE * (e ** 2 + eq ** 2) ** 0.5, 0.02 * p) else ("differ, harmonic" if harmonic(p / q) else "differ")


def main():
    import astropy.units as u
    from astropy.coordinates import SkyCoord, match_coordinates_sky
    want, ora, odec, operiod, oerror, dr4 = joined()
    vra, vdec, vt, vv, ve = visits()
    print(f"{len(vra)} good APOGEE visits", flush=True)
    stars = SkyCoord(ora * u.deg, odec * u.deg)
    k, sep, _ = match_coordinates_sky(SkyCoord(vra * u.deg, vdec * u.deg), stars)
    hit = sep.arcsec < WITHIN
    by = {}
    for i, j in zip(np.nonzero(hit)[0], k[hit]):
        by.setdefault(int(j), []).append(i)
    print(f"{len(by)} of them have an APOGEE visit", flush=True)

    rows = {"agree": [], "differ": [], "differ, harmonic": []}
    for j, idx in by.items():
        if len(idx) < MIN_VISITS:
            continue
        s = int(want[j])
        kind, p, e = dr4[s]
        q, eq = float(operiod[j]), float(oerror[j])
        group = group_of(p, e, q, eq)
        idx = np.array(idx)
        rows[group].append({"source_id": str(s), "DR4 kind": kind, "DR4 period": p, "OpenOrbit period": q, "visits": len(idx),
                            "span": float(np.ptp(vt[idx])), "_t": vt[idx], "_v": vv[idx], "_e": ve[idx]})
    print({g: len(r) for g, r in rows.items()}, "with", MIN_VISITS, "visits or more", flush=True)

    out = {"test": {"within arcsec": WITHIN, "visits": MIN_VISITS, "floor km/s": FLOOR, "orbit shown": SHOWN, "prefer": PREFER, "seed": SEED}}
    for group in ("differ", "differ, harmonic"):
        tally = {}
        for r in rows[group]:
            word, c0, c1, c2 = verdict(r["_t"], r["_v"], r["_e"], r["DR4 period"], r["OpenOrbit period"])
            r["velocities prefer"] = {"first": "DR4", "second": "OpenOrbit"}.get(word, word)
            r["chi2 constant, DR4, OpenOrbit"] = [round(c0, 1), round(c1, 1), round(c2, 1)]
            tally[r["velocities prefer"]] = tally.get(r["velocities prefer"], 0) + 1
        out[group] = {"count": tally, "stars": [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows[group]]}
        print(group, tally, flush=True)

    rng = np.random.default_rng(SEED)
    ratios = np.array([r["OpenOrbit period"] / r["DR4 period"] for r in rows["differ"]] or [0.5])
    cal = {}
    for r in rows["agree"]:
        decoy = r["DR4 period"] * float(rng.choice(ratios))
        word = verdict(r["_t"], r["_v"], r["_e"], r["DR4 period"], decoy)[0]
        word = {"first": "shared period", "second": "decoy"}.get(word, word)
        cal[word] = cal.get(word, 0) + 1
    decided = cal.get("shared period", 0) + cal.get("decoy", 0)
    out["calibration"] = {"count": cal, "shared period wins of decided": (cal.get("shared period", 0) / decided) if decided else None}
    print("calibration", out["calibration"], flush=True)
    (NORTH / "openorbit_vs_dr4_rv.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


CALIBRATION = 600       # agreeing stars drawn for the calibration of the `dr4` mode
INDEPENDENT = ("Orbital", "OrbitalAlternative", "OrbitalPoorlyConstrained")   # DR4 kinds fitted without the velocities


def judge(rows, first, second, names):
    """Each row's verdict between periods first(row) and second(row), named by names; the tally."""
    tally = {}
    for r in rows:
        word, c0, c1, c2 = verdict(r["_t"], r["_v"], r["_e"], first(r), second(r))
        r["velocities prefer"] = names.get(word, word)
        r["chi2 constant, first, second"] = [round(c0, 1), round(c1, 1), round(c2, 1)]
        tally[r["velocities prefer"]] = tally.get(r["velocities prefer"], 0) + 1
    return tally


def read(r):
    """Row r with Gaia DR4's valid epoch velocities of its star added (_t, _v, _e), and their number and span."""
    from gaia_velocity import velocities
    try:
        t, v, e = velocities(int(r["source_id"]))
    except SystemExit:
        t = v = e = np.array([])
    except Exception as err:                       # a bulk file that did not answer: counted, not hidden
        r["no answer"] = f"{type(err).__name__}: {err}"[:200]
        t = v = e = np.array([])
    r["_t"], r["_v"], r["_e"], r["visits"] = t, v, e, int(len(t))
    r["span"] = float(np.ptp(t)) if len(t) else 0.0
    return r


def read_all(rows):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(8) as pool:
        for done, _ in enumerate(pool.map(read, rows), 1):
            if done % 50 == 0:
                print(f"{done} of {len(rows)} read", flush=True)


def dr4():
    """The same test on Gaia DR4's own epoch velocities (its spectrometer, apart from its astrometry), read star by star from the bulk
    files with `gaia_velocity.velocities`. Only the valid passages count, with no floor added (Gaia's errors are already a few km/s).
    Independent only where DR4's orbit was fitted without the velocities (Orbital and its two variants); AstroSpectroSB1 orbits used
    them, so they are judged too but counted apart, as no check. The calibration draws 600 agreeing stars of the independent kinds
    (seed fixed) and sets each shared period against a decoy, as the APOGEE test does. Writes north/openorbit_vs_dr4_rv_gaia.json."""
    o = json.loads((NORTH / "openorbit_vs_dr4.json").read_text(encoding="utf-8"))
    differ = [dict(x) for x in o["differ"]]
    want, _, _, operiod, oerror, kinds = joined()
    rng = np.random.default_rng(SEED)
    agree = [j for j in rng.permutation(len(want)) if kinds[int(want[j])][0] in INDEPENDENT
             and group_of(kinds[int(want[j])][1], kinds[int(want[j])][2], float(operiod[j]), float(oerror[j])) == "agree"][:CALIBRATION]
    agree = [{"source_id": str(int(want[j])), "DR4 kind": kinds[int(want[j])][0], "DR4 period": kinds[int(want[j])][1],
              "OpenOrbit period": float(operiod[j])} for j in agree]

    read_all(differ + agree)
    enough = lambda rows: [r for r in rows if r["visits"] >= MIN_VISITS]        # noqa: E731
    out = {"test": {"visits": MIN_VISITS, "orbit shown": SHOWN, "prefer": PREFER, "seed": SEED, "calibration stars": CALIBRATION},
           "read": {"differ": len(differ), "calibration": len(agree),
                    "no answer": sum("no answer" in r for r in differ + agree),
                    "with enough passages": {"differ": len(enough(differ)), "calibration": len(enough(agree))}}}
    names = {"first": "DR4", "second": "OpenOrbit"}
    for label, keep in (("differ, independent", lambda r: r["DR4 kind"] in INDEPENDENT and not r.get("harmonic")),
                        ("differ, harmonic, independent", lambda r: r["DR4 kind"] in INDEPENDENT and r.get("harmonic")),
                        ("differ, AstroSpectroSB1 (no check)", lambda r: r["DR4 kind"] not in INDEPENDENT)):
        rows = [r for r in enough(differ) if keep(r)]
        tally = judge(rows, lambda r: r["DR4 period"], lambda r: r["OpenOrbit period"], names)
        out[label] = {"count": tally, "stars": [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]}
        print(label, tally, flush=True)
    ratios = np.array([r["OpenOrbit period"] / r["DR4 period"] for r in differ if not r.get("harmonic")])
    cal_rows = enough(agree)
    decoys = {r["source_id"]: r["DR4 period"] * float(rng.choice(ratios)) for r in cal_rows}
    cal = judge(cal_rows, lambda r: r["DR4 period"], lambda r: decoys[r["source_id"]], {"first": "shared period", "second": "decoy"})
    decided = cal.get("shared period", 0) + cal.get("decoy", 0)
    out["calibration"] = {"count": cal, "shared period wins of decided": (cal.get("shared period", 0) / decided) if decided else None}
    print("calibration", out["calibration"], flush=True)
    (NORTH / "openorbit_vs_dr4_rv_gaia.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def rejected():
    """The DR4 orbits OpenOrbit does not bear out, against Gaia's epoch velocities. Fixed before the run: 600 northern DR4 orbits of the
    independent kinds that OpenOrbit flags (flag_bits not 0) and 600 it does not hold, each drawn with the seed fixed; each DR4 period set
    against a decoy (the period times a ratio drawn from the differing stars' ratios), with the test of `dr4`'s calibration. Their share
    showing an orbit, and the shared period's share of the decided, beside the agreeing stars' in north/openorbit_vs_dr4_rv_gaia.json:
    if OpenOrbit's rejections are mostly orbits that are not there, fewer show an orbit and the DR4 period wins less often. Writes
    north/openorbit_rejected_rv_gaia.json."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    from astropy.io import fits
    from gaia_orbit_light import ASTROMETRIC
    t = pa.concat_tables([pq.read_table(f, columns=["source_id", "solution_type", "period", "period_error"])
                          for f in sorted((NORTH / "orbit").glob("*.parquet"))], promote_options="permissive").to_pydict()
    rank = {k: n for n, k in enumerate(ASTROMETRIC)}
    kinds = {}
    for s, kind, p, e in zip(t["source_id"], t["solution_type"], t["period"], t["period_error"]):
        if p is not None and kind in rank and (s not in kinds or rank[kind] < rank[kinds[s][0]]):
            kinds[s] = (kind, p, e or 0.0)
    want = np.array(sorted(s for s, k in kinds.items() if k[0] in INDEPENDENT), dtype=np.int64)
    oo = fits.open(CATALOGUE, memmap=True)[1].data
    sid = np.asarray(oo["source_id"])
    at = np.searchsorted(sid, want)
    there = (at < len(sid)) & (sid[np.minimum(at, len(sid) - 1)] == want)
    flagged = np.zeros(len(want), bool)
    flagged[there] = np.asarray(oo["flag_bits"])[at[there]] != 0
    rng = np.random.default_rng(SEED)
    groups = {"flagged by OpenOrbit": rng.permutation(want[flagged])[:CALIBRATION],
              "not in OpenOrbit": rng.permutation(want[~there])[:CALIBRATION]}
    print({"independent DR4 orbits": len(want), "flagged": int(flagged.sum()), "not in OpenOrbit": int((~there).sum())}, flush=True)
    o = json.loads((NORTH / "openorbit_vs_dr4.json").read_text(encoding="utf-8"))
    ratios = np.array([x["OpenOrbit period"] / x["DR4 period"] for x in o["differ"] if not x.get("harmonic")])
    out = {"test": {"visits": MIN_VISITS, "orbit shown": SHOWN, "prefer": PREFER, "seed": SEED, "drawn": CALIBRATION},
           "population": {"independent DR4 orbits": len(want), "flagged": int(flagged.sum()), "not in OpenOrbit": int((~there).sum())}}
    for name, ids in groups.items():
        rows = [{"source_id": str(int(s)), "DR4 kind": kinds[int(s)][0], "DR4 period": kinds[int(s)][1]} for s in ids]
        read_all(rows)
        rows = [r for r in rows if r["visits"] >= MIN_VISITS]
        decoys = {r["source_id"]: r["DR4 period"] * float(rng.choice(ratios)) for r in rows}
        tally = judge(rows, lambda r: r["DR4 period"], lambda r: decoys[r["source_id"]], {"first": "DR4 period", "second": "decoy"})
        decided = tally.get("DR4 period", 0) + tally.get("decoy", 0)
        out[name] = {"drawn": len(ids), "with enough passages": len(rows), "count": tally,
                     "DR4 period wins of decided": (tally.get("DR4 period", 0) / decided) if decided else None,
                     "show an orbit": (1 - tally.get("no orbit seen", 0) / len(rows)) if rows else None,
                     "stars": [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]}
        print(name, {k: v for k, v in out[name].items() if k != "stars"}, flush=True)
    (NORTH / "openorbit_rejected_rv_gaia.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def ooonly():
    """OpenOrbit's orbits that DR4 does not give, against Gaia's epoch velocities. Fixed before the run: OpenOrbit's sound orbits
    (flag_bits 0) of stars north of -5 degrees brighter than G 14 (its own place and magnitude) for which the northern DR4 orbit tables
    hold no solution of any kind; 600 drawn with the seed fixed, each OpenOrbit period against a decoy (times a ratio drawn from the
    differing stars' ratios), with the test of `dr4`'s calibration; their share showing an orbit and the period's share of the decided,
    beside the agreeing stars'. Writes north/openorbit_only_rv_gaia.json."""
    import pyarrow.parquet as pq
    from astropy.io import fits
    held = np.unique(np.concatenate([pq.read_table(f, columns=["source_id"]).column(0).to_numpy()
                                     for f in sorted((NORTH / "orbit").glob("*.parquet"))]))
    oo = fits.open(CATALOGUE, memmap=True)[1].data
    sid = np.asarray(oo["source_id"])
    keep = (np.asarray(oo["flag_bits"]) == 0) & (np.asarray(oo["dec"], float) > -5) & (np.asarray(oo["phot_g_mean_mag"], float) < 14)
    at = np.searchsorted(held, sid)
    inside = (at < len(held)) & (held[np.minimum(at, len(held) - 1)] == sid)
    only = np.nonzero(keep & ~inside)[0]
    period = np.asarray(oo["period_days"], float)
    pop = {"sound, north, G < 14": int(keep.sum()), "of them with no DR4 solution": int(len(only))}
    print(pop, flush=True)
    rng = np.random.default_rng(SEED)
    pick = rng.permutation(only)[:CALIBRATION]
    rows = [{"source_id": str(int(sid[i])), "OpenOrbit period": float(period[i])} for i in pick]
    read_all(rows)
    rows = [r for r in rows if r["visits"] >= MIN_VISITS]
    o = json.loads((NORTH / "openorbit_vs_dr4.json").read_text(encoding="utf-8"))
    ratios = np.array([x["OpenOrbit period"] / x["DR4 period"] for x in o["differ"] if not x.get("harmonic")])
    decoys = {r["source_id"]: r["OpenOrbit period"] * float(rng.choice(ratios)) for r in rows}
    tally = judge(rows, lambda r: r["OpenOrbit period"], lambda r: decoys[r["source_id"]], {"first": "OpenOrbit period", "second": "decoy"})
    decided = tally.get("OpenOrbit period", 0) + tally.get("decoy", 0)
    out = {"test": {"visits": MIN_VISITS, "orbit shown": SHOWN, "prefer": PREFER, "seed": SEED, "drawn": CALIBRATION}, "population": pop,
           "with enough passages": len(rows), "count": tally,
           "OpenOrbit period wins of decided": (tally.get("OpenOrbit period", 0) / decided) if decided else None,
           "show an orbit": (1 - tally.get("no orbit seen", 0) / len(rows)) if rows else None,
           "stars": [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]}
    print({k: v for k, v in out.items() if k != "stars"}, flush=True)
    (NORTH / "openorbit_only_rv_gaia.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


POLE_LATITUDE, LOW_LATITUDE = 60.0, 30.0       # degrees of ecliptic latitude: the pile's side of the sky, and the control's
PILE = (89.0, 100.0)                            # days: the periods that pile up near the north ecliptic pole
BESIDE = ((70.0, 89.0), (100.0, 125.0))         # days: periods either side, the control at the same latitude
SURE, SAME = 0.01, 0.05                         # Fisher's exact test: a difference shown, and no difference shown


def pole():
    """S21's ecliptic-pole check, fixed before any velocity was read for it (27 December 2026). Within 30 degrees of the north ecliptic pole
    DR4's orbits pile up at 98 to 100 days (gaia-everyone.md), where Gaia's scanning repeats; are they orbits? The northern DR4 orbits of
    the independent kinds (fitted without the velocities) whose star is in the northern source table (G < 14) with rv_nb_transits 6 or more,
    in three groups: **the pile**, ecliptic latitude POLE_LATITUDE or more and period in PILE; **same periods, low**, latitude under
    LOW_LATITUDE (either sign), period in PILE; **same latitude, other periods**, latitude POLE_LATITUDE or more, period in BESIDE. Up to
    CALIBRATION drawn from each with SEED. Each DR4 period is set against a decoy (the period times a ratio drawn from the differing stars'
    ratios), with the test of `dr4`; recorded for each group: its share showing an orbit and the DR4 period's share of the decided, and the
    count of the population by period and latitude, and the share OpenOrbit holds (in it with flag_bits 0), which shares Gaia's astrometry
    and so is no independent check. **Verdict**, on the share showing an orbit, the pile against each control by Fisher's exact test: **mostly
    not orbits** where the pile's share is lower than both with p under SURE; **borne out as often** where it is not lower than either with
    p under SAME (p 0.05 or more against both, or higher); **unsettled** otherwise. Writes north/pole_pile_rv_gaia.json."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    from astropy.coordinates import SkyCoord
    from astropy.io import fits
    from scipy.stats import fisher_exact
    from gaia_orbit_light import ASTROMETRIC
    t = pa.concat_tables([pq.read_table(f, columns=["source_id", "solution_type", "period", "period_error"])
                          for f in sorted((NORTH / "orbit").glob("*.parquet"))], promote_options="permissive").to_pydict()
    rank = {k: n for n, k in enumerate(ASTROMETRIC)}
    kinds = {}
    for sid_, kind, p, e in zip(t["source_id"], t["solution_type"], t["period"], t["period_error"]):
        if p is not None and kind in rank and (sid_ not in kinds or rank[kind] < rank[kinds[sid_][0]]):
            kinds[sid_] = (kind, p, e or 0.0)
    src = pa.concat_tables([pq.read_table(f, columns=["source_id", "ra", "dec", "rv_nb_transits"]) for f in sorted((NORTH / "source").glob("*.parquet"))],
                           promote_options="permissive").to_pydict()
    ids = np.array(src["source_id"], dtype=np.int64)
    keep = np.array([int(i) in kinds and kinds[int(i)][0] in INDEPENDENT for i in ids])
    ids = ids[keep]
    ra, dec = np.array(src["ra"], float)[keep], np.array(src["dec"], float)[keep]
    transits = np.array([x if x is not None else 0 for x in src["rv_nb_transits"]], float)[keep]
    beta = SkyCoord(ra=ra, dec=dec, unit="deg").barycentrictrueecliptic.lat.deg
    period = np.array([kinds[int(i)][1] for i in ids], float)
    in_pile = (period >= PILE[0]) & (period <= PILE[1])
    beside = np.zeros(len(ids), bool)
    for a, b in BESIDE:
        beside |= (period >= a) & (period < b) if b <= PILE[0] else (period > a) & (period <= b)
    high, low = beta >= POLE_LATITUDE, np.abs(beta) < LOW_LATITUDE
    oo = fits.open(CATALOGUE, memmap=True)[1].data
    osid = np.asarray(oo["source_id"])
    at = np.searchsorted(osid, ids)
    there = (at < len(osid)) & (osid[np.minimum(at, len(osid) - 1)] == ids)
    sound = np.zeros(len(ids), bool)
    sound[there] = np.asarray(oo["flag_bits"])[at[there]] == 0
    edges = np.arange(70, 131, 3.0)
    out = {"test": {"visits": MIN_VISITS, "orbit shown": SHOWN, "prefer": PREFER, "seed": SEED, "drawn": CALIBRATION,
                    "pole latitude": POLE_LATITUDE, "low latitude": LOW_LATITUDE, "pile": PILE, "beside": BESIDE, "sure": SURE, "same": SAME},
           "population": {"independent orbits with a place (G < 14)": int(len(ids)),
                          "by period, 3-day bins from 70 days": {"edges": edges.tolist(),
                                                                  "latitude 60 or more": np.histogram(period[high], edges)[0].tolist(),
                                                                  "latitude under 30": np.histogram(period[low], edges)[0].tolist()}}}
    groups = {"the pile": high & in_pile, "same periods, low": low & in_pile, "same latitude, other periods": high & beside}
    o = json.loads((NORTH / "openorbit_vs_dr4.json").read_text(encoding="utf-8"))
    ratios = np.array([x["OpenOrbit period"] / x["DR4 period"] for x in o["differ"] if not x.get("harmonic")])
    rng = np.random.default_rng(SEED)
    shown = {}
    for name, g in groups.items():
        members = np.flatnonzero(g & (transits >= MIN_VISITS))
        pick = rng.permutation(members)[:CALIBRATION]
        rows = [{"source_id": str(int(ids[k])), "DR4 kind": kinds[int(ids[k])][0], "DR4 period": float(period[k]),
                 "ecliptic latitude": round(float(beta[k]), 2)} for k in pick]
        read_all(rows)
        rows = [r for r in rows if r["visits"] >= MIN_VISITS]
        decoys = {r["source_id"]: r["DR4 period"] * float(rng.choice(ratios)) for r in rows}
        tally = judge(rows, lambda r: r["DR4 period"], lambda r: decoys[r["source_id"]], {"first": "DR4 period", "second": "decoy"})
        decided = tally.get("DR4 period", 0) + tally.get("decoy", 0)
        shown[name] = (len(rows) - tally.get("no orbit seen", 0), tally.get("no orbit seen", 0))
        out[name] = {"in the population": int(g.sum()), "with 6 transits or more": int(len(members)), "OpenOrbit holds (share)": round(float(sound[g].mean()), 4) if g.any() else None,
                     "drawn": int(len(pick)), "with enough passages": len(rows), "count": tally,
                     "DR4 period wins of decided": (tally.get("DR4 period", 0) / decided) if decided else None,
                     "show an orbit": (shown[name][0] / len(rows)) if rows else None,
                     "stars": [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]}
        print(name, {k: v for k, v in out[name].items() if k != "stars"}, flush=True)
    pile = shown["the pile"]
    tests = {}
    for name in ("same periods, low", "same latitude, other periods"):
        c = shown[name]
        lower = pile[0] * sum(c) < c[0] * sum(pile)
        tests[name] = {"pile lower": bool(lower), "p (two-sided)": float(fisher_exact([list(pile), list(c)])[1])}
    if all(x["pile lower"] and x["p (two-sided)"] < SURE for x in tests.values()):
        word = "mostly not orbits"
    elif all(not x["pile lower"] or x["p (two-sided)"] >= SAME for x in tests.values()):
        word = "borne out as often"
    else:
        word = "unsettled"
    out["against the controls"], out["verdict"] = tests, word
    print(tests, word, flush=True)
    (NORTH / "pole_pile_rv_gaia.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys
    {"dr4": dr4, "rejected": rejected, "ooonly": ooonly, "pole": pole}.get(sys.argv[1] if sys.argv[1:] else "", main)()
