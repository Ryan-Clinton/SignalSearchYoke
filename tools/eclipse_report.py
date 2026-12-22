"""The report on four eclipsing pairs: its numbers, tables, figures and PDF, made in one run from one frozen set of measurements.

    python tools/eclipse_report.py make            all of it, in publish/drafts/four-eclipsing-pairs/; refused unless tools/ is committed
    python tools/eclipse_report.py make --doi DOI  the same, with the DOI kept for it at Zenodo
    python tools/eclipse_report.py make --from FOLDER   the same from an earlier version's frozen files (its measurements, Gaia's rows, the
                                                    catalogues' rows and TESS's light curves), checked against its SHA256SUMS.txt
    python tools/eclipse_report.py check FOLDER    the checksums, and every number worked out again from the folder's own files
    python tools/eclipse_report.py check FOLDER --elsewhere   the same on another computer, each number held to what rounding can move (near())
    python tools/eclipse_report.py against OLD NEW   whether a new version keeps every table of an old one
    python tools/eclipse_report.py worked FOLDER OUT  every number worked out again from the folder's files, written to OUT (JSON), to set
                                                    one computer's against another's

`make` first writes the measurements used (measurements.csv) and Gaia's rows (gaia.json) into the folder, then reads only those. Needs
docs/environments/gaia-ground-windows.txt. Nothing is posted from here. The measurements are ASAS-SN's and Gaia's.
"""
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import numpy as np

import gaia_eclipse as ge
import gaia_orbit
from gaia_ground import ERROR, LEAST, OUT, ask, nights, share

TITLE = "Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN, one with a 4.3-year period"
VERSION = "1.2"
BEFORE = [("1.0", "2026-12-19", "First release.", "10.5281/zenodo.25430223"),
          ("1.1", "2026-12-21", "Credits two searches of TESS by program that had picked out three of the stars first (Kostov and others 2025; IJspeert and others 2024), which 1.0 missed, with the three stars' TESS numbers and the catalogues' own rows; adds TESS's own light curves, which time both eclipses of the three shorter pairs and show which of 519576350012736640's is the deeper in TESS's band; corrects the count of stars the four were picked from to 46 (one was in VSX under its Gaia DR3 name). No measurement, period, date or conclusion of 1.0 is changed: its tables are the same, file for file.", "10.5281/zenodo.25485507")]
NOTE = ("Gives the depth of 519576350012736640's first eclipse as the range its measurements hardly tell apart, 0.58 to 0.65 mag, where 1.1 gave 0.61 "
        "± 0.02: none falls in the eclipse's bottom, so a flat floor and a pointed one fit as well, and the fit stopped between them where rounding "
        "left it. Each fit is now settled by fixed steps where several fit alike, which moves that star's second depth and both its floors by under "
        "nine tenths of their errors, every other date, period and prediction by under a fifth of its error, and the other depths and floors by under "
        "three tenths; says what the check holds "
        "to on another computer. No conclusion changes. Its limitations say that its measurements are all from surveys, where 1.1 said the author had not observed the "
        "stars: the author's telescope has measured the giant once since, a measurement not used.")
ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "publish" / "drafts" / "four-eclipsing-pairs"
QLP = ROOT / "data" / "external" / "qlp"  # MIT's light curves from TESS, as fetched; the package holds a copy of those used
ENVIRONMENT = ROOT / "docs" / "environments" / "gaia-ground-windows.txt"
SOURCES = ["https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/", "https://doi.org/10.17909/t9-r086-e880"]   # the data: Gaia, ASAS-SN, TESS QLP
GIANT, SIX, THREE, FIVE = STARS = ("1983808186729549696", "519576350012736640", "523649593913651072", "2198402757348761344")
TIC = {SIX: 278856234, THREE: 283142658, FIVE: 329760374}      # the three shorter pairs in the TESS Input Catalog
REACH = 15
GUESS = {SIX: (57015.334, 20.56435, 57027.2), THREE: (57020.7645, 12.35408, 57017.396), FIVE: (57010.665, 7.75832, 57015.098)}
DEEP, SHALLOW = 58048.3, 58364.1  # MJD, the giant's two eclipses to start from
START, END, LAST = 61405, 62501, 62800             # MJD of 1 January 2027 and 2030, and of late October 2030 for the giant
GAIA_DAY = 55197.0                # Gaia's times and the dip catalogue's are days after JD 2455197.5
SEEN = {GIANT: 2848.1738, SIX: 2784.7474}       # the one fade each has in Juenemann's catalogue
PUBLISHED = {GIANT: ("Gaia DR4's orbit", 1577.88), THREE: ("Gaia DR4, eclipses", 1 / 0.015527235462261736), FIVE: ("ATLAS", 61.530156)}
GREEN, BROWN = "#1b7f79", "#b5542b"
COLOURS = {"g": GREEN, "V": BROWN}

LICENCES = """Whose each file is, and its terms

measurements.csv
    ASAS-SN's measurements, from Sky Patrol V3, not the author's. Each is given as magnitudes from the usual of its camera, field and filter, with
    that usual beside it, so ASAS-SN's own values can be worked back. ASAS-SN asks for Shappee and others 2014 (ApJ 788, 48) and Kochanek and
    others 2017 (PASP 129, 104502) to be cited. No licence for passing its measurements on was found stated, and none is given here.

hlsp_qlp_tess_ffi_*.fits
    MIT's Quick-Look Pipeline light curves from TESS (Huang and others 2020; Kunimoto and others 2021; doi:10.17909/t9-r086-e880), as served by
    MAST, unchanged, the latest version of each sector. MAST's high-level science products may be passed on under CC BY 4.0
    (https://archive.stsci.edu/publishing/data-use), with credit to their authors and to MAST, as given here.

earlier_catalogues.tsv
    The rows of the earlier catalogues that list the three shorter pairs (Kostov and others 2025, VizieR J/ApJS/279/50; IJspeert and others 2024,
    VizieR J/A+A/691/A242), every column as VizieR gives it, so the credit in the report can be checked against them. Not the author's: cite the
    papers.

gaia.json
    Rows of Gaia Data Release 4: ESA/Gaia/DPAC, under CC BY-NC 3.0 IGO (https://www.cosmos.esa.int/web/gaia-users/license). "own_light" and
    "asassn_measurements" in it were worked out here.

report, figures, results.json, eclipses.csv, giant_eclipses_timed_alone.csv, predicted.csv
    The author's analysis of those data: CC BY 4.0.

The code that made them, at https://github.com/Ryan-Clinton/SignalSearchYoke and in the source zip beside this, is under the MIT licence but for what its THIRD_PARTY_NOTICES.md names.
"""


