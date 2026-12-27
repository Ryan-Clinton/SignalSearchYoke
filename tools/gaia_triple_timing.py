"""Eclipse timings of the eclipsing pairs whose wobble has another period (S25, docs/gaia-fades.md): do their eclipses come early and
late along the wobble's orbit, as a third star's pull on the pair would make them?

    python tools/gaia_triple_timing.py      north/triple_timing.json, from ZTF's light (fetched once into ground/ztf-ID.csv)
    python tools/gaia_triple_timing.py vsx  the same for those VSX already lists as variable: north/triple_timing_vsx.json
    python tools/gaia_triple_timing.py asassn  the stars whose eclipses moved with the wobble in ZTF, timed again in ASAS-SN's g
                                          (another survey's cameras and photometry): north/triple_timing_asassn.json
    python tools/gaia_triple_timing.py tess  the same stars timed sector by sector in MIT's TESS light curves (QLP): north/triple_timing_tess.json

A third star on a wide orbit moves the eclipsing pair towards and away from us, so the eclipses arrive late and early by the light's
travel time across that orbit: O - C proportional to the pair's distance along the line of sight, r sin(true anomaly + omega), with
r = (1 - e^2) / (1 + e cos(true anomaly)). OpenOrbit's orbit (period, eccentricity, omega, periastron) gives the shape of that curve;
its size, and its sign (astrometry cannot tell which side is nearer), are fitted, with a straight line for an error in the eclipse
period. Each ZTF season's eclipse time is the shift that best lays that season's folded light on the whole light's median folded
curve. The control: the same fit with the season times shuffled among the seasons, so the chance that a curve of that size fits
seasons of no order. Fewer than five seasons, or a timing error above a tenth of the wobble's size, gives no verdict.
"""
import json

import numpy as np

import gaia_orbit_light as orbits
import gaia_rare

NORTH = orbits.NORTH
BINS = 100
SHUFFLES = 2000
SEED = 20261227


def along(t, period, e, omega, t_peri):
    """The pair's distance along the line of sight in units of the orbit's semi-major axis, up to sign."""
    m = 2 * np.pi * (((t - t_peri) / period) % 1.0)
    ecc = m.copy()
    for _ in range(50):
        ecc = ecc - (ecc - e * np.sin(ecc) - m) / (1 - e * np.cos(ecc))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(ecc / 2), np.sqrt(1 - e) * np.cos(ecc / 2))
    return (1 - e ** 2) / (1 + e * np.cos(nu)) * np.sin(nu + np.radians(omega))


def template(phase, mag):
    edges = np.linspace(0, 1, BINS + 1)
    which = np.digitize(phase % 1.0, edges) - 1
    curve = np.array([np.median(mag[which == k]) if np.any(which == k) else np.nan for k in range(BINS)])
    good = ~np.isnan(curve)
    centres = (edges[:-1] + edges[1:]) / 2
    return lambda p: np.interp(p % 1.0, centres[good], curve[good], period=1.0)


def season_time(t, mag, period, shape, grid):
    """The shift (days) that best lays one season's light on the whole curve, and its error from the curvature of the misfit."""
    misfit = np.array([np.sum((mag - shape((t - s) / period)) ** 2) for s in grid])
    k = int(np.argmin(misfit))
    if k in (0, len(grid) - 1):
        return None
    a, b, c = misfit[k - 1], misfit[k], misfit[k + 1]
    step = grid[1] - grid[0]
    bend = (a - 2 * b + c) / step ** 2
    if bend <= 0:
        return None
    best = grid[k] + step * (a - c) / (2 * (a - 2 * b + c))
    noise = b / max(len(t) - 2, 1)
    return best, float(np.sqrt(2 * noise / bend))


def fit(t, oc, err, shape):
    design = np.column_stack([np.ones_like(t), t - t.mean(), shape])
    w = 1 / err
    coef, *_ = np.linalg.lstsq(design * w[:, None], oc * w, rcond=None)
    chi = np.sum(((oc - design @ coef) * w) ** 2)
    return coef[2], chi


