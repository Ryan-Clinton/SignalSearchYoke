"""A note on 6109325588241559296, an F star whose light swung a quarter of a magnitude over six years, made whole from frozen measurements
(docs/publishing.md, "What is to be published next", order 2).

    python tools/fstar_note.py make [--doi DOI] [--draft]    publish/drafts/f-star-swing/: the note, its figure, PDF, data and checksums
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
VERSION = "1.0"
YEARS = (2020, 2026)                      # the fixed test's measure: the median of the first year's measurements less the second's


def frozen(folder):
    """Copies the star's and its neighbours' ASAS-SN files, and writes Gaia's rows, its epoch photometry and NEOWISE's visits."""
    import pyarrow as pa

    from gaia_curves import GAIA_MJD, blocks, bulk_folders
    from gaia_eclipse import measurements
    from gaia_ground import OUT, ask
    from gaia_f_star_infrared import DEC, RA, irsa
    control = json.loads((SOUTH / "f_star_control.json").read_text(encoding="utf-8"))
    for s in [STAR, *control["control"]]:
        measurements(int(s))                                           # the answer kept, brought up to date
        shutil.copy2(OUT / "ground" / f"{s}.csv", folder / f"asassn-{s}.csv")
    source = ask(f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, parallax_error, teff, logg, ruwe, phot_variable_best_class "
                 f"FROM gaiadr4.gaia_source WHERE source_id={STAR}")[0]
    near = ask(f"SELECT source_id, phot_g_mean_mag, DISTANCE(POINT(ra,dec),POINT({source['ra']},{source['dec']}))*3600 AS sep FROM gaiadr4.gaia_source "
               f"WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE({source['ra']},{source['dec']},{30 / 3600})) ORDER BY sep")
    (folder / "gaia.json").write_text(json.dumps({"source": source, "within_30_arcsec": near, "control_test": control}, indent=1), encoding="utf-8", newline="\n")
    cols = ("g_obs_time", "g_mag", "bp_mag", "rp_mag")
    got = pa.concat_tables(list(blocks(int(STAR), bulk_folders(), cols)))
    got = got.filter(pa.array(got["source_id"].to_numpy() == int(STAR)))
    r = [got[c].to_numpy(zero_copy_only=False).astype(float) for c in cols]
    rows(folder / "gaia_epochs.csv", ["obs_time_mjd_tcb", "g_mag", "bp_mag", "rp_mag"], zip(r[0] + GAIA_MJD, *r[1:]))
    w = irsa(f"SELECT mjd, w1mpro, w2mpro, qual_frame, cc_flags FROM neowiser_p1bs_psd WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{3 / 3600}))=1")
    w = [x for x in w if x["w1mpro"] and x["qual_frame"] and int(x["qual_frame"]) > 0 and x["cc_flags"].startswith("00")]
    rows(folder / "neowise.csv", ["mjd", "w1_mag", "w2_mag"], ((x["mjd"], x["w1mpro"], x["w2mpro"] or "nan") for x in w))
    a = irsa(f"SELECT w1mpro, w2mpro, w3mpro, w4mpro, w1snr, w2snr, w3snr, w4snr, cc_flags FROM allwise_p3as_psd "
             f"WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{RA},{DEC},{3 / 3600}))=1")
    (folder / "allwise.json").write_text(json.dumps(a, indent=1), encoding="utf-8", newline="\n")
    shutil.copy2(SOUTH / "f_star_infrared.json", folder / "neowise_test.json")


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
    g = read(folder / "gaia_epochs.csv")
    gy = year(g[0])
    bands = {}
    for name, m in zip(("G", "BP", "RP"), g[1:]):
        ok = np.isfinite(m)
        bands[name] = {str(int(y)): [float(np.median(m[ok & (gy == y)]) - float(np.median(m[ok]))), int((ok & (gy == y)).sum())] for y in sorted(set(gy[ok]))}
    ok = np.isfinite(g[1]) & np.isfinite(g[2]) & np.isfinite(g[3])
    slope = float(np.polyfit(g[1][ok] - np.median(g[1][ok]), (g[2] - g[3])[ok], 1)[0])
    per_g = [float(np.polyfit(g[1][ok] - np.median(g[1][ok]), m[ok] - np.median(m[ok]), 1)[0]) for m in (g[2], g[3])]
    steady = max(abs(v[0]) for band in bands.values() for y, v in band.items() if int(y) <= 2018)
    w = read(folder / "neowise.csv")
    order = np.argsort(w[0])
    wt, w1 = w[0][order], w[1][order]
    visits = [[float(np.median(wt[v])), float(np.median(w1[v])), int(len(v))] for v in np.split(np.arange(len(wt)), np.flatnonzero(np.diff(wt) > 30) + 1) if len(v)]
    return {"star": STAR, "swing": own, "control": control, "alike": len(alike), "used": len(used), "verdict": verdict, "cameras": cameras,
            "gaia_bands": bands, "colour_per_mag": slope, "bp_rp_per_g": per_g, "steady_to_2018": steady,
            "allwise": json.loads((folder / "allwise.json").read_text(encoding="utf-8")), "neowise_visits": visits, "neowise_test": json.loads((folder / "neowise_test.json").read_text(encoding="utf-8"))}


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
    it = got["neowise_test"]
    return f"""{"**DRAFT, not published: it awaits review.**" + chr(10) + chr(10) if draft else ""}## Summary