def freeze(folder):
    """Write the measurements used and Gaia's rows; return the checksums of ASAS-SN's files they came from."""
    import pandas as pd
    raw, rows, stars = {}, [], {}
    for star in STARS:
        path = OUT / "ground" / f"{star}.csv"
        if not path.exists():
            from asassnV3 import Client
            nights(star, Client())
        raw[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        d = pd.read_csv(path)
        stars[star] = {"asassn_measurements": len(d)}
        d = d[(d.quality == 0) & (d.flux > 0) & (d.flux_err < ERROR * d.flux)]
        for (camera, field, band), x in d.groupby(["camera", "field", "band"]):
            if len(x) >= LEAST:
                usual = x.flux.median()
                for t, flux, error in zip(x.bjd, x.flux, x.flux_err):
                    rows.append([star, camera, field, band, f"{t:.6f}", f"{-2.5 * np.log10(flux / usual):.6f}", f"{2.5 / np.log(10) * error / flux:.6f}", f"{-2.5 * np.log10(usual / 3631e3):.4f}"])
        row = ask(f"SELECT source_id, ra, dec, pmra, pmdec, ref_epoch, phot_g_mean_mag, parallax, parallax_error FROM gaiadr4.gaia_source WHERE source_id={int(star)}")[0]
        stars[star] |= {"gaia": row, "own_light": share(row, 16)}
    freeze_tess(folder)
    rows.sort(key=lambda r: (STARS.index(r[0]), float(r[4])))
    table(folder / "measurements.csv", ["gaia_dr4", "camera", "field", "band", "bjd_tdb", "magnitudes_fainter_than_usual", "error", "usual_magnitude"], rows)
    orbit = ask(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id={GIANT}")[0]
    (folder / "gaia.json").write_text(json.dumps({"stars": stars, "orbit": orbit}, indent=1), encoding="utf-8")
    freeze_earlier(folder)
    return raw


EARLIER = {"J/ApJS/279/50/table2": "Kostov and others 2025, stars that may eclipse, unchecked", "J/ApJS/279/50/table3": "Kostov and others 2025, checked",
           "J/A+A/691/A242/obaf-eb1": "IJspeert and others 2024, candidates"}
EARLY = ROOT / "data" / "external" / "earlier_catalogues.tsv"   # VizieR's rows of them for the three shorter pairs, as read


FROZEN = ("measurements.csv", "gaia.json", "earlier_catalogues.tsv")     # with TESS's light curves, what a correction takes from the version before


def freeze_from(old, folder):
    """Copies an earlier version's frozen files, so a correction works from the same measurements; returns its ASAS-SN checksums."""
    kept = dict(reversed(line.split("  ")) for line in (old / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines())
    names = [*FROZEN, *(n for n in kept if n.startswith("hlsp_qlp_"))]
    for name in names:
        if hashlib.sha256((old / name).read_bytes()).hexdigest() != kept[name]:
            raise SystemExit(f"{old / name} is not the file of its SHA256SUMS.txt")
        shutil.copy2(old / name, folder / name)
    return json.loads((old / "results.json").read_text(encoding="utf-8"))["asassn_files_sha256"]


def freeze_earlier(folder):
    """Copies into the folder the rows of the earlier catalogues that list the three shorter pairs, every column as VizieR gives it, read the first time."""
    import requests
    from gaia_known import VIZIER
    if not EARLY.exists():
        stars = json.loads((folder / "gaia.json").read_text(encoding="utf-8"))["stars"]
        parts = []
        for star in TIC:
            row = stars[star]["gaia"]
            for table, what in EARLIER.items():
                for server in VIZIER:
                    try:
                        r = requests.get(f"{server}/viz-bin/asu-tsv", params={"-source": table, "-c": f"{float(row['ra']):.6f} {float(row['dec']):+.6f}", "-c.rs": 5,
                                                                              "-out.all": "", "-out.add": "_r", "-sort": "_r"}, timeout=120)
                    except requests.RequestException:
                        continue
                    if r.ok and "#INFO\tQUERY_STATUS=\"ERROR" not in r.text:
                        lines = [x for x in r.text.splitlines() if x and x[0] != "#"]
                        parts.append(f"# Gaia DR4 {star} (TIC {TIC[star]}), within 5 arcseconds, in {table}: {what}\n" + ("\n".join(lines) if len(lines) > 3 else "(no row)"))
                        break
                else:
                    raise SystemExit(f"VizieR gave no answer for {star} in {table}")
        EARLY.write_text("\n\n".join(parts) + "\n", encoding="utf-8", newline="\n")
    shutil.copy2(EARLY, folder / "earlier_catalogues.tsv")


def qlp(where, tic):
    """MIT's light curve files of one star, one a sector: the latest version of each, so no sector is counted twice."""
    import re
    best = {}
    for f in sorted(where.glob(f"hlsp_qlp_tess_ffi_s*-{tic:016d}_tess_v*_llc.fits")):
        sector, version = (int(x) for x in re.search(r"_s(\d+)-\d+_tess_v(\d+)_", f.name).groups())
        if version > best.get(sector, (0, None))[0]:
            best[sector] = (version, f)
    return [f for _, (_, f) in sorted(best.items())]


def freeze_tess(folder):
    """Copies into the folder MIT's light curves from TESS (QLP) of the three shorter pairs, every sector MAST has, fetched the first time."""
    from astroquery.mast import Observations
    for star, tic in TIC.items():
        if not qlp(QLP, tic):
            o = Observations.query_criteria(provenance_name="QLP", target_name=str(tic))
            p = Observations.get_product_list(o)
            QLP.mkdir(parents=True, exist_ok=True)
            Observations.download_products(p[[str(f).endswith("llc.fits") for f in p["productFilename"]]], download_dir=str(QLP), flat=True)
        for f in qlp(QLP, tic):
            shutil.copy2(f, folder / f.name)


def tess(folder, star, both):
    """What TESS's own light (MIT's light curves in the folder) says of each kind of eclipse: timed by itself from ASAS-SN's ephemeris, its period, how far
    its middle is from ASAS-SN's at the same eclipse, and its depth in TESS's red light. QLP's times are at the Sun's centre for the star already."""
    from astropy.io import fits
    from gaia_tess_times import fit
    curves = []
    import re
    sectors = []
    for f in qlp(folder, TIC[star]):
        with fits.open(f) as h:
            d = h[1].data
            k = np.isfinite(d["TIME"]) & np.isfinite(d["SAP_FLUX"]) & (d["QUALITY"] == 0) & (d["SAP_FLUX"] > 0)
            if k.sum() > 100:
                curves.append((np.asarray(d["TIME"][k], float) + 56999.5, np.asarray(d["SAP_FLUX"][k], float) / float(np.median(d["SAP_FLUX"][k]))))
                sectors.append(int(re.search(r"_s(\d+)-", f.name)[1]))
    out = []
    for e in both:
        got = fit(curves, e["bjd"] - 2400000.5, e["period"], e["whole"])
        if not got:
            out.append(None)
            continue
        turn = round((got["middle"] - (e["bjd"] - 2400000.5)) / e["period"])
        ours = e["bjd"] - 2400000.5 + turn * e["period"]
        error = float(np.hypot(got["covariance"][0][0] ** 0.5, np.hypot(e["errors"][0], turn * e["period_error"])))
        each = []                                       # every eclipse by itself, against ASAS-SN's ephemeris, and the sector it is in
        for x in got["eclipses"]:
            n = round((x["at"] - (e["bjd"] - 2400000.5)) / e["period"])
            off = x["at"] - (e["bjd"] - 2400000.5 + n * e["period"])
            sector = next(s for s, (t, _) in zip(sectors, curves) if t.min() - 1 <= x["at"] <= t.max() + 1)
            each.append({"at": x["at"], "minutes": off * 1440, "error_minutes": float(np.hypot(x["error"], np.hypot(e["errors"][0], n * e["period_error"]))) * 1440,
                         "depth": x["depth"], "sector": sector})
        depths = np.array([x["depth"] for x in got["eclipses"]])
        out.append({"each": each, "depth_error": float(1.2533 * depths.std(ddof=1) / np.sqrt(len(depths))) if len(depths) > 1 else None, "eclipses": len(got["eclipses"]), "period": float(got["period"]), "period_error": float(got["covariance"][1][1] ** 0.5), "middle": float(got["middle"]),
                    "from_asassn_minutes": float((got["middle"] - ours) * 1440), "error_minutes": error * 1440,
                    "depth": float(np.median([x["depth"] for x in got["eclipses"]])), "sectors": len(curves)})
    return out


def light(folder, star):
    """{column: values} of the frozen measurements of one star: t (MJD), off, error, band, usual."""
    with open(folder / "measurements.csv", encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["gaia_dr4"] == star]
    return {"t": np.array([float(r["bjd_tdb"]) - 2400000.5 for r in rows]), "off": np.array([float(r["magnitudes_fainter_than_usual"]) for r in rows]),
            "error": np.array([float(r["error"]) for r in rows]), "band": np.array([r["band"] for r in rows]), "usual": np.array([float(r["usual_magnitude"]) for r in rows])}


def eclipse(middle, depth, whole, flat, errors, period, period_error, draws, place, length, depths):
    """What the report says of one eclipse. `draws` are of (middle, period)."""
    nexts = []
    for n in range(int(np.ceil((START - middle) / period)), int((length - middle) / period) + 1):
        nexts.append([round(ge.from_earth(middle + n * period, *place)[0], 4), round(float((draws[:, 0] + n * draws[:, 1]).std()), 4)])
    return {"bjd": middle + 2400000.5, "hjd": ge.from_earth(middle, *place)[1], "period": period, "period_error": period_error, "depth": depth, "whole": 2 * whole,
            "flat": 2 * flat, "errors": [float(x) for x in errors], "next": nexts, "depths": list(depths)}


def searched(t, off):
    """The period between 2 and 100 days that a box-shaped dip fits best, with no first guess: what a blind search finds."""
    from astropy.timeseries import BoxLeastSquares
    length = 0.2
    periods = np.exp(np.arange(np.log(2), np.log(100), length / 3 / np.ptp(t)))
    return float(periods[int(np.argmax(BoxLeastSquares(t, -off, 0.02).power(periods, length, objective="snr").power))])


def short(star, t, off, place):
    middle, period, other = GUESS[star]
    best, drawn, depths = ge.timed(t, off, (middle, period), profile=True)
    error = drawn.std(axis=0)
    one = eclipse(best[0], best[2], best[3], best[4], [error[0], error[2], 2 * error[3], 2 * error[4]], best[1], error[1], drawn[:, :2], place, END, depths)
    two, tries, depths = ge.second(t, off, other, best[1], profile=True)
    e = tries.std(axis=0)
    pairs = np.stack([tries[:, 0], np.random.default_rng(6).normal(best[1], error[1], len(tries))], 1)
    two = eclipse(two[0], two[1], two[2], two[3], [e[0], e[1], 2 * e[2], 2 * e[3]], best[1], error[1], pairs, place, END, depths)
    return [one, two], {"blind": searched(t, off)}


def giant(t, off, place):
    """Its two eclipses, the shallow one from 2018 alone, and what each later window held."""
    best, drawn, depths = ge.timed(t, off, (DEEP, 1556.06), reach=REACH, profile=True)
    events = ge.alone(t, off, best, drawn[:, 2:], REACH)
    (middle, period), cov = ge.line(events)
    wrong, e = cov[1, 1] ** 0.5, drawn.std(axis=0)
    draws = np.random.default_rng(5).multivariate_normal((middle, period), cov, 4000)
    deep = eclipse(middle, best[2], best[3], best[4], [cov[0, 0] ** 0.5, e[2], 2 * e[3], 2 * e[4]], period, wrong, draws, place, LAST, depths)
    held = {"deep": ge.windows(t, off, best, REACH)}
    only = np.abs(t - SHALLOW) < 60                                              # 2018 and nothing later, in the shape as in the time
    form, shapes, depths = ge.timed(t[only], off[only], (SHALLOW, period), reach=REACH, profile=True)
    form[1] = period
    rest = np.abs(t - SHALLOW) < 700                                             # with the years round it, for the nights' usual scatter
    late = ge.alone(t[rest], off[rest], form, shapes[:, 2:], REACH)
    e, draws = shapes.std(axis=0), ge.shared(late, period, wrong, 4000)
    shallow = eclipse(late[0][1], form[2], form[3], form[4], [late[0][2], e[2], 2 * e[3], 2 * e[4]], period, wrong, draws, place, LAST, depths)
    held["shallow"] = ge.windows(t, off, np.array([late[0][1], *form[1:]]), REACH)
    # what 2018 and the deep eclipses' period say of late 2022, against the nights measured then
    due, pick = late[0][1] + period, np.random.default_rng(7).integers(0, len(shapes), 4000)
    near = np.abs(t - due) < REACH
    at, down, many = ge.by_night(t[near], off[near])
    said = np.array([ge.shape([m + p, 1e6, *shapes[i][2:]], at) for (m, p), i in zip(draws, pick)])
    quiet = np.abs(t - DEEP - np.round((t - DEEP) / period) * period) > 30
    scatter = 1.4826 * float(np.median(np.abs(ge.by_night(t[quiet], off[quiet])[1])))
    test = {"nights": [[float(a), float(d), int(m), float(x), float(y)] for a, d, m, x, y in zip(at, down, many, said.mean(0), said.std(0))], "scatter": scatter,
            "as_predicted": float((((down - said.mean(0)) ** 2) / (scatter ** 2 + said.var(0))).sum()), "no_eclipse": float(((down / scatter) ** 2).sum())}
    # a shorter true period, 1556 over a whole number, would put deep eclipses between those seen
    spare = []
    for k in range(2, 79):
        turns = ge.windows(t, off, np.array([middle, period / k, *best[2:]]), min(REACH, 0.45 * period / k))
        spare.append([k, sum(w[0] == "not faded" for n, w in turns.items() if n % k)])
    return [deep, shallow], {"events": [["deep", *x] for x in events] + [["shallow", *x] for x in late], "held": {k: {str(n): w for n, w in v.items()} for k, v in held.items()},
                             "test": test, "shorter": spare, "cov": cov.tolist()}


def one(job):
    folder, star = job
    gaia = json.loads((folder / "gaia.json").read_text(encoding="utf-8"))["stars"][star]
    row, d = gaia["gaia"], light(folder, star)
    place, t, off = (float(row["ra"]), float(row["dec"])), d["t"], d["off"]
    both, more = giant(t, off, place) if star == GIANT else short(star, t, off, place)
    years = float(row["ref_epoch"]) - 2000
    dec = place[1] - float(row["pmdec"]) * years / 3.6e6
    out = {"star": star, "j2000": [place[0] - float(row["pmra"]) * years / 3.6e6 / np.cos(np.radians(dec)), dec], "g": float(row["phot_g_mean_mag"]), "own_light": gaia["own_light"],
           "usual": {b: round(float(d["usual"][d["band"] == b].mean()), 2) for b in sorted(set(d["band"]))}, "asassn_measurements": gaia["asassn_measurements"], "measurements": len(t),
           "nights": len(np.unique(np.floor(t))), "from": float(t[0]), "to": float(t[-1]), "eclipses": both, **more}
    out["phase"] = ((both[1]["bjd"] - both[0]["bjd"]) / both[0]["period"]) % 1
    if star != GIANT:
        out["tess"] = tess(folder, star, both)
    if star in SEEN:                 # how far from the nearest middle of each eclipse the catalogued fade fell
        at = SEEN[star] + GAIA_DAY
        out["seen"] = [[float((at - b["bjd"] + 2400000.5 + b["period"] / 2) % b["period"] - b["period"] / 2), b["whole"] / 2] for b in both]
    # how much of the fading each period explains
    period, widths = both[0]["period"], [1.1 * (b["whole"] + b["flat"]) / 2 for b in both]
    x, y = ge.by_night(t, off)[:2] if star == GIANT else (t, off)
    least = min(b["depth"] for b in both) / 2
    out["periods"] = [[name, p, *ge.explained(x, y, p, widths, least)] for name, p in (("This report", period), *([PUBLISHED[star]] if star in PUBLISHED else []), ("Half of it", period / 2), ("Twice it", 2 * period))]
    return out


def against(folder, big):
    """Gaia's orbit of the giant, with its errors' correlations, and how far its crossings and period are from the eclipses'."""
    r = json.loads((folder / "gaia.json").read_text(encoding="utf-8"))["orbit"]
    names = ("period", "t_periastron", "eccentricity", "arg_periastron")
    x, _ = gaia_orbit.draws(r)
    out = {n: [float(r[n]), float(r[n + "_error"])] for n in (*names, "inclination")}
    deep, shallow = (e["bjd"] - 2400000.5 for e in big["eclipses"])
    crossed = []
    for name, near in (("deep", deep), ("shallow", shallow)):
        for side in (90, 270):
            at = gaia_orbit.crossing(*(float(r[n]) for n in names), side, near)
            if abs(at - near) < 100:
                drawn = gaia_orbit.crossing(*(x[n] for n in names), side, near)
                out[name] = [float(at), float(drawn.std()), side]
                crossed.append(drawn)
    far = np.array([out["period"][0] - big["eclipses"][0]["period"], out["deep"][0] - deep, out["shallow"][0] - shallow])
    cov = np.cov([x["period"], *crossed])
    cov[:2, :2] += np.array(big["cov"])[::-1, ::-1]
    cov[2, 2] += big["eclipses"][1]["errors"][0] ** 2
    out["together"] = float(far @ np.linalg.solve(cov, far))
    out["apart"] = [[float(a), float(b)] for a, b in zip(far, np.sqrt(np.diag(cov)))]
    return out


def numbers(folder):
    with ProcessPoolExecutor(4) as pool:
        stars = list(pool.map(one, [(folder, s) for s in STARS]))
    return {"stars": stars, "orbit": against(folder, stars[0])}


def figures(folder, stars):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    for s in stars:
        d = light(folder, s["star"])
        t, off, band = d["t"], d["off"], d["band"]
        deep, other = s["eclipses"]
        period, start = deep["period"], deep["bjd"] - 2400000.5
        phase = (t - start) / period
        fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), gridspec_kw={"width_ratios": [1.5, 1, 1]})
        low = 1.25 * max(deep["depth"], other["depth"]) + 0.05
        for b, colour in COLOURS.items():
            k = band == b
            for turn in (-1, 0, 1):
                axes[0].plot((phase[k] + 0.25) % 1 - 0.25 + turn, off[k], ".", ms=2, color=colour, alpha=0.5, mew=0)
            for a, e, at in ((axes[1], deep, 0), (axes[2], other, s["phase"])):
                days = ((phase[k] - at + 0.5) % 1 - 0.5) * period
                unit = 1 if s["star"] == GIANT else 24
                a.plot(days * unit, off[k], ".", ms=4, color=colour, alpha=0.6, mew=0, label=b)
                x = np.linspace(-1.1, 1.1, 400) * e["whole"]
                a.plot(x * unit, ge.shape([0, 1e6, e["depth"], e["whole"] / 2, e["flat"] / 2], x), color="#333333", lw=1)
                a.set_xlim(-1.1 * e["whole"] * unit, 1.1 * e["whole"] * unit)
                a.set_xlabel("Days from middle" if unit == 1 else "Hours from middle")
        axes[0].set_xlim(-0.25, 1.25)
        axes[0].set_xlabel("Phase")
        axes[0].set_ylabel("Magnitudes fainter than usual")
        for a, name in zip(axes, ("Whole orbit", "Eclipse at phase 0", f"Eclipse at phase {s['phase']:.3f}")):
            a.set_title(name, fontsize=10)
            a.set_ylim(low, -0.12)
            a.spines[["top", "right"]].set_visible(False)
        axes[1].legend(frameon=False, markerscale=2, loc="lower right", title="ASAS-SN")
        fig.tight_layout()
        fig.savefig(folder / f"{s['star']}.png", dpi=160)
        plt.close(fig)
    big, d = stars[0], light(folder, GIANT)
    deep, shallow = big["eclipses"]
    late = shallow["bjd"] - 2400000.5
    shown = [(f"Deep, {day(at, True)}", at, deep) for k, _, at, _ in big["events"] if k == "deep"] + [(f"Shallow, {day(late, True)}", late, shallow), (f"Shallow, due {day(late + shallow['period'], True)}", late + shallow["period"], shallow)]
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.2))
    for a, (name, at, e) in zip(axes.flat, shown):
        for b, colour in COLOURS.items():
            k = (d["band"] == b) & (np.abs(d["t"] - at) < 16)
            a.errorbar(d["t"][k] - at, d["off"][k], d["error"][k], fmt=".", ms=5, lw=0.8, color=colour, label=b)
        x = np.linspace(-16, 16, 500)
        a.plot(x, ge.shape([0, 1e6, e["depth"], e["whole"] / 2, e["flat"] / 2], x), color="#333333", lw=1, ls="--" if "due" in name else "-")
        a.set_title(name, fontsize=10)
        a.set_xlim(-16, 16)
        a.set_ylim((0.4, -0.08) if e is deep else (0.2, -0.08))
        a.set_xlabel("Days from middle")
        a.spines[["top", "right"]].set_visible(False)
    for a in axes[:, 0]:
        a.set_ylabel("Magnitudes fainter than usual")
    axes[1, 2].axis("off")
    axes[1, 2].legend(*axes[0, 2].get_legend_handles_labels(), frameon=False, loc="center", title="ASAS-SN\n(solid line: fitted;\ndashed: predicted)")
    fig.tight_layout()
    fig.savefig(folder / "giant-eclipses-one-by-one.png", dpi=160)
    plt.close(fig)


