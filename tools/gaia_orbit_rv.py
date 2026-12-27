"""Where Gaia DR4 and OpenOrbit fit different periods to the same wobble, which do the star's velocities follow?

    python tools/gaia_orbit_rv.py

Reads APOGEE DR17's visit velocities (data/catalogues/apogee/allVisit-dr17-synspec_rev1.fits, a public table) and OpenOrbit
(data/catalogues/openorbit/OpenOrbit_v2.4.fits), against the northern DR4 orbits (G < 14) that `gaia_orbit_light.py whole` compared.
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


def main():
    import pyarrow as pa
    import pyarrow.parquet as pq
    import astropy.units as u
    from astropy.coordinates import SkyCoord, match_coordinates_sky
    from astropy.io import fits
    from gaia_orbit_light import AGREE, ASTROMETRIC, harmonic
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
        group = "agree" if abs(p - q) <= max(AGREE * (e ** 2 + eq ** 2) ** 0.5, 0.02 * p) else \
            ("differ, harmonic" if harmonic(p / q) else "differ")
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


if __name__ == "__main__":
    main()