def asassn(source_id, client):
    """(times, magnitudes from the usual, errors) of ASAS-SN's sound g measurements, each camera and field on its own usual."""
    import pandas as pd
    from gaia_ground import OUT
    path = OUT / "ground" / f"{source_id}.csv"
    if not path.exists():
        got = client.star_lc(f"gaia:{source_id}")
        got = getattr(got, "data", got)
        (got.to_pandas() if hasattr(got, "to_pandas") else got).to_csv(path, index=False)
    d = pd.read_csv(path)
    d = d[(d.quality == 0) & (d.flux > 0) & (d.flux_err < 0.15 * d.flux) & (d.band == "g")]
    if not len(d):
        return np.empty(0), np.empty(0), np.empty(0)
    off = -2.5 * np.log10(d.flux / d.groupby(["camera", "field"]).flux.transform("median"))
    return d.bjd.to_numpy() - 2400000.5, off.to_numpy(), (1.0857 * d.flux_err / d.flux).to_numpy()


def by_sector(row, rng):
    """Each TESS sector's eclipse time against the orbit's curve, as `star` does with seasons."""
    import gaia_tess
    x = {"source_id": row["source_id"], "ra": row["ra"], "dec": row["dec"], "phot_g_mean_mag": row["G"], "bp_rp": row["bp_rp"]}
    _, got = gaia_tess.one(x)
    if not got["TESS number"]:
        return {"verdict": "not found in the TESS catalogue", "own light": got["own light"]}
    parts = gaia_tess.sectored(row["source_id"], got, images=False)
    if len(parts) < 3:
        return {"verdict": "fewer than three QLP light curves (QLP reaches about T 13.5)", "sectors": [p[0] for p in parts],
                "sectors that covered it": got["sectors that covered it"], "own light": got["own light"]}
    t = np.concatenate([p[1] for p in parts])
    mag = np.concatenate([p[3] for p in parts])
    period = row["eclipse period"]
    shape = template(t / period, mag)
    grid = np.linspace(-0.05, 0.05, 401) * period
    timed = []
    for sector, ts, _, flat in parts:
        got_time = season_time(ts, flat, period, shape, grid)
        if got_time:
            timed.append((float(np.median(ts)), got_time[0] * 1440, got_time[1] * 1440, int(sector)))
    out = {"sectors": [{"sector": s[3], "mjd": s[0], "O-C minutes": s[1], "error minutes": s[2]} for s in timed], "own light": got["own light"]}
    if len(timed) < 3:
        return {**out, "verdict": "fewer than three sectors timed"}
    ts, oc, err = (np.array(v) for v in zip(*[(s[0], s[1], max(s[2], 0.05)) for s in timed]))
    z = along(ts, row["OpenOrbit period"], row["e"], row["omega"], row["t_peri"])
    size, chi = fit(ts, oc, err, z)
    _, chi_line = fit(ts, oc, err, 1e-9 * ts)
    shuffled = []
    for _ in range(SHUFFLES):
        p = rng.permutation(len(ts))
        shuffled.append(fit(ts, oc[p], err[p], 1e-9 * ts)[1] - fit(ts, oc[p], err[p], z)[1])
    chance = float(np.mean(np.array(shuffled) >= chi_line - chi))
    left = float(chi / max(len(ts) - 3, 1))
    return {**out, "size minutes (peak to peak)": float(np.ptp(z) * abs(size)), "chance": chance, "chi2 per degree left": left,
            "median error minutes": float(np.median(err)),
            "verdict": "eclipses move with the wobble's orbit" if chance < 0.01 else "no sign of the wobble in the eclipse times"}