def table(path, head, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([head, *rows])


def stages(big, d):
    """[(which, middle, its error, nights before, on the way down, at the floor, on the way up, after)] of each of the giant's eclipses, within 16 days."""
    deep, shallow = big["eclipses"]
    late = shallow["bjd"] - 2400000.5
    rows = [(f"Deep, {day(at, True)}", at, e, deep) for k, _, at, e in big["events"] if k == "deep"] + [(f"Shallow, {day(late, True)}", late, shallow["errors"][0], shallow)]
    rows.append((f"Shallow, due {day(late + shallow['period'], True)}", late + shallow["period"], float(np.hypot(shallow["errors"][0], shallow["period_error"])), shallow))
    out = []
    for name, at, error, e in rows:
        x = ge.by_night(d["t"], d["off"])[0] - at
        x = x[np.abs(x) < 16]
        out.append([name, at, error, *np.histogram(x, [-16, -e["whole"] / 2, -e["flat"] / 2, e["flat"] / 2, e["whole"] / 2, 16])[0].tolist()])
    return out


def tables(folder, stars, into=None):
    """The three tables of results.json's stars, in `into` (the folder itself unless given; check() makes them again elsewhere to compare)."""
    into = into or folder
    names = ("phase 0", "other")
    table(into / "eclipses.csv", ["gaia_dr4", "eclipse", "phase", "epoch_bjd_tdb", "epoch_hjd_utc", "epoch_error_d", "period_d", "period_error_d", "depth_mag", "depth_error", "depth_min_mag", "depth_max_mag", "length_d", "length_error",
                                    "flat_d", "flat_error"],
          [[s["star"], n, round(s["phase"] * i, 5), round(e["bjd"], 4), round(e["hjd"], 4), round(e["errors"][0], 5), round(e["period"], 6), round(e["period_error"], 7), round(e["depth"], 4),
            round(e["errors"][1], 4), round(e["depths"][0], 4), round(e["depths"][1], 4), round(e["whole"], 3), round(e["errors"][2], 4), round(e["flat"], 3), round(e["errors"][3], 4)] for s in stars for i, (n, e) in enumerate(zip(names, s["eclipses"]))])
    d = light(folder, GIANT)
    table(into / "giant_eclipses_timed_alone.csv", ["eclipse", "middle_bjd_tdb", "error_d", "nights_before", "nights_on_the_way_down", "nights_at_the_floor", "nights_on_the_way_up", "nights_after"],
          [[n, round(at + 2400000.5, 3), round(e, 3), *rest] for n, at, e, *rest in stages(stars[0], d)])
    table(into / "predicted.csv", ["gaia_dr4", "eclipse", "middle_mjd_utc", "middle_utc", "error_h", "begins_utc", "ends_utc"],
          [[s["star"], n, at, ge.clock(at), round(24 * err, 2), ge.clock(at - e["whole"] / 2), ge.clock(at + e["whole"] / 2)] for s in stars for n, e in zip(names, s["eclipses"]) for at, err in e["next"]])


def depth(e, places=2):
    """An eclipse's depth: with its error, or the range of depths that fit as well where that is the wider."""
    low, high = e["depths"]
    return f"{low:.{places}f} to {high:.{places}f}" if (high - low) / 2 > e["errors"][1] else pm(e["depth"], e["errors"][1], places)


def pm(value, error, places):
    """A value with its error, to more places than asked where the error would otherwise read as nothing."""
    while round(error, places) == 0 and places < 9:
        places += 1
    return f"{value:,.{places}f} ± {error:.{places}f}"


def day(mjd, year=False):
    d = date(1858, 11, 17) + timedelta(days=int(mjd))
    return f"{d.day} {d:%B}" + (f" {d.year}" if year else "")


def sums(folder):
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(folder.iterdir()) if f.is_file() and f.name != "SHA256SUMS.txt"}


