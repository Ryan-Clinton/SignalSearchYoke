"""A note on 6109325588241559296, an F star whose light swung a quarter of a magnitude over six years, made whole from frozen measurements
(docs/publishing.md, "What is to be published next", order 2).

    python tools/fstar_note.py make [--doi DOI] [--draft] [--from FOLDER]    publish/drafts/f-star-swing/: the note, its figure, PDF, data and checksums;
                                                                             --from takes the frozen files of an earlier package, checked against its
                                                                             SHA256SUMS.txt, instead of asking the archives again
    python tools/fstar_note.py check FOLDER                  every number worked out again from the folder's files

The swing was found by looking (gaia-everyone.md, 22 December 2026); the test against its neighbours was fixed and committed before they were read
(`tools/gaia_f_star_control.py`, c223074), and the note works that test out again from the frozen ASAS-SN files of the star and its 8 neighbours.
Gaia DR4's epoch photometry gives its colour, and NEOWISE its infrared (`tools/gaia_f_star_infrared.py`'s test, not settled, is quoted from its record).
"""
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "publish" / "drafts" / "f-star-swing"
SOUTH = ROOT / "data" / "analysis" / "gaia_overlap" / "south"
STAR = "6109325588241559296"
TITLE = "An F star that faded and brightened by a quarter of a magnitude over six years: Gaia DR4 6109325588241559296"
VERSION = "1.1"
BEFORE = (("1.0", "2026-12-23", "First version.", "10.5281/zenodo.25548220"),)
NOTE = ("Gaia DR4's orbit of the star's light centre (1,555 days, significance 22) added: 1.0 said Gaia gave no RUWE and left a companion unknown, "
        "missing that DR4 fits the star's motion as an orbit, which is why it has no RUWE. TESS's light from its images, searched for a period of its own "
        "from 0.2 to 13 days, added.")
EPOCH = 57936.375                         # MJD of J2017.5, from which DR4 counts t_periastron (gaia_orbit.EPOCH)
YEARS = (2020, 2026)                      # the fixed test's measure: the median of the first year's measurements less the second's