Gaia DR4 {STAR} (G {float(s['phot_g_mean_mag']):.2f}, BP−RP {float(s['bp_rp']):.2f}; about {float(s['teff']):,.0f} K and log g {float(s['logg']):.1f} by Gaia DR4, so an F star;
parallax {float(s['parallax']):.3f} ± {float(s['parallax_error']):.3f} mas) dimmed and brightened by about a quarter of a magnitude over six years. In each of
ASAS-SN's {len(g)} g-band cameras it was {min(first):.2f} to {max(first):.2f} mag below its usual in {YEARS[0]} and {-max(last):.2f} to {-min(last):.2f} mag above it in {YEARS[1]}. Its 8
neighbours of like brightness and colour did not change so. The cause is not known. This note reports the behaviour and the tests made of it; it does not
say what the star is doing.

## The swing, and its neighbours

ASAS-SN's measurements, each camera, field and band on its own usual, the median of each year with 10 measurements or more:

| Camera | {" | ".join(sorted({y for v in g.values() for y in v}))} |
|---|{"---|" * len(sorted({y for v in g.values() for y in v}))}
{chr(10).join(f"| {c} | " + " | ".join(f"{v[y][0]:+.3f}" if y in v else "" for y in sorted({y for v in g.values() for y in v})) + " |" for c, v in g.items())}

Positive is fainter. The older V-band cameras ({", ".join(c for c in got['cameras'] if c.endswith('/V'))}) cover 2014 to 2018, when the star held steady.

**A test fixed before its neighbours were read** (`tools/gaia_f_star_control.py`, committed at c223074): up to 8 stars of Gaia DR4 within 10 arcminutes, G within
0.7 of the star's and BP−RP within 0.3, nearest first; the measure, the median of {YEARS[0]}'s measurements less {YEARS[1]}'s; the swing is the star's own if it is over
0.15 mag and no neighbour's is over half of it the same way. The star's is **{got['swing']:.3f} mag**; the neighbours' are {min(ctrl):+.3f} to {max(ctrl):+.3f}. Verdict: **{got['verdict']}**.

## Its colour, in Gaia