def same(a, b):
    """Whether two sets of numbers agree: each to a millionth of its unit (a tenth of a second, for days), and the smallest to 1 part in 1,000.
    Never a share of a date, which is days counted from thousands of years ago: 1 part in a million of it is two days."""
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(map(same, a, b))
    return abs(a - b) <= min(1e-6, 1e-3 * abs(a)) if isinstance(a, float) else a == b


def _eclipse(stack):
    """The eclipse a number sits in."""
    return next(c for c in reversed(stack) if isinstance(c, dict) and "errors" in c)


def _tess(stack):
    """The TESS eclipse (each kind's summary) a number sits in."""
    return next(c for c in reversed(stack) if isinstance(c, dict) and "depth_error" in c)


# Each number of results.json that is given with an error, the error by which it is held: (its place, its error from the dicts and lists it sits in).
OWN = [(re.compile(r"\.eclipses\[\d\]\.(bjd|hjd)$"), lambda s: _eclipse(s)["errors"][0]),
       (re.compile(r"\.eclipses\[\d\]\.period$"), lambda s: _eclipse(s)["period_error"]),
       (re.compile(r"\.eclipses\[\d\]\.(depth|depths\[\d\])$"), lambda s: _eclipse(s)["errors"][1]),
       (re.compile(r"\.eclipses\[\d\]\.whole$"), lambda s: _eclipse(s)["errors"][2]),
       (re.compile(r"\.eclipses\[\d\]\.flat$"), lambda s: _eclipse(s)["errors"][3]),
       (re.compile(r"\.next\[\d+\]\[0\]$"), lambda s: s[-1][1]),
       (re.compile(r"\.tess\[\d\]\.period$"), lambda s: _tess(s)["period_error"]),
       (re.compile(r"\.tess\[\d\]\.(depth|each\[\d+\]\.depth)$"), lambda s: _tess(s)["depth_error"]),
       (re.compile(r"\.tess\[\d\]\.(from_asassn_minutes|each\[\d+\]\.minutes)$"), lambda s: s[-1]["error_minutes"]),
       (re.compile(r"\.tess\[\d\]\.(middle|each\[\d+\]\.at)$"), lambda s: s[-1]["error_minutes"] / 1440),
       (re.compile(r"\.events\[\d+\]\[2\]$"), lambda s: s[-1][3]),
       # a night's foretold fading and its spread enter the test only beside the night's scatter, sqrt(scatter^2 + spread^2): far from the eclipse
       # both are a few hundred-thousandths of a magnitude, set by the few draws whose edge reaches the night, and differ from computer to computer
       (re.compile(r"\.test\.nights\[\d+\]\[3\]$"), lambda s: (s[-3]["scatter"] ** 2 + s[-1][4] ** 2) ** 0.5),
       # the spread y moves that error E by y dy / E, so it is held where that is a twentieth of E: dy within E^2 / y / 20
       (re.compile(r"\.test\.nights\[\d+\]\[4\]$"), lambda s: (s[-3]["scatter"] ** 2 + s[-1][4] ** 2) / max(s[-1][4], 1e-12)),
       # the periods tried, from the star's own (a half and twice it too), by its error; a fade's place in the turn by the eclipse's time
       (re.compile(r"\.periods\[\d\]\[1\]$"), lambda s: s[-3]["eclipses"][0]["period_error"] * s[-1][1] / s[-3]["eclipses"][0]["period"]),
       (re.compile(r"\.seen\[\d\]\[0\]$"), lambda s: s[-3]["eclipses"][s[-2].index(s[-1])]["errors"][0]),
       (re.compile(r"\.seen\[\d\]\[1\]$"), lambda s: s[-3]["eclipses"][s[-2].index(s[-1])]["errors"][2] / 2),     # half the eclipse's length
       (re.compile(r"^orbit\.(period|t_periastron|eccentricity|arg_periastron|inclination|deep|shallow)\[0\]$"), lambda s: s[-1][1]),
       (re.compile(r"^orbit\.apart\[\d\]\[0\]$"), lambda s: s[-1][1]),
       (re.compile(r"\.phase$"), lambda s: (s[-1]["eclipses"][0]["errors"][0] ** 2 + s[-1]["eclipses"][1]["errors"][0] ** 2) ** 0.5 / s[-1]["eclipses"][0]["period"])]