def star(row, rng, light=None):
    t, mag, _ = light if light is not None else gaia_rare.ztf(row["source_id"], at=(row["ra"], row["dec"]))
    if len(t) < 100:
        return {"verdict": "too few ZTF measurements", "measurements": int(len(t))}
    period = row["eclipse period"]
    shape = template(t / period, mag)
    grid = np.linspace(-0.1, 0.1, 401) * period
    seasons = []
    for year in np.unique(np.floor((t - 58119) / 365.25)):
        k = np.floor((t - 58119) / 365.25) == year
        if k.sum() < 40:
            continue
        got = season_time(t[k], mag[k], period, shape, grid)
        if got:
            seasons.append((float(np.median(t[k])), got[0] * 1440, got[1] * 1440, int(k.sum())))
    out = {"seasons": [{"mjd": s[0], "O-C minutes": s[1], "error minutes": s[2], "measurements": s[3]} for s in seasons]}
    if len(seasons) < 5:
        return {**out, "verdict": "fewer than five seasons timed"}
    ts, oc, err = (np.array(x) for x in zip(*[(s[0], s[1], s[2]) for s in seasons]))
    z = along(ts, row["OpenOrbit period"], row["e"], row["omega"], row["t_peri"])
    size, chi = fit(ts, oc, err, z)
    _, chi_line = fit(ts, oc, err, np.zeros_like(z) + 1e-9 * ts)
    gain = chi_line - chi
    shuffled = []
    for _ in range(SHUFFLES):
        p = rng.permutation(len(ts))
        _, c = fit(ts, oc[p], err[p], z)
        _, c0 = fit(ts, oc[p], err[p], np.zeros_like(z) + 1e-9 * ts)
        shuffled.append(c0 - c)
    chance = float(np.mean(np.array(shuffled) >= gain))
    spread = float(np.ptp(z) * abs(size))
    verdict = ("timing errors too large to tell" if np.median(err) > spread / 10 and chance > 0.05
               else "eclipses move with the wobble's orbit" if chance < 0.01
               else "no sign of the wobble in the eclipse times")
    return {**out, "size minutes (peak to peak)": spread, "fit gain (chi^2)": float(gain), "chance": chance,
            "median error minutes": float(np.median(err)), "verdict": verdict}


def main(listed=False):
    from astropy.io import fits
    o = json.loads((NORTH / "openorbit_vs_dr4_vsx.json").read_text(encoding="utf-8"))["eclipses and another wobble"]
    data = fits.open(orbits.CATALOGUE, memmap=True)[1].data
    sid = np.asarray(data["source_id"])
    rng = np.random.default_rng(SEED)
    out = {}
    for s, v in o.items():
        if bool(v["VSX"]) != listed:
            continue
        r = data[int(np.searchsorted(sid, int(s)))]
        row = {"source_id": s, "ra": float(r["ra"]), "dec": float(r["dec"]), "eclipse period": v["eclipse period"],
               "OpenOrbit period": float(r["period_days"]), "e": float(r["eccentricity"]), "omega": float(r["arg_periastron_deg"]),
               "t_peri": orbits.REF + float(r["t_periastron_days"])}
        try:
            out[s] = {**row, **star(row, rng)}
        except SystemExit as e:
            out[s] = {**row, "verdict": f"no ZTF light: {e}"}
        print(s, out[s]["verdict"], {k: round(out[s][k], 3) for k in ("size minutes (peak to peak)", "chance", "median error minutes")
                                     if k in out[s]}, flush=True)
    (NORTH / ("triple_timing_vsx.json" if listed else "triple_timing.json")).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def again(survey="asassn"):
    client = None
    if survey == "asassn":
        from asassnV3 import Client
        client = Client()
    moved = {}
    for name in ("triple_timing.json", "triple_timing_vsx.json"):
        for s, v in json.loads((NORTH / name).read_text(encoding="utf-8")).items():
            if v["verdict"].startswith("eclipses move"):
                moved[s] = v
    rng = np.random.default_rng(SEED)
    if survey == "tess":
        from astropy.io import fits
        data = fits.open(orbits.CATALOGUE, memmap=True)[1].data
        sid = np.asarray(data["source_id"])
    out = {}
    for s, v in moved.items():
        row = {k: v[k] for k in ("source_id", "ra", "dec", "eclipse period", "OpenOrbit period", "e", "omega", "t_peri")}
        try:
            if survey == "tess":
                r = data[int(np.searchsorted(sid, int(s)))]
                got = by_sector({**row, "G": float(r["phot_g_mean_mag"]), "bp_rp": float(r["bp_rp"])}, rng)
            else:
                got = star(row, rng, asassn(s, client))
        except Exception as e:                                 # one star's failure is recorded, not the end of the run
            got = {"verdict": f"no {survey} light: {str(e)[:80]}"}
        out[s] = {**row, **got, "ZTF chance": v["chance"], "ZTF size minutes": v["size minutes (peak to peak)"]}
        print(s, got["verdict"], {k: round(got[k], 3) for k in ("size minutes (peak to peak)", "chance", "median error minutes") if k in got},
              "ZTF", round(v["size minutes (peak to peak)"], 1), v["chance"], flush=True)
    (NORTH / f"triple_timing_{survey}.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] in (["asassn"], ["tess"]):
        again(sys.argv[1])
    else:
        main(sys.argv[1:] == ["vsx"])