def frozen(folder):
    """Copies the star's and its neighbours' ASAS-SN files, and writes Gaia's rows, its epoch photometry and NEOWISE's visits."""
    import pyarrow as pa

    from gaia_curves import GAIA_MJD, blocks, bulk_folders
    from gaia_eclipse import measurements
    from gaia_ground import OUT, ask
    from gaia_f_star_infrared import DEC, RA, gather, irsa
    control = json.loads((SOUTH / "f_star_control.json").read_text(encoding="utf-8"))
    for s in [STAR, *control["control"]]:
        measurements(int(s))                                           # the answer kept, brought up to date
        shutil.copy2(OUT / "ground" / f"{s}.csv", folder / f"asassn-{s}.csv")
    source = ask(f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, parallax_error, teff, logg, ruwe, phot_variable_best_class "
                 f"FROM gaiadr4.gaia_source WHERE source_id={STAR}")[0]
    near = ask(f"SELECT source_id, phot_g_mean_mag, DISTANCE(POINT(ra,dec),POINT({source['ra']},{source['dec']}))*3600 AS sep FROM gaiadr4.gaia_source "
               f"WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({source['ra']},{source['dec']},{30 / 3600})) ORDER BY sep")
    ids = ", ".join(control["control"])
    neighbours = ask(f"SELECT source_id, phot_g_mean_mag, bp_rp, DISTANCE(POINT(ra,dec),POINT({source['ra']},{source['dec']}))*60 AS sep_arcmin "
                     f"FROM gaiadr4.gaia_source WHERE source_id IN ({ids})")
    (folder / "gaia.json").write_text(json.dumps({"source": source, "within_30_arcsec": near, "control_test": control, "neighbours": neighbours}, indent=1),
                                      encoding="utf-8", newline="\n")
    cols = ("g_obs_time", "g_mag", "bp_mag", "rp_mag", "g_n_obs", "g_flux_over_error")
    got = pa.concat_tables(list(blocks(int(STAR), bulk_folders(), cols)))
    got = got.filter(pa.array(got["source_id"].to_numpy() == int(STAR)))
    r = [got[c].to_numpy(zero_copy_only=False).astype(float) for c in cols]
    rows(folder / "gaia_epochs.csv", ["obs_time_mjd_tcb", "g_mag", "bp_mag", "rp_mag", "g_n_obs", "g_flux_over_error"], zip(r[0] + GAIA_MJD, *r[1:]))
    w = irsa(f"SELECT mjd, w1mpro, w2mpro, qual_frame, cc_flags FROM neowiser_p1bs_psd WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{3 / 3600}))=1")
    w = [x for x in w if x["w1mpro"] and x["qual_frame"] and int(x["qual_frame"]) > 0 and x["cc_flags"].startswith("00")]
    rows(folder / "neowise.csv", ["mjd", "w1_mag", "w2_mag"], ((x["mjd"], x["w1mpro"], x["w2mpro"] or "nan") for x in w))
    a = irsa(f"SELECT w1mpro, w2mpro, w3mpro, w4mpro, w1snr, w2snr, w3snr, w4snr, cc_flags FROM allwise_p3as_psd "
             f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{3 / 3600}))=1")
    (folder / "allwise.json").write_text(json.dumps(a, indent=1), encoding="utf-8", newline="\n")
    near_w, got = gather()                                              # every row of the fixed infrared test, worked out again in numbers()
    (folder / "neowise_test_rows.json").write_text(json.dumps({"allwise_candidates": near_w, "exposures": got}, indent=1), encoding="utf-8", newline="\n")
    known = json.loads((ROOT / "data" / "analysis" / "gaia_overlap" / "known.json").read_text(encoding="utf-8"))[STAR]
    (folder / "catalogues.json").write_text(json.dumps({"read": "VizieR (its Harvard copy), every table within 2 arcseconds, and the lists named, 22 December 2026",
                                                        "lists": {k: v for k, v in known.items() if k != "everywhere"}, "every_table": known["everywhere"]},
                                                       indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")


MADE = {"results.json", "report.md", "SHA256SUMS.txt"}             # written by make, not frozen


def frozen_added(folder):
    """1.1's frozen files, written where an earlier package lacks them: Gaia DR4's orbit and masses for the star, and the TESS images' test."""
    from gaia_ground import ask
    if not (folder / "gaia_orbit.json").exists():
        orbit = ask("SELECT solution_type, period, period_error, eccentricity, eccentricity_error, inclination, inclination_error, t_periastron, "
                    "t_periastron_error, semi_major_axis, semi_major_axis_error, significance, gof, parallax, parallax_error "
                    f"FROM gaiadr4.nss_two_body_orbit WHERE source_id={STAR}")
        masses = ask(f"SELECT m1, m1_lower, m1_upper, m2, m2_lower, m2_upper, fluxratio, fluxratio_lower, fluxratio_upper, combination_method "
                     f"FROM gaiadr4.nss_masses WHERE source_id={STAR}")
        vim = ask(f"SELECT COUNT(*) AS n FROM gaiadr4.nss_vim_fl WHERE source_id={STAR}")
        (folder / "gaia_orbit.json").write_text(json.dumps({"orbits": orbit, "masses": masses, "vim_rows": vim}, indent=1), encoding="utf-8", newline="\n")
    if not (folder / "tess_images.json").exists():
        shutil.copy2(SOUTH / "f_star_tess.json", folder / "tess_images.json")


def frozen_from(earlier, folder):
    """Copies an earlier package's frozen files, refusing it if they are not those of its SHA256SUMS.txt."""
    kept = dict(reversed(line.split("  ")) for line in (earlier / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines())
    if kept != sums(earlier):
        raise SystemExit(f"{earlier}: the files are not those of its SHA256SUMS.txt")
    for f in sorted(earlier.iterdir()):
        if f.is_file() and f.name not in MADE and f.suffix not in (".pdf", ".png", ".zip"):
            shutil.copy2(f, folder / f.name)


def rows(path, head, body):
    with open(path, "w", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows([repr(float(x)) for x in r] for r in body)


def asassn(path):
    """(BJD - 2400000.5, magnitudes from the usual, camera and band) of the good measurements, each camera, field and band on its own usual, as
    gaia_eclipse.measurements takes them."""
    import pandas as pd

    from gaia_ground import ERROR, LEAST
    d = pd.read_csv(path)
    d = d[(d.quality == 0) & (d.flux > 0) & (d.flux_err < ERROR * d.flux)]
    parts = [(x.bjd.to_numpy() - 2400000.5, -2.5 * np.log10(x.flux / x.flux.median()).to_numpy(), np.array([f"{c}/{b}"] * len(x)))
             for (c, f, b), x in d.groupby(["camera", "field", "band"]) if len(x) >= LEAST]
    return tuple(np.concatenate(x) for x in zip(*parts))


def year(t):
    return np.floor((t - 51544.5) / 365.25 + 2000)


def swing(t, off):
    a, b = off[year(t) == YEARS[0]], off[year(t) == YEARS[1]]
    return float(np.median(a) - np.median(b)) if len(a) >= 20 and len(b) >= 20 else None


def numbers(folder):
    gaia = json.loads((folder / "gaia.json").read_text(encoding="utf-8"))
    t, off, cam = asassn(folder / f"asassn-{STAR}.csv")
    own = swing(t, off)
    control = {s: swing(*asassn(folder / f"asassn-{s}.csv")[:2]) for s in gaia["control_test"]["control"]}
    used = [v for v in control.values() if v is not None]
    alike = [v for v in used if np.sign(v) == np.sign(own) and abs(v) > abs(own) / 2]
    verdict = "not settled" if len(used) < 4 else "its own" if abs(own) > 0.15 and not alike else "the field's" if len(alike) >= len(used) / 2 else "not settled"
    cameras = {}
    for c in sorted(set(cam)):
        k = cam == c
        cameras[c] = {str(int(y)): [float(np.median(off[k & (year(t) == y)])), int((k & (year(t) == y)).sum())] for y in sorted(set(year(t[k]))) if (k & (year(t) == y)).sum() >= 10}
    from gaia_curves import BAD_DAYS, GAIA_MJD, sound
    g = read(folder / "gaia_epochs.csv")
    every = len(g[0])
    raw = g[0] - GAIA_MJD
    keep = np.isfinite(g[1] + g[5]) & ~((raw >= BAD_DAYS[0]) & (raw <= BAD_DAYS[1]))
    keep[keep] = sound(g[1][keep], g[4][keep], g[5][keep])             # the project's filter, as gaia_fades_bands applies it
    visits2020 = [{"mjd": float(g[0][i]), "g": float(g[1][i]), "ccds": int(g[4][i]), "g_flux_over_error": float(g[5][i]), "kept": bool(keep[i])}
                  for i in np.flatnonzero(year(g[0]) == 2020)]
    g = [x[keep] for x in g]
    gy = year(g[0])
    bands = {}
    for name, m in zip(("G", "BP", "RP"), g[1:4]):
        ok = np.isfinite(m)
        bands[name] = {str(int(y)): [float(np.median(m[ok & (gy == y)]) - float(np.median(m[ok]))), int((ok & (gy == y)).sum())] for y in sorted(set(gy[ok]))}
    ok = np.isfinite(g[1]) & np.isfinite(g[2]) & np.isfinite(g[3])
    slope = float(np.polyfit(g[1][ok] - np.median(g[1][ok]), (g[2] - g[3])[ok], 1)[0])
    per_g = [float(np.polyfit(g[1][ok] - np.median(g[1][ok]), m[ok] - np.median(m[ok]), 1)[0]) for m in (g[2], g[3])]
    ratio = ratios(g[1][ok], g[2][ok], g[3][ok])
    rest = ok & (gy != 2020)
    without2020 = ratios(g[1][rest], g[2][rest], g[3][rest])
    steady = max(abs(v[0]) for band in bands.values() for y, v in band.items() if int(y) <= 2018)
    w = read(folder / "neowise.csv")
    order = np.argsort(w[0])
    wt, w1 = w[0][order], w[1][order]
    visits = [[float(np.median(wt[v])), float(np.median(w1[v])), int(len(v))] for v in np.split(np.arange(len(wt)), np.flatnonzero(np.diff(wt) > 30) + 1) if len(v)]
    from gaia_f_star_infrared import test
    kept_rows = json.loads((folder / "neowise_test_rows.json").read_text(encoding="utf-8"))
    by = {x["source_id"]: x for x in gaia["neighbours"]}
    table = []
    for s in gaia["control_test"]["control"]:
        nt, noff, _ = asassn(folder / f"asassn-{s}.csv")
        table.append({"source_id": s, "g": float(by[s]["phot_g_mean_mag"]), "bp_rp": float(by[s]["bp_rp"]), "sep_arcmin": float(by[s]["sep_arcmin"]),
                      "n_first": int((year(nt) == YEARS[0]).sum()), "n_last": int((year(nt) == YEARS[1]).sum()), "swing": control[s]})
    o = json.loads((folder / "gaia_orbit.json").read_text(encoding="utf-8"))
    orbit = o["orbits"][0]
    peri = EPOCH + float(orbit["t_periastron"])
    period = float(orbit["period"])
    passes = [peri + k * period for k in range(-2, 4) if 56500 < peri + k * period < 62500]
    tess = json.loads((folder / "tess_images.json").read_text(encoding="utf-8"))
    return {"orbit": {k: (v if k == "solution_type" else float(v)) for k, v in orbit.items() if v != ""}, "periastra_mjd": passes,
            "light_centre_au": float(orbit["semi_major_axis"]) / float(orbit["parallax"]),
            "masses": {k: (v if k == "combination_method" else float(v)) for k, v in o["masses"][0].items() if v != ""} if o["masses"] else None,
            "vim_rows": int(o["vim_rows"][0]["n"]),
            "tess_images": {"sectors": tess["sectors"], "verdict": tess["verdict"], "star": tess["stars"][STAR],
                            "neighbour_periods": sorted(round(v["period"], 2) for k, v in tess["stars"].items() if k != STAR and v)},
            "star": STAR, "swing": own, "control": control, "alike": len(alike), "used": len(used), "verdict": verdict, "cameras": cameras,
            "gaia_bands": bands, "colour_per_mag": slope, "bp_rp_per_g": per_g, "steady_to_2018": steady, "gaia_visits": every, "gaia_kept": len(g[0]),
            "visits_2020": visits2020, "bp_over_rp": ratio, "bp_over_rp_without_2020": without2020, "neighbours": table,
            "n_first": int((year(t) == YEARS[0]).sum()), "n_last": int((year(t) == YEARS[1]).sum()),
            "allwise": json.loads((folder / "allwise.json").read_text(encoding="utf-8")), "neowise_visits": visits, "neowise_test": test(kept_rows["allwise_candidates"], kept_rows["exposures"]),
            "maiz_apellaniz_2023": json.loads((folder / "catalogues.json").read_text(encoding="utf-8"))["every_table"]["tables"].get("J/A+A/677/A137/catalog")}


DRAWS = 2000                                                            # resamplings of whole visits, with a fixed seed


def ratios(g, bp, rp):
    """BP's change per magnitude of G over RP's, and the middle 68 per cent of it over DRAWS resamplings of the visits."""
    def one(k):
        x = g[k] - np.median(g[k])
        return np.polyfit(x, bp[k] - np.median(bp[k]), 1)[0] / np.polyfit(x, rp[k] - np.median(rp[k]), 1)[0]
    rng = np.random.default_rng(1)
    draws = np.array([one(rng.integers(0, len(g), len(g))) for _ in range(DRAWS)])
    return [float(one(np.arange(len(g)))), float(np.percentile(draws, 16)), float(np.percentile(draws, 84)), len(g)]


def read(path):
    with open(path, encoding="utf-8") as f:
        got = list(csv.reader(f))[1:]
    return [np.array([float(r[i]) for r in got]) for i in range(len(got[0]))]


def figure(folder, got):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    gaia = json.loads((folder / "gaia.json").read_text(encoding="utf-8"))
    fig, ax = plt.subplots(figsize=(10, 4.2))
    for s in gaia["control_test"]["control"]:
        t, off, cam = asassn(folder / f"asassn-{s}.csv")
        k = np.char.endswith(cam.astype(str), "/g")
        n = np.floor(t[k])
        days = np.unique(n)
        ax.plot(days, [np.median(off[k][n == d]) for d in days], ".", ms=1.5, color="#b8b8b8")
    t, off, cam = asassn(folder / f"asassn-{STAR}.csv")
    n = np.floor(t)
    days = np.unique(n)
    ax.plot(days, [np.median(off[n == d]) for d in days], ".", ms=2.5, color="#33658a", label="6109325588241559296, a night's median")
    ax.plot([], [], ".", color="#b8b8b8", label="its 8 neighbours of like brightness and colour, g")
    ax.set_ylim(0.45, -0.45)
    ax.set_xlabel("MJD")
    ax.set_ylabel("magnitudes below usual")
    ax.legend(loc="lower left", fontsize=8)
    fig.tight_layout()
    fig.savefig(folder / "swing.png", dpi=150)
    plt.close(fig)


def text(got, commit, draft):
    gaia = got["gaia"]
    s = gaia["source"]
    g = {c: v for c, v in got["cameras"].items() if c.endswith("/g")}
    first = [v[str(YEARS[0])][0] for v in g.values() if str(YEARS[0]) in v]
    last = [v[str(YEARS[1])][0] for v in g.values() if str(YEARS[1]) in v]
    ctrl = [v for v in got["control"].values() if v is not None]
    near = [x for x in gaia["within_30_arcsec"] if x["source_id"] != STAR]
    brightest = min(near, key=lambda x: float(x["phot_g_mean_mag"])) if near else None
    b = got["gaia_bands"]
    late = max(b["G"], key=int)
    m = got["masses"]
    got["orbit_words"] = {"type": got["orbit"]["solution_type"], "masses": (
        f"Gaia's masses (nss_masses, {m['combination_method']}), which rest on models of the star and are not measured by the orbit, put the star at {m['m1']:.2f} Suns ({m['m1_lower']:.2f} to {m['m1_upper']:.2f}) and its companion at "
        f"{m['m2_lower']:.2f} Suns at least" + (f" (at most {m['m2_upper']:.2f})" if 'm2_upper' in m else "") + f", with a flux ratio of {m.get('fluxratio_lower', 0):.2f} to "
        f"{m['fluxratio_upper']:.2f} allowed." if m else "Gaia gives no masses.")}
    cams = got["cameras"]
    span = lambda year, band: (lambda v: f"{min(v):+.3f} to {max(v):+.3f}")([x[year][0] for c, x in cams.items() if c.endswith(band) and year in x])  # noqa: E731
    got["orbit_words"].update(g2020=span("2020", "/g"), g2024=span("2024", "/g"), v2016=span("2016", "/V"))
    ti = got["tess_images"]
    got["tess_words"] = (f"TESS has no light curve of it from MIT's quick-look pipeline. Its light made from TESS's full images (sectors {', '.join(map(str, ti['sectors']))}; "
                         f"`tools/gaia_f_star_tess.py`, a test fixed before the light was read, b4468bb) shows no periodic change of its own between 0.2 and 13 days against its 8 neighbours: verdict "
                         f"\"{ti['verdict']}\". Its strongest period from 0.2 to 13 days is {ti['star']['period']:.3f} days, {ti['star']['semi_amplitude'] * 1000:.1f} thousandths of a magnitude, "
                         f"smaller than every neighbour's strongest, which are at {min(ti['neighbour_periods']):.1f} to {max(ti['neighbour_periods']):.1f} days, near TESS's own orbit; "
                         "Spots and rotation are not ruled out: with much sky in TESS's pixels at G 14 a change below its noise would not show, nor one slower than 13 days, "
                         "one that comes and goes, or one that differs between sectors. `tess_images.json` is that test's record as it stood, its periods and verdict "
                         "kept, not its light: `check` reads them from it and does not work them out again.")
    it = got["neowise_test"]
    return f"""{"**DRAFT, not published: it awaits review.**" + chr(10) + chr(10) if draft else ""}## Summary

Gaia DR4 {STAR} (G {float(s['phot_g_mean_mag']):.2f}, BP−RP {float(s['bp_rp']):.2f}; about {float(s['teff']):,.0f} K and log g {float(s['logg']):.1f} by Gaia DR4, so an F star;
parallax {float(s['parallax']):.3f} ± {float(s['parallax_error']):.3f} mas) dimmed and brightened by about a quarter of a magnitude over six years. In each of
ASAS-SN's {len(g)} g-band cameras it was {min(first):.2f} to {max(first):.2f} mag below its usual in {YEARS[0]} and {-max(last):.2f} to {-min(last):.2f} mag above it in {YEARS[1]}. The change is specific to this source: its 8
neighbours of like brightness and colour, measured by the same cameras, did not change so. Gaia DR4 finds its light centre going round an orbit of about
{got['orbit']['period']:,.0f} days, so it most likely has a companion. Whether the swing is the F star's own light, the companion's or matter's round them, or
something of the measurements at this one place is not known, nor is the cause. This note reports the behaviour and the tests made of it; it does not
say what the star is doing.

## The swing, and its neighbours

ASAS-SN's measurements, each camera, field and band on its own usual, the median of each year with 10 measurements or more:

| Camera | {" | ".join(sorted({y for v in g.values() for y in v}))} |
|---|{"---|" * len(sorted({y for v in g.values() for y in v}))}
{chr(10).join(f"| {c} | " + " | ".join(f"{v[y][0]:+.3f}" if y in v else "" for y in sorted({y for v in g.values() for y in v})) + " |" for c, v in g.items())}

Positive is fainter. The older V-band cameras ({", ".join(c for c in got['cameras'] if c.endswith('/V'))}) cover 2014 to 2018, when the star held steady.

**A test fixed before its neighbours were read** (`tools/gaia_f_star_control.py`, committed at c223074): up to 8 stars of Gaia DR4 within 10 arcminutes, G within
0.7 of the star's and BP−RP within 0.3, nearest first; the measure, the median of {YEARS[0]}'s measurements less {YEARS[1]}'s; the swing is the star's own if it is over
0.15 mag and no neighbour's is over half of it the same way. The star's is **{got['swing']:.3f} mag** ({got['n_first']} and {got['n_last']} measurements); the neighbours' are
{min(ctrl):+.3f} to {max(ctrl):+.3f}. The test's verdict, in its own words, is "{got['verdict']}": the change is specific to the source and not shared by its neighbours. ASAS-SN's six
cameras are not six surveys: they share a pipeline and a place on the sky, so what they agree on is the source, not necessarily the star.

| Neighbour (Gaia DR4) | G | BP−RP | Away (arcmin) | Measurements {YEARS[0]} / {YEARS[1]} | {YEARS[0]} less {YEARS[1]} (mag) |
|---|---|---|---|---|---|
{chr(10).join(f"| {x['source_id']} | {x['g']:.2f} | {x['bp_rp']:.2f} | {x['sep_arcmin']:.1f} | {x['n_first']} / {x['n_last']} | " + (f"{x['swing']:+.3f}" if x['swing'] is not None else "too few") + " |" for x in got['neighbours'])}

## Its colour, in Gaia

Gaia DR4's epoch photometry, with the project's filter for it (`gaia_curves.sound`: at least 5 detectors, an error not 5 times the usual unless the change is
5 errors itself, and the days Gaia's scan law makes doubtful left out), which keeps {got['gaia_kept']} of {got['gaia_visits']} visits; of {YEARS[0]}'s {len(got['visits_2020'])}, it keeps
{sum(v['kept'] for v in got['visits_2020'])}. Each year's median against the star's whole median: within {got['steady_to_2018']:.3f} in every band from 2015 to 2018; in {late}, G {b['G'][late][0]:+.3f},
BP {b['BP'][late][0]:+.3f} and RP {b['RP'][late][0]:+.3f} ({b['G'][late][1]} visits). It fades more in blue: over the {got['bp_over_rp'][3]} visits with all three bands, BP changes {got['bp_rp_per_g'][0]:.2f} and RP {got['bp_rp_per_g'][1]:.2f} for each magnitude
of G, BP **{got['bp_over_rp'][0]:.2f}** times as much as RP ({got['bp_over_rp'][1]:.2f} to {got['bp_over_rp'][2]:.2f}, the middle 68 per cent of {DRAWS} resamplings of whole visits).
Without {YEARS[0]}'s visits it is {got['bp_over_rp_without_2020'][0]:.2f} ({got['bp_over_rp_without_2020'][1]:.2f} to {got['bp_over_rp_without_2020'][2]:.2f}). For a sense of scale,
Casagrande and VandenBerg's (2018) mean coefficients for Gaia's bands, 3.374 and 2.035, would give {3.374 / 2.035:.2f} for interstellar dust; their coefficients depend on the star's
temperature, so this is an illustration, not a prediction for this star. Grey dust would give 1, and spots cooler than the star over more of its face would redden it too. The
colour alone does not choose between them.

## Its infrared, and what is near it

NEOWISE's W1 at the star, by visit: {got['neowise_visits'][0][1]:.2f} in {int(year(np.array([got['neowise_visits'][0][0]]))[0])} and {got['neowise_visits'][-1][1]:.2f} in
{int(year(np.array([got['neowise_visits'][-1][0]]))[0])}. A test fixed before its neighbours were read (`tools/gaia_f_star_infrared.py`), worked out again here from the exposures it read, finds the star's change of
{it['star']:.3f} mag between 2014 and 2019 to 2024 matched in part by {it['alike']} of {it['used']} sources of like brightness nearby: verdict {it['verdict']}, so much of it may be
NEOWISE's own drift. {allwise(got['allwise'])} Gaia DR4 has {len(near)} other sources within 30 arcseconds, the brightest G
{float(brightest['phot_g_mean_mag']):.1f}, {float(brightest['sep']):.0f} arcseconds away: too faint to move the star's light by this much unless its own changed many times over.

## Known before

The star is not in VSX. Maíz Apellániz and others (2023) flag it from the scatter of Gaia DR3's measurements{maiz(got['maiz_apellaniz_2023'])}; Gaia DR3's own
variability flag for it is {flag(got['maiz_apellaniz_2023'], 'Var')}. Their row is kept in `catalogues.json`. What this note adds is the swing's shape over twelve years, its test against
its neighbours, and its colour. It is in no
other list of variable or binary stars searched at its place (VizieR's every table within 2 arcseconds, 22 December 2026). SIMBAD did not answer.

## A companion, in Gaia's orbit

Gaia DR4 fits the motion of the star's light centre as an orbit (nss_two_body_orbit, solution type {got['orbit_words']['type']}), which is why it gives no RUWE for it: a period of
**{got['orbit']['period']:,.0f} ± {got['orbit']['period_error']:.0f} days**, eccentricity {got['orbit']['eccentricity']:.2f} ± {got['orbit']['eccentricity_error']:.2f}, inclination {got['orbit']['inclination']:.0f} ± {got['orbit']['inclination_error']:.0f}° (so
{min(got['orbit']['inclination'], 180 - got['orbit']['inclination']):.0f}° from face-on, far from edge-on), and a light-centre orbit of {got['orbit']['semi_major_axis']:.3f} ± {got['orbit']['semi_major_axis_error']:.3f} mas, {got['light_centre_au']:.2f} au at its parallax; significance
{got['orbit']['significance']:.1f}, goodness of fit {got['orbit']['gof']:.2f}. Its closest approaches fall at MJD {", ".join(f"{x:,.0f}" for x in got['periastra_mjd'])}. {got['orbit_words']['masses']}
Gaia lists no variability-induced motion for it (nss_vim_fl: {got['vim_rows']} rows).

So the star most likely has a companion on an orbit of about four years. Two cautions. Gaia's measurements run to early 2020, and its own light shows the
swing already under way in them (G {b['G']['2019'][0]:+.2f} in 2019, {b['G'][late][0]:+.2f} in {late}); a star whose light changes beside an unresolved neighbour can make its light
centre move with the change, and an orbit a little shorter than Gaia's years of measurements does not rule that out. It is not tested here. And the yearly medians show no plain repeat of 2020's fading one period on: one period after
2020's faintness ({got['orbit_words']['g2020']} in the g cameras), in 2024, they are at {got['orbit_words']['g2024']}, and one period before it, in 2016, the V cameras are at
{got['orbit_words']['v2016']}. The period is about 4.26 years, not four, and a year's median smooths over what happens within it, so a link between the
swing and the place round the orbit is not ruled out. This was looked at after the orbit was found, not tested by a rule fixed beforehand. Whether the
companion, or matter round it, has to do with the swing is not known.

## What is not known

{got['tess_words']} No spectrum is known: velocities would test Gaia's orbit, and a spectrum through the swing would tell dust from spots or a companion's light.

## What changed in {VERSION}

{NOTE} Every other number is as in 1.0 (doi:{BEFORE[0][3]}), worked out from the same frozen files.

## Data and how it was made

The record holds this note, the ASAS-SN measurements of the star and its 8 neighbours as read (`asassn-*.csv`), Gaia's rows and epoch photometry
(`gaia.json`, `gaia_epochs.csv`), Gaia DR4's orbit and masses for the star (`gaia_orbit.json`), the TESS images' test (`tess_images.json`), NEOWISE's good exposures at the star (`neowise.csv`), every exposure the infrared test read (`neowise_test_rows.json`),
AllWISE's row (`allwise.json`), the catalogue rows found at its place (`catalogues.json`), `results.json` (every number here), the figure, `SHA256SUMS.txt`
and the source at the commit below. All of it was made by `tools/fstar_note.py` at
commit {commit} of <https://github.com/Ryan-Clinton/SignalSearchYoke>, whose `check` works every number out again from the files.

![The star's nights in ASAS-SN against its 8 neighbours'](swing.png)

## How this was made

Most of the work, including the code, analysis and note, was undertaken by AI tools (Claude and ChatGPT) under my direction. I retain responsibility
for the project's objectives, its direction, and the decision to publish.

## References

- Gaia Collaboration 2016, A&A 595, A1 (the mission); Gaia Data Release 4.
- Casagrande, L. and VandenBerg, D. A. 2018, MNRAS 479, L102 (Gaia's extinction coefficients).
- Maíz Apellániz, J. and others 2023, A&A 677, A137 (variability in Gaia DR3).
- Shappee, B. J. and others 2014, ApJ 788, 48; Kochanek, C. S. and others 2017, PASP 129, 104502; Hart, K. and others 2023, arXiv:2304.03791 (ASAS-SN).
- Mainzer, A. and others 2014, ApJ 792, 30 (NEOWISE).

## Acknowledgements

This work uses data from the European Space Agency mission Gaia (<https://www.cosmos.esa.int/gaia>), processed by the Gaia Data Processing and
Analysis Consortium; from ASAS-SN; and from NEOWISE, a project of the Jet Propulsion Laboratory and the California Institute of Technology funded by NASA.
"""


def allwise(rows):
    """AllWISE at the star, in words: W1-W2, and whether W3 and W4 are detected (signal to noise over 5)."""
    if not rows:
        return "AllWISE has no source within 3 arcseconds."
    r = rows[0]
    unseen = [b for b in ("3", "4") if not r[f"w{b}snr"] or float(r[f"w{b}snr"]) < 5]
    return (f"AllWISE has W1−W2 {float(r['w1mpro']) - float(r['w2mpro']):+.2f}, as a star's own light gives"
            + (f"; W{' and W'.join(unseen)}, where warm dust would show, {'are' if len(unseen) > 1 else 'is'} not detected (signal to noise under 5), so they say nothing of it." if unseen else "."))


def flag(row, name):
    """One field of a VizieR row as gaia_known keeps it ("name=value ...")."""
    got = dict(x.split("=", 1) for x in (row or ["", ""])[1].split() if "=" in x)
    return got.get(name, "not given")


def maiz(row):
    """Their flag as given (one letter a band, G, BP, RP), and each band's astrophysical spread over its uncertainty from the same row."""
    f = flag(row, "VarF")
    if f == "not given":
        return ""
    times = ", ".join(f"{b} {float(flag(row, s)) / float(flag(row, 'S' + s)):.0f}" for b, s in (("G", "SG"), ("BP", "SBP"), ("RP", "SRP")))
    return f", flag {f} for G, BP and RP; their row gives each band's spread beyond the instrument's at {times} times its uncertainty"


def sums(folder):
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(folder.iterdir()) if f.is_file() and f.name != "SHA256SUMS.txt"}


def make():
    import report_publish
    if subprocess.run(["git", "status", "--porcelain", "--", "tools", "docs/environments"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip():
        raise SystemExit("commit tools/ first: the note names the commit it was made with")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()[:12]
    draft = "--draft" in sys.argv
    doi = sys.argv[sys.argv.index("--doi") + 1] if "--doi" in sys.argv else None
    earlier = Path(sys.argv[sys.argv.index("--from") + 1]).resolve() if "--from" in sys.argv else None
    if earlier == FOLDER.resolve():
        raise SystemExit("--from must name a copy: make empties publish/drafts/f-star-swing first")
    shutil.rmtree(FOLDER, ignore_errors=True)
    FOLDER.mkdir(parents=True)
    frozen_from(earlier, FOLDER) if earlier else frozen(FOLDER)
    frozen_added(FOLDER)
    got = json.loads(json.dumps({"commit": commit, **numbers(FOLDER)}))
    (FOLDER / "results.json").write_text(json.dumps(got, indent=1), encoding="utf-8", newline="\n")
    figure(FOLDER, got)
    got["gaia"] = json.loads((FOLDER / "gaia.json").read_text(encoding="utf-8"))
    body = text(got, commit, draft)
    pdf = f"note-v{VERSION}.pdf"
    summary = f"Gaia DR4 {STAR}, an F star, dimmed and brightened by about a quarter of a magnitude from 2019 to 2026 while its neighbours held steady; the cause is not known."
    head = ["+++", f'title = "{TITLE}"', f'summary = "{summary}"', f'version = "{VERSION}"', f"date = {date.today()}", f'commit = "{commit}"', f'pdf = "{pdf}"',
            *([f'doi = "{doi}"'] if doi else []), 'based_on = ["https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/", "https://irsa.ipac.caltech.edu/"]', "",
            *(x for v, when, note, was in BEFORE for x in ("[[revisions]]", f'version = "{v}"', f"date = {when}", f'note = "{note}"', f'pdf = "note-v{v}.pdf"', f'doi = "{was}"', "")),
            "[[revisions]]", f'version = "{VERSION}"', f"date = {date.today()}", f'note = "{NOTE}"', f'pdf = "{pdf}"', *([f'doi = "{doi}"'] if doi else []), "+++", ""]
    (FOLDER / "report.md").write_text("\n".join(head) + body, encoding="utf-8", newline="\n")
    report_publish.TITLE = TITLE
    plain = re.sub(r"<(https?://[^>]+)>", r"\1", body)
    report_publish.pdf(f"# {TITLE}\n\nRyan Clinton, independent researcher. Version {VERSION}, {date.today():%d %B %Y}.{f' doi:{doi}.' if doi else ''}\n\n{plain}",
                       sorted(FOLDER.glob("*.png")), FOLDER / pdf)
    subprocess.run(["git", "archive", "--format=zip", f"--prefix=SignalSearchYoke-source-{commit[:7]}/", "-o", str(FOLDER / f"SignalSearchYoke-source-{commit[:7]}.zip"),
                    commit], cwd=ROOT, check=True)
    (FOLDER / "SHA256SUMS.txt").write_text("".join(f"{h}  {n}\n" for n, h in sums(FOLDER).items()), encoding="utf-8", newline="\n")
    print(FOLDER)


def check(folder):
    from eclipse_report import same
    kept = dict(reversed(line.split("  ")) for line in (folder / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines())
    if kept != sums(folder):
        raise SystemExit("the files are not those of SHA256SUMS.txt")
    results = json.loads((folder / "results.json").read_text(encoding="utf-8"))
    got = json.loads(json.dumps(numbers(folder)))
    differ = [k for k in got if not same(results[k], got[k])]
    if differ:
        raise SystemExit(f"worked out again, these differ from results.json: {differ}")
    print("checksums right, and every number came out the same")


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "tools"))
    if sys.argv[1:2] == ["make"]:
        make()
    elif sys.argv[1:2] == ["check"] and len(sys.argv) == 3:
        check(Path(sys.argv[2]))
    else:
        raise SystemExit(__doc__)