SHARE = 0.05        # a number given with an error may move by a twentieth of it on another computer
SPREAD = 0.05       # an error, or any other number worked out from fits to measurements drawn at random, by 1 part in 20 of itself
# The giant's shallow eclipse rests on one eclipse, 2018's, with its nights drawn at random: some draws fit it in another of several shapes,
# which differ from computer to computer (its whole's spread 1.315 days on Windows, 1.451 on Linux, 22 December 2026). Its spreads by 1 in 5.
# The same holds for its time's error, timed alone with those shapes (events[3], the shallow eclipse after the three deep ones: 0.594 days here, 0.627 on Linux).
ONE_ECLIPSE = re.compile(r"^stars\[0\]\.(eclipses\[1\]\.errors\[\d\]|events\[3\]\[3\])$")      # stars[0] is GIANT, in STARS' order
SPREAD_ONE = 0.2
# 519576350012736640 has no measurement in either eclipse's bottom, so its fits sit in a shallow valley with two near-equal floors, and which a
# computer reaches goes by its processor: GitHub's Ubuntu and Windows machines each gave 2457015.83325 for its first eclipse on one run, this PC
# .83359 under Windows and Linux (22 December 2026). Its numbers moved 0.094 of their errors at most, its spreads 7.5%. Each by a fifth.
SHELF = re.compile(r"^stars\[1\]\.")                                     # stars[1] is SIX, 519576350012736640, in STARS' order
SHARE_SHELF = 0.2


def numbers_of(o, at="", stack=()):
    """(place, value, the error it is given with or None) of each number in results.json, and of each word."""
    if isinstance(o, dict):
        for k, v in o.items():
            yield from numbers_of(v, f"{at}.{k}" if at else k, (*stack, o))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from numbers_of(v, f"{at}[{i}]", (*stack, o))
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        yield at, o, next((f(stack) for pattern, f in OWN if pattern.search(at)), None)
    else:
        yield at, o, None                                       # a word, true or false, or nothing


def differences(was, now, limits=True):
    """[{place, was, now, error, moved (in its errors), allowed, within}] for each number that is not the same, against what another computer may
    move it by when `limits`: a number given with an error SHARE of it; a count (an integer) not at all, since the measurements are the same and so is
    every random draw's seed; an error or other spread of fits SPREAD of itself; any other number to same(). A list or a dict that differs in shape is
    one entry, never within, and so is a word that differs."""
    out = []
    flat_was, flat_now = {k: (v, e) for k, v, e in numbers_of(was)}, {k: (v, e) for k, v, e in numbers_of(now)}
    for k in sorted(set(flat_was) | set(flat_now)):
        if k not in flat_was or k not in flat_now:
            out.append({"place": k, "was": flat_was.get(k, (None,))[0], "now": flat_now.get(k, (None,))[0], "within": False})
            continue
        (a, error), (b, _) = flat_was[k], flat_now[k]
        if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (a, b)):
            if a != b:
                out.append({"place": k, "was": a, "now": b, "within": False})
            continue
        if isinstance(a, int) and isinstance(b, int):
            allowed = 0
        elif error:
            allowed = (SHARE_SHELF if SHELF.search(k) else SHARE) * abs(error)
        elif ONE_ECLIPSE.search(k) or (SHELF.search(k) and SPREADS.search(k)):
            allowed = SPREAD_ONE * abs(a)
        elif SPREADS.search(k):
            allowed = SPREAD * abs(a)
        else:
            allowed = min(1e-6, 1e-3 * abs(a))
        if same(a, b) and abs(a - b) <= allowed:                 # a twentieth of a small error is held even where same() lets it by
            continue
        row = {"place": k, "was": a, "now": b, "error": error, "moved": abs(a - b) / abs(error) if error else None}
        if limits:
            row |= {"allowed": allowed, "within": abs(a - b) <= allowed}
        out.append(row)
    return out


SPREADS = re.compile(r"errors\[\d\]$|_error$|error_minutes$|\.cov\[|\.next\[\d+\]\[1\]$|\.events\[\d+\]\[3\]$|\.nights\[\d+\]\[4\]$|as_predicted$|\.together$|\.apart\[\d\]\[1\]$|\.(deep|shallow|period|t_periastron|eccentricity|arg_periastron|inclination)\[1\]$")


def limits():
    """What check --elsewhere allows, in words, from the rules differences() uses."""
    def part(x):
        return {0.05: "a twentieth", 0.2: "a fifth", 0.25: "a quarter"}.get(x, f"{x:g}")
    return (f"counts exactly; a number given with an error to {part(SHARE)} of that error ({part(SHARE_SHELF)} for 519576350012736640, whose measurements "
            f"miss the bottom of both eclipses, so its fits have two near-equal floors); errors and other spreads of fits to {part(SPREAD)} of themselves "
            f"({part(SPREAD_ONE)} for the giant's shallow eclipse, which rests on one eclipse, and for 519576350012736640); and any other number to a millionth "
            f"or to 1 part in 1,000, whichever is less")


def near(a, b):
    """Whether numbers worked out on another computer agree with the published ones within what differences() allows, and their words the same."""
    return all(d["within"] for d in differences(a, b))


def check(folder, elsewhere=False, out=None):
    whole(folder)
    got = json.loads(json.dumps(numbers(folder)))
    results = json.loads((folder / "results.json").read_text(encoding="utf-8"))
    compared(results, got, elsewhere, out)