Gaia DR4's epoch photometry, each year's median against the star's whole median: within {got['steady_to_2018']:.3f} in every band from 2015 to 2018; in {late}, G {b['G'][late][0]:+.3f},
BP {b['BP'][late][0]:+.3f} and RP {b['RP'][late][0]:+.3f} ({b['G'][late][1]} visits). It fades more in blue: over all {sum(v[1] for v in b['G'].values())} visits, BP changes {got['bp_rp_per_g'][0]:.2f} and RP {got['bp_rp_per_g'][1]:.2f}
for each magnitude of G, BP {got['bp_rp_per_g'][0] / got['bp_rp_per_g'][1]:.2f} times as much as RP. Interstellar dust would make it {3.374 / 2.035:.2f} times
(Casagrande and VandenBerg 2018's coefficients, 3.374 and 2.035), grey dust 1; spots cooler than the star over more of its face would redden it too. The colour alone does
not choose between them.

## Its infrared, and what is near it

NEOWISE's W1 at the star, by visit: {got['neowise_visits'][0][1]:.2f} in {int(year(np.array([got['neowise_visits'][0][0]]))[0])} and {got['neowise_visits'][-1][1]:.2f} in
{int(year(np.array([got['neowise_visits'][-1][0]]))[0])}. A test fixed before its neighbours were read (`tools/gaia_f_star_infrared.py`) found the star's change of
{it['star']:.3f} mag between 2014 and 2019 to 2024 matched in part by {it['alike']} of {it['used']} sources of like brightness nearby: verdict {it['verdict']}, so much of it may be
NEOWISE's own drift. {allwise(got['allwise'])} Gaia DR4 has {len(near)} other sources within 30 arcseconds, the brightest G
{float(brightest['phot_g_mean_mag']):.1f}, {float(brightest['sep']):.0f} arcseconds away: too faint to move the star's light by this much unless its own changed many times over.

## Known before

The star is not in VSX. Maíz Apellániz and others (2023) flag it as variable in Gaia DR3's G, BP and RP from the scatter of its measurements. It is in no
other list of variable or binary stars searched at its place (VizieR's every table within 2 arcseconds, 22 December 2026). SIMBAD did not answer.

## What is not known

TESS has no light curve of it from MIT's quick-look pipeline, so a spin or spots on a scale of days is not tested. No spectrum is known. Whether it has a
companion close enough to be unresolved is not known ({f"Gaia DR4 gives its RUWE as {float(s['ruwe']):.2f}" if s['ruwe'] else "Gaia DR4 gives no RUWE for it"}). Each of these could favour or rule out dust, spots, or a
companion's light.

## Data and how it was made

The record holds this note, the ASAS-SN measurements of the star and its 8 neighbours as read (`asassn-*.csv`), Gaia's rows and epoch photometry, NEOWISE's
visits, `results.json` (every number here), the figure, `SHA256SUMS.txt` and the source at the commit below. All of it was made by `tools/fstar_note.py` at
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


def sums(folder):
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(folder.iterdir()) if f.is_file() and f.name != "SHA256SUMS.txt"}


def make():
    import report_publish
    if subprocess.run(["git", "status", "--porcelain", "--", "tools", "docs/environments"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip():
        raise SystemExit("commit tools/ first: the note names the commit it was made with")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()[:12]
    draft = "--draft" in sys.argv
    doi = sys.argv[sys.argv.index("--doi") + 1] if "--doi" in sys.argv else None
    shutil.rmtree(FOLDER, ignore_errors=True)
    FOLDER.mkdir(parents=True)
    frozen(FOLDER)
    got = json.loads(json.dumps({"commit": commit, **numbers(FOLDER)}))
    (FOLDER / "results.json").write_text(json.dumps(got, indent=1), encoding="utf-8", newline="\n")
    figure(FOLDER, got)
    got["gaia"] = json.loads((FOLDER / "gaia.json").read_text(encoding="utf-8"))
    body = text(got, commit, draft)
    pdf = f"note-v{VERSION}.pdf"
    summary = f"Gaia DR4 {STAR}, an F star, dimmed and brightened by about a quarter of a magnitude from 2019 to 2026 while its neighbours held steady; the cause is not known."
    head = ["+++", f'title = "{TITLE}"', f'summary = "{summary}"', f'version = "{VERSION}"', f"date = {date.today()}", f'commit = "{commit}"', f'pdf = "{pdf}"',
            *([f'doi = "{doi}"'] if doi else []), 'based_on = ["https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/", "https://irsa.ipac.caltech.edu/"]', "",
            "[[revisions]]", f'version = "{VERSION}"', f"date = {date.today()}", 'note = "First version."', f'pdf = "{pdf}"', *([f'doi = "{doi}"'] if doi else []), "+++", ""]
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