def whole(folder):
    """Refuses a package that is not as made: a file missing, changed or not listed in SHA256SUMS.txt; a source zip not of the commit results.json
    names; tables that are not results.json's; or (made from an earlier version's files) those files not the ones it records."""
    import tempfile
    import zipfile
    kept = dict(reversed(line.split("  ")) for line in (folder / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines())
    now = sums(folder)
    if kept != now:
        raise SystemExit(f"the files are not those of SHA256SUMS.txt: missing {sorted(set(kept) - set(now))}, not listed {sorted(set(now) - set(kept))}, "
                         f"changed {sorted(n for n in kept if n in now and kept[n] != now[n])}")
    results = json.loads((folder / "results.json").read_text(encoding="utf-8"))
    source = f"SignalSearchYoke-source-{results['commit'][:7]}"
    zips = sorted(n for n in now if n.startswith("SignalSearchYoke-source-"))
    if zips != [f"{source}.zip"]:
        raise SystemExit(f"the source zip is not the one of commit {results['commit']}: {zips}")
    with zipfile.ZipFile(folder / zips[0]) as z:
        if {n.split("/")[0] for n in z.namelist()} != {source}:
            raise SystemExit(f"{zips[0]} does not unpack to {source}/")
    for name, h in results.get("frozen_sha256", {}).items():
        if now.get(name) != h:
            raise SystemExit(f"{name} is not the earlier version's file that results.json records")
    with tempfile.TemporaryDirectory() as there:
        tables(folder, results["stars"], Path(there))
        for f in sorted(Path(there).iterdir()):
            if f.read_bytes() != (folder / f.name).read_bytes():
                raise SystemExit(f"{f.name} is not results.json's numbers")


def compared(results, got, elsewhere=False, out=None):
    """Says whether the numbers worked out again are those of results.json: the same, or with `elsewhere` within what another computer may move
    them (differences()); `out` gets every number that is not the same, as JSON."""
    results = {k: results[k] for k in got}
    found = differences(results, got)
    if out:
        Path(out).write_text(json.dumps(found, indent=1), encoding="utf-8")
    outside = [d for d in found if not d["within"]]
    for d in outside[:40]:
        print(f"{d['place']}: published {d['was']!r}, worked out {d['now']!r}" + (f", {d['moved']:.3f} of its error" if d.get("moved") is not None else ""))
    if elsewhere:
        if outside:
            raise SystemExit(f"{len(outside)} of the numbers worked out again differ from results.json by more than another computer may move them")
        print(f"checksums right, and every number came out within what another computer may move it ({len(found)} not the same)")
    elif found:
        raise SystemExit(f"{len(found)} of the numbers worked out again are not those of results.json")
    else:
        print("checksums right, and every number came out the same")


def kept_from(old, new):
    """Whether a new version keeps every table of an old one: each data file the same byte for byte, and results.json the same but for the commit and
    what is new (TESS)."""
    def bare(o):
        return {k: bare(v) for k, v in o.items() if k not in ("tess", "commit")} if isinstance(o, dict) else [bare(x) for x in o] if isinstance(o, list) else o
    changed = [f.name for f in sorted(old.iterdir()) if f.suffix in (".csv", ".json") and f.name != "results.json" and f.read_bytes() != (new / f.name).read_bytes()]
    if bare(json.loads((old / "results.json").read_text(encoding="utf-8"))) != bare(json.loads((new / "results.json").read_text(encoding="utf-8"))):
        changed.append("results.json")
    print(f"changed from {old}: {', '.join(changed)}" if changed else f"every table of {old} is the same in {new}")
    return not changed


def make():
    import report_publish
    if subprocess.run(["git", "status", "--porcelain", "--", "tools", "docs/environments"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip():
        raise SystemExit("commit tools/ first: the report names the commit it was made with, a draft too")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()[:12]
    shutil.rmtree(FOLDER, ignore_errors=True)
    FOLDER.mkdir(parents=True)
    raw = freeze_from(Path(sys.argv[sys.argv.index("--from") + 1]), FOLDER) if "--from" in sys.argv else freeze(FOLDER)
    frozen = {"frozen_sha256": {n: h for n, h in sums(FOLDER).items() if n in FROZEN or n.startswith("hlsp_qlp_")}} if "--from" in sys.argv else {}
    got = json.loads(json.dumps({"commit": commit, "asassn_files_sha256": raw, **frozen, **numbers(FOLDER)}))
    (FOLDER / "results.json").write_text(json.dumps(got, indent=1), encoding="utf-8", newline="\n")
    shutil.copy2(ENVIRONMENT, FOLDER / "environment.txt")
    (FOLDER / "LICENCES.txt").write_text(LICENCES, encoding="utf-8", newline="\n")
    figures(FOLDER, got["stars"])
    tables(FOLDER, got["stars"])
    body = text(FOLDER, got["stars"], got["orbit"], commit)
    pdf = f"report-v{VERSION}.pdf"
    doi = sys.argv[sys.argv.index("--doi") + 1] if "--doi" in sys.argv else None
    line = [f'doi = "{doi}"'] if doi else []
    summary = "Periods and both eclipses of four eclipsing binaries from Gaia DR4 and ASAS-SN, one a giant eclipsed every 4.3 years, next in March 2027."
    head = ["+++", f'title = "{TITLE}"', f'summary = "{summary}"', f'version = "{VERSION}"', f"date = {date.today()}", f'commit = "{commit}"', f'pdf = "{pdf}"', *line, f"based_on = {json.dumps(SOURCES)}", "",
            *(x for v, when, note, was in BEFORE for x in ("[[revisions]]", f'version = "{v}"', f"date = {when}", f'note = "{note}"', f'pdf = "report-v{v}.pdf"', f'doi = "{was}"', "")),
            "[[revisions]]", f'version = "{VERSION}"', f"date = {date.today()}", f'note = "{NOTE}"', f'pdf = "{pdf}"', *line, "+++", ""]
    (FOLDER / "report.md").write_text("\n".join(head) + body, encoding="utf-8", newline="\n")
    report_publish.TITLE, plain = TITLE, re.sub(r"<(https?://[^>]+)>", r"\1", body)           # the PDF carries no links
    report_publish.pdf(f"# {TITLE}\n\nRyan Clinton, independent researcher. Version {VERSION}, {day((date.today() - date(1858, 11, 17)).days, True)}.{f' doi:{doi}.' if doi else ''}\n\n{plain}", sorted(FOLDER.glob("*.png")), FOLDER / pdf)
    for old in FOLDER.glob("SignalSearchYoke-source-*.zip"):
        old.unlink()
    subprocess.run(["git", "archive", "--format=zip", f"--prefix=SignalSearchYoke-source-{commit[:7]}/", "-o", str(FOLDER / f"SignalSearchYoke-source-{commit[:7]}.zip"), commit],
                   cwd=ROOT, check=True)                         # the code at the commit, so the checksums cover the package as it is deposited
    (FOLDER / "SHA256SUMS.txt").write_text("".join(f"{h}  {n}\n" for n, h in sums(FOLDER).items()), encoding="utf-8", newline="\n")
    print(FOLDER)


def text(folder, stars, gaia, commit):
    from scipy.stats import chi2
    draft = "--draft" in sys.argv
    big, six, three, five = stars
    deep, shallow = big["eclipses"]
    soon, later = shallow["next"][0], deep["next"][0]
    events = [pm(at + 2400000.5, e, 2).replace(",", "") for k, _, at, e in big["events"] if k == "deep"]
    chance = chi2.sf(gaia["together"], 3)
    period, first, other = gaia["apart"]
    test = big["test"]
    faded = max(test["nights"], key=lambda n: n[1])
    half = {s["star"]: next(p for p in s["periods"] if p[0] == "Half of it") for s in stars}
    rows, history = [], {SIX: "ASAS-SN's list, as ASASSN-V J013719.92+673209.6: a rotating star, uncertain, no period. One unconfirmed fade in Juenemann 2026. Kostov and others 2025: may eclipse, unchecked",
                         THREE: "Gaia DR4: eclipsing, 64.40 days. Kostov and others 2025: may eclipse, unchecked",
                         FIVE: "Gaia DR4: eclipsing, no period. ATLAS: \"dubious\", 61.5 days. IJspeert and others 2024: candidate, no period in VizieR's part of it"}
    seen_tess = []
    for s in (six, three, five):
        for name, e, a in zip(("at phase 0", "second"), s["tess"], s["eclipses"]):
            if e:
                seen_tess.append(f"| {s['star']} | {TIC[s['star']]} | {name} | {e['eclipses']} | {pm(e['period'], e['period_error'], 6)} | {pm(a['period'], a['period_error'], 6)} | "
                                 f"{a['period_error'] / e['period_error']:.0f} | {pm(e['from_asassn_minutes'], e['error_minutes'], 0)} | {pm(e['depth'], e['depth_error'], 3)} |")
            else:
                seen_tess.append(f"| {s['star']} | {TIC[s['star']]} | {name} | too few to time | | {pm(a['period'], a['period_error'], 6)} | | | |")
    pairs = [(e, a) for s in (six, three, five) for e, a in zip(s["tess"], s["eclipses"]) if e]
    apart = max(abs(e["period"] - a["period"]) / np.hypot(e["period_error"], a["period_error"]) for e, a in pairs)
    late = max(abs(e["from_asassn_minutes"]) / e["error_minutes"] for e, a in pairs)
    single = [x["minutes"] / x["error_minutes"] for e, a in pairs for x in e["each"]]
    far = max(np.abs(single))
    within2 = sum(abs(x) < 2 for x in single)
    t6 = six["tess"]
    deeper = "the one at phase 0" if t6[0]["depth"] > t6[1]["depth"] else "the second"
    by_sector = {}
    for k, e in enumerate(t6):
        for x in e["each"]:
            by_sector.setdefault(x["sector"], ([], []))[k].append(x["depth"])
    both_seen = {s: (np.median(a), np.median(b)) for s, (a, b) in by_sector.items() if a and b}
    agree = sum((a > b) == (deeper != "the second") for a, b in both_seen.values())
    for s in (six, three, five):
        a, b = s["eclipses"]
        rows.append(f"| {s['star']} | {s['g']:.1f} | {pm(a['period'], a['period_error'], 5)} | {pm(a['hjd'], a['errors'][0], 3).replace(',', '')} | {depth(a)} | "
                    f"{depth(b)} at phase {s['phase']:.3f} | {history[s['star']]} |")
    tried = [f"| {s['star']} | {name} | {p:,.2f} | {caught} of {all_} | {normal} |" for s in stars for name, p, caught, all_, normal in s["periods"]]
    missed = [1 - caught / all_ for s in stars for name, _, caught, all_, _ in s["periods"] if name == "Twice it"]
    shifts = [abs(s["phase"] - 0.5) * s["eclipses"][0]["period"] for s in (six, three, five)]
    used = [f"| {s['star']} | {s['asassn_measurements']:,} | {s['measurements']:,} | {s['nights']:,} | {day(s['from'], True)} to {day(s['to'], True)} |" for s in stars]
    cover = [f"| {name} | {pm(at + 2400000.5, e, 2).replace(',', '')} | {a} | {b} | {c} | {d} | {f} |" for name, at, e, a, b, c, d, f in stages(big, light(folder, GIANT))]
    seen, seen6 = min(big["seen"], key=lambda x: abs(x[0])), min(six["seen"], key=lambda x: abs(x[0]))
    blend = max(1 - s["own_light"] for s in stars)
    ra, dec = big["j2000"]
    hours, minutes = int(ra / 15), int(ra * 4 % 60)
    degrees, arc = int(dec), int(dec * 60 % 60)
    place = f"RA {hours}h {minutes:02d}m {ra * 240 % 60:.1f}s, Dec +{degrees}° {arc:02d}′ {dec * 3600 % 60:.0f}″ (J2000)"
    return f"""{"**DRAFT of version 1.2, not published or deposited: it awaits review. The published version is 1.1.**" + chr(10) + chr(10) if draft else ""}## Summary

**A giant star eclipsed every {pm(deep['period'], deep['period_error'], 1)} days, about 4.3 years.** Gaia DR4 {GIANT} (TYC 3625-1772-1) fades by {depth(deep)} mag for
{deep['whole']:.0f} days, and between those eclipses by {depth(shallow)} mag for {shallow['whole']:.0f} days. Three deep eclipses were observed, in October 2017, January 2022 and April 2026. Gaia measured an
edge-on orbit of nearly the same period in another way, though the two differ by more than their errors.

**Its next eclipse is in March 2027:** the shallow one, from about {day(soon[0] - shallow['whole'] / 2)} to {day(soon[0] + shallow['whole'] / 2)}, its middle on {day(soon[0], True)}, give or take {24 * soon[1]:.0f} hours. No complete cover of either eclipse was found.

**Three shorter eclipsing pairs,** with periods of {three['eclipses'][0]['period']:.2f}, {six['eclipses'][0]['period']:.2f} and {five['eclipses'][0]['period']:.2f} days and both eclipses of each measured. All four stars' changes in light are
consistent with eclipsing binary systems. None of the four is in VSX, the American Association of Variable Star Observers' index of variable stars, as of 19 December 2026, but each was partly known from elsewhere.

This report has not been peer reviewed.

## What was known, and what is added

| Gaia DR4 | Known before | Added here |
|---|---|---|
| {GIANT} | Its orbit (Gaia DR4), and a companion showing in its velocities (Gaia DR3). One fade, unconfirmed (Juenemann 2026, first released 17 December 2026) | That it eclipses, and repeats; the eclipses' period; the second eclipse; a comparison with Gaia's orbit; the dates to come |
| {SIX} | Variable, as a possible rotating star (ASAS-SN). One fade, unconfirmed (Juenemann 2026). Picked out as one that may eclipse by a program searching TESS, unchecked and with no period (Kostov and others 2025) | Its period and both eclipses, which show that it eclipses |
| {THREE} | Eclipsing, with a period of 64.40 days (Gaia DR4). Picked out by the same program, unchecked (Kostov and others 2025) | A corrected period; both eclipses |
| {FIVE} | Eclipsing, with no period (Gaia DR4); "dubious" (ATLAS); an eclipsing candidate, with no period in the part of the catalogue VizieR holds (IJspeert and others 2024) | Its period; both eclipses |

"Added" means as far as the searches listed under Limits could tell. The measurements are Gaia's and ASAS-SN's, and TESS's in the section on its light.

## Method

**Choosing the stars.** Gaia DR4 has light curves of 20 measurements or more for 2,368,401 stars north of declination -5 degrees with median G from 10.5 to 14. A star was kept if its greatest fading, in all three of Gaia's bands, was as rare as 1 in 10,000 among stars of like
brightness, colour and crowding: 202 stars. Of those, 46 looked single in Gaia's images and were not in VSX. These four were picked from the 46 by eye, for sound periods and interest. They are not a complete sample of anything. Gaia's light chose the
stars and gave first guesses, but was not used in the timing.

**The measurements.** All are from ASAS-SN. Those with a quality flag, or an error over {100 * ERROR:.0f}%, were left out, as was any camera, field and filter with fewer than {LEAST}. Each camera, field and filter was set on its own median.

| Gaia DR4 | ASAS-SN measurements | Used | Nights | From and to |
|---|---|---|---|---|
{chr(10).join(used)}

**The fit.** One shape, straight in and out with a flat floor no longer than the whole, was fitted to all of a star's eclipses. Errors come from fitting again to whole eclipses drawn at random with repeats. Where no measurement falls in an eclipse's bottom, a flat floor and a pointed one fit as well, and a fit can stop anywhere between them; so the floor's share of the eclipse is stepped from 0 to 98 per cent, the rest fitted again at each step by the same robust misfit, and the depth is given as the range of depths whose misfit is within one unit of the measurements' own scatter of the best (the profile's rule of 1 in chi-square, with the scatter taken from the fit, since ASAS-SN's stated errors are too small), where that is wider than its error. The range is the depths the measurements hardly tell apart, not a confidence interval. Each error comes from the random draws, every one of them fitted the same way as the fit itself.

**The giant is treated apart,** since it has had few eclipses. One counts as seen only if its nights' medians were down by at least half the depth, and by 3 times the usual scatter, on three nights or more. Each is then timed by itself, and the period and its error come from
those times. Times are BJD (TDB) in the fits and tables, and UTC as seen from Earth in the predictions.

## The giant: {GIANT}

![The giant's brightness over its whole orbit, and its two eclipses]({GIANT}.png)

The three deep eclipses' middles, each timed by itself, were at BJD {events[0]}, {events[1]} and {events[2]}.

![Each of the giant's eclipses by itself, with ASAS-SN's own errors, and the shallow one due in 2022](giant-eclipses-one-by-one.png)

| Eclipse | Middle, BJD | Nights before | On the way down | At the floor | On the way up | After |
|---|---|---|---|---|---|---|
{chr(10).join(cover)}

The columns count nights with a measurement within 16 days of the middle. No deep eclipse has good cover of its way back up, and that of 2022 has none, so its time rests on the way down and the floor.

**The shallow eclipse's return in 2022, as a check.** This was done after the fact, with the 2022 nights kept out. The eclipse's shape and time come from 2018 alone, and its period from the deep eclipses, since two stars on one orbit repeat both at the same rate. That puts one at {day(shallow['bjd'] - 2400000.5 + shallow['period'], True)}. ASAS-SN has {len(test['nights'])} nights
within {REACH} days of it, none used in the prediction. On the only one due well inside the eclipse, {day(faded[0], True)}, the star was down by {faded[1]:.3f} mag, where {pm(faded[3], faded[4], 3)} was predicted. Over all {len(test['nights'])} nights the squared misfit, in standard errors, is
{test['as_predicted']:.0f} for the prediction and {test['no_eclipse']:.0f} for no eclipse. This rests mostly on one night, so it supports the prediction without proving it. March 2027 is the full test.

**None of the shorter periods tried fits.** If the true period were {deep['period']:.0f} days divided by a whole number, up to {big['shorter'][-1][0]}, deep eclipses would have fallen between those seen. For every one of those, at least one such window had three nights or more due well inside it, and no fading.

**Gaia's orbit is close, but does not match within the errors.** From the star's movement and velocity Gaia finds {pm(*gaia['period'], 0)} days, eccentricity {gaia['eccentricity'][0]:.2f}, seen at {pm(*gaia['inclination'], 1)} degrees, where 90 is edge-on. An eclipse is what such an orbit should give. But its
period is {pm(*period, 0)} days longer than the eclipses', and it has the stars cross {pm(*first, 1)} days after the deep eclipse and {pm(-other[0], other[1], 1)} days before the shallow one. With the shape fitted here, errors taken as normal,
and the correlations Gaia gives for its own, the nominal probability of the three together differing by this much by chance is about {chance:.5f}. Errors that neither side has allowed for would make it less remarkable. The cause is not known. Gaia's measurements cover only about one and a quarter turns, so its orbit may be less certain than stated. The eclipses' period rests on fewer assumptions.

**Gaia's own light agrees.** The one fade in Juenemann's catalogue, on {day(SEEN[GIANT] + GAIA_DAY, True)}, fell {abs(seen[0]):.1f} days {'before' if seen[0] < 0 else 'after'} the middle of a deep eclipse that lasts {seen[1]:.1f} days each way.

## The three shorter pairs

| Gaia DR4 | G | Period, days | Eclipse at phase 0, HJD (UTC) | Depth, mag | Second eclipse, mag | Known before |
|---|---|---|---|---|---|---|
{chr(10).join(rows)}

![Brightness of {SIX} over its whole orbit, and its two eclipses]({SIX}.png)

![Brightness of {THREE} over its whole orbit, and its two eclipses]({THREE}.png)

![Brightness of {FIVE} over its whole orbit, and its two eclipses]({FIVE}.png)

None of the second eclipses is half way round: they are {min(shifts):.1f} to {max(shifts):.1f} days from it. In a circular orbit of these periods only the light's travel time would shift them, by minutes, so the orbits are not circles. Which eclipse of {SIX} is the deeper ASAS-SN does not settle; TESS does, below. Phase 0 is the better covered one in ASAS-SN. The fade of it in Juenemann's
catalogue fell {abs(seen6[0]) * 24:.1f} hours {'before' if seen6[0] < 0 else 'after'} the middle of one of these eclipses, which last {seen6[1] * 24:.1f} hours each way.

## TESS's own light

TESS's light of the three shorter pairs, from MIT's Quick-Look Pipeline, was not used in the fits above. Each kind of eclipse was timed in it by itself, starting from ASAS-SN's period and time, by
the method of `tools/gaia_tess_times.py`: all of a kind's eclipses fitted together, each used only where it shows by itself, 5 errors deep. The middle is compared with ASAS-SN's at the same eclipse,
the error being both together. Depths are in TESS's red light, and include any neighbour's light within its 21-arcsecond pixels, so they need not match ASAS-SN's.

| Gaia DR4 | TIC | Eclipse | Eclipses in TESS | Period in TESS, days | Period from ASAS-SN, days | ASAS-SN's error over TESS's | TESS minus ASAS-SN at the fitted middle, minutes | Depth in TESS, mag |
|---|---|---|---|---|---|---|---|---|
{chr(10).join(seen_tess)}

The six fitted middles agree with ASAS-SN's ephemerides within {late:.1f} nominal combined errors. Each of the {len(single)} timed eclipses was also compared by itself with
ASAS-SN's ephemeris: {within2} are within 2 nominal combined errors of it, and the furthest is {far:.1f} away. The errors are combined as if independent, though ASAS-SN's epoch and period errors may be correlated. TESS's periods agree with ASAS-SN's within
{apart:.1f} errors, and their errors are {min(a['period_error'] / e['period_error'] for e, a in pairs):.1f} to {max(a['period_error'] / e['period_error'] for e, a in pairs):.1f} times smaller (the table). The depth's error is from the
scatter of the eclipses timed. In TESS's red light the deeper eclipse of {SIX} is {deeper}: {pm(max(t6, key=lambda e: e['depth'])['depth'], max(t6, key=lambda e: e['depth'])['depth_error'], 3)} mag against {pm(min(t6, key=lambda e: e['depth'])['depth'], min(t6, key=lambda e: e['depth'])['depth_error'], 3)},
and so in {agree} of the {len(both_seen)} sectors that saw both kinds. That is in TESS's band; ASAS-SN's green light alone did not settle it.

## Are these the right periods?

**A blind search finds them.** A search of ASAS-SN's light for the box-shaped dip that fits best at any period from 2 to 100 days, given no first guess, returned {six['blind']:.3f}, {three['blind']:.3f} and {five['blind']:.3f} days for the three shorter pairs, in the order of the table above.

**Other periods do worse.** For each period the light was folded, and two eclipses of the measured lengths were put wherever they caught the most faded measurements (nights, for the giant).

| Gaia DR4 | Period tried | Days | Faded ones caught | Normal ones in the same places |
|---|---|---|---|---|
{chr(10).join(tried)}

The published periods miss most of the fading. Half of each period catches as much, but has the star at its usual brightness in many of the same places ({half[GIANT][4]}, {half[SIX][4]}, {half[THREE][4]} and {half[FIVE][4]} times), where it should have been eclipsed. Twice each period misses
{100 * min(missed):.0f} to {100 * max(missed):.0f}% of the fading.

## Limits

- **Whether these results are new is not proven.** Checked on 19 and 20 December 2026: VSX, VizieR's lists of variable, eclipsing and binary stars at each position, Zenodo, arXiv, the text of the closest papers found, and
  two searches of TESS by program (Kostov and others 2025; IJspeert and others 2024), which version 1.0 missed and which had picked out three of the stars first. SIMBAD, down on 19 December, has an entry for the giant only. A paper
  that names these stars another way could have been missed.
- **The errors depend on the simple shape fitted.** Real eclipses have rounded edges, and no physical model of the stars was used.
- **Depths are not corrected for neighbours.** By Gaia's G magnitudes, other stars within 16 arcseconds give about {100 * blend:.0f}% of the light or less. That is an estimate: ASAS-SN's aperture and filters differ.
- **ASAS-SN's two filters, V and g, are fitted together.** Depths in the two may differ a little.
- **No masses or sizes are given.** That would need the companions' velocities, and none were found published.
- **All the measurements are from surveys** (Gaia, ASAS-SN and TESS). The author's telescope has measured the giant once, outside eclipse, since 20 December 2026; that measurement is not used here. ASAS-SN has a few measurements a night at most, so the eclipses' shapes are rough.

## For observers

The giant is at {place}, magnitude {big['usual']['g']:.1f} in g and {big['usual']['V']:.1f} in V. One careful measurement a night from late February to the end of March 2027, always through the same
filter, would show whether the eclipse comes when predicted, and give its shape. At {shallow['depth']:.1f} mag it needs nights that agree with each other to 1 or 2 per cent, so a few nights well before the eclipse are worth having. The next deep eclipse is centred on {day(later[0], True)}, give or take {24 * later[1]:.0f} hours.
The dates of all four to the end of 2029, and the giant's in 2030, are in `predicted.csv`.

## Data and code

{'This is a draft: nothing of it is deposited, and the record below is what a deposit would hold.' if draft else 'The record on Zenodo holds:'}

- `measurements.csv`: every ASAS-SN measurement used in the fits, as magnitudes from the star's usual. `gaia.json`: the rows of Gaia DR4 used.
- `results.json`: every number in this report. `eclipses.csv`, `giant_eclipses_timed_alone.csv` and `predicted.csv`: the same as tables; `eclipses.csv`'s `depth_min_mag` and `depth_max_mag` are the range of depths the measurements hardly tell apart, not a confidence interval.
- `hlsp_qlp_tess_ffi_*.fits`: MIT's light curves from TESS of the three shorter pairs, as MAST serves them, the latest version of each sector.
- `earlier_catalogues.tsv`: the rows of Kostov and others' and IJspeert and others' catalogues for those three, as VizieR gives them.
- `environment.txt`: the software's versions. `SHA256SUMS.txt`: a checksum of each file. `LICENCES.txt`: whose each file is, and its terms.
- `SignalSearchYoke-source-COMMIT.zip`: the source code at the commit below, made by `git archive` with the package, so its checksum is listed too.

All of it was made in one run by `tools/eclipse_report.py` at commit {commit} of <https://github.com/Ryan-Clinton/SignalSearchYoke>. The same script's `check` works every number out again from the files alone, and on the computer it was made on every number comes out the same. On another, the fits made again to eclipses drawn at random can stop at other points where several fit equally, so `check --elsewhere` holds each number to what that can move, by limits fixed before: {limits()}. `check` also refuses a package with a file missing, changed or not listed in `SHA256SUMS.txt`, a source zip not of the commit below, or tables that are not `results.json`'s. The stars were chosen with `tools/gaia_north.py`.

## How this was made

Most of the work, including the code, analysis and report, was undertaken by AI tools (Claude and ChatGPT) under my direction. I retain responsibility for the project's objectives, strategic direction, development
standards, quality assurance and publication decisions. I am not a professionally trained astrophysicist. The work has had extensive AI-assisted review but no formal peer review.

## References

- Gaia Collaboration, Gaia Data Release 4 (2026), and Data Release 3: Vallenari and others 2023, A&A 674, A1. This work has made use of data from the European Space Agency (ESA) mission Gaia, processed by the Gaia
  Data Processing and Analysis Consortium (DPAC).
- ASAS-SN: Shappee and others 2014, ApJ 788, 48; Kochanek and others 2017, PASP 129, 104502; Hart and others 2023, arXiv:2304.03791. Variable star list: Jayasinghe and others 2018 to 2021, VizieR II/366.
- Juenemann, F. 2026, Gaia DR4 dip candidate catalogue, release v1.0.1, doi:10.5281/zenodo.25384688.
- Heinze and others 2018, AJ 156, 241 (ATLAS variable stars).
- Kostov, V. B. and others 2025, ApJS 279, 50 (VizieR J/ApJS/279/50).
- IJspeert, L. W. and others 2024, A&A 691, A242.
- TESS: Ricker and others 2015, JATIS 1, 014003. Quick-Look Pipeline: Huang and others 2020, RNAAS 4, 204 and 206; Kunimoto and others 2021, RNAAS 5, 234; light curves doi:10.17909/t9-r086-e880. This paper includes data collected by the TESS mission, obtained from MAST.
- Watson and others 2006, the International Variable Star Index (VSX).
"""


if __name__ == "__main__":
    if sys.argv[1:2] == ["check"] and len(sys.argv) >= 3:
        check(Path(sys.argv[2]), "--elsewhere" in sys.argv, sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None)
    elif sys.argv[1:2] == ["compare"] and len(sys.argv) >= 4:
        # compare PUBLISHED.json WORKED.json [--elsewhere] [--out FILE]: as check, of numbers worked out already (`worked`)
        compared(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")), "--elsewhere" in sys.argv,
                 sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else None)
    elif sys.argv[1:2] == ["changes"] and len(sys.argv) == 5:
        # changes OLD.json NEW.json OUT: every number of a new version not the same as the old's, with how far it moved in its errors
        old, new = (json.loads(Path(x).read_text(encoding="utf-8")) for x in sys.argv[2:4])
        Path(sys.argv[4]).write_text(json.dumps(differences({k: old[k] for k in ("stars", "orbit")}, {k: new[k] for k in ("stars", "orbit")}, limits=False), indent=1),
                                     encoding="utf-8")
    elif sys.argv[1:2] == ["against"] and len(sys.argv) == 4:
        sys.exit(not kept_from(Path(sys.argv[2]), Path(sys.argv[3])))
    elif sys.argv[1:2] == ["worked"] and len(sys.argv) == 4:
        Path(sys.argv[3]).write_text(json.dumps(numbers(Path(sys.argv[2]))), encoding="utf-8")
    elif sys.argv[1:2] == ["make"]:
        make()
    else:
        raise SystemExit(__doc__)
