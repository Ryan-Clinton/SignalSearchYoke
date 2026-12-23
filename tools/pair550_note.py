"""A note foretelling 370895959591587712's next eclipse: a pair eclipsed every 550 days, found in ASAS-SN, Gaia and ZTF (docs/publishing.md, queue item 7).

    python tools/pair550_note.py make [--doi DOI] [--draft]    publish/drafts/pair-550-days/: the note, its figure, PDF, data and checksums
    python tools/pair550_note.py check FOLDER                  every number worked out again from the folder's files

The measurements are those `gaia_rare.py next 370895959591587712 550` reads (ASAS-SN by the night, Gaia's G, ZTF), frozen in measurements.csv and
fades.csv; the fit and the dates are `gaia_rare.ahead`'s, as telescope-targets.md recorded them on 23 December 2026. The search of every period
and the chance test (`gaia_rare.py period`, with `--chance 250`) are quoted from that record, not worked again here. The shared parts (the fit,
the files' form, the checksums) are `forecast_note.py`'s.
"""
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import numpy as np

import forecast_note as fn

ROOT = fn.ROOT
FOLDER = ROOT / "publish" / "drafts" / "pair-550-days"
STAR, PERIOD, LONGEST, START = "370895959591587712", 550.0, 1.3, 61420.0
TITLE = "An eclipse every 550 days foretold for June 2027: Gaia DR4 370895959591587712"
VERSION = "1.0"
G, SUN_KM, AU_KM = 1.327e11, 6.957e5, 1.496e8          # the Sun's GM in km^3/s^2, its radius and the au in km


def frozen(folder):
    """Writes the measurements, the fades and Gaia's rows into the folder, as read now."""
    from gaia_ground import ask
    from gaia_rare import seen
    fades, deep, _, (t, off, error), surveys = seen(STAR, surveys=True)
    fn.rows(folder / "measurements.csv", ["bjd_tdb_minus_2400000.5", "mag_below_usual", "error_mag"], zip(t, off, error))
    (folder / "surveys.csv").write_text("survey\n" + "".join(f"{s}\n" for s in surveys), encoding="utf-8", newline="\n")   # each measurement's, in order
    fn.rows(folder / "fades.csv", ["bjd_tdb_minus_2400000.5", "mag_below_usual"], zip(fades, deep))
    source = ask(f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, parallax_error, teff, logg, ruwe FROM gaiadr4.gaia_source WHERE source_id={STAR}")[0]
    orbits = ask(f"SELECT solution_type, period FROM gaiadr4.nss_two_body_orbit WHERE source_id={STAR}")
    eclipsing = ask(f"SELECT frequency, global_ranking FROM gaiadr4.vari_eclipsing_binary WHERE source_id={STAR}")
    # Gaia DR3's variability summary row, as VizieR gave it on 22 December 2026 (gaia_known.py all): DR3 listed the star as variable, with no class
    known = json.loads((ROOT / "data" / "analysis" / "gaia_overlap" / "known.json").read_text(encoding="utf-8"))[STAR]["everywhere"]["tables"]["I/358/varisum"]
    (folder / "gaia.json").write_text(json.dumps({"source": source, "orbits": orbits, "eclipsing": eclipsing, "dr3_vari_summary": known}, indent=1),
                                      encoding="utf-8", newline="\n")


def numbers(folder):
    """Every number of the note, from the folder's files alone."""
    from gaia_eclipse import clock, from_earth
    from gaia_rare import ahead, eclipses, shape, verdicts
    t, off, error = fn.read(folder / "measurements.csv")
    surveys = np.array((folder / "surveys.csv").read_text(encoding="utf-8").split()[1:])
    fades, _ = fn.read(folder / "fades.csv")
    gaia = json.loads((folder / "gaia.json").read_text(encoding="utf-8"))
    ra, dec = float(gaia["source"]["ra"]), float(gaia["source"]["dec"])
    best, others, dates = ahead(t, off, error, fades, PERIOD, LONGEST, START)
    spread = others.std(0) * np.sqrt(len(others) - 1)
    names = ["middle", "period", "depth", "half_length", "flat_share", "other_middle", "other_depth", "other_half_length", "other_flat_share"]
    fit = {n: [float(x), float(e)] for n, x, e in zip(names, best, spread)}
    seen, shapes = [], eclipses(best)
    for w, at, v, n in verdicts(t, off, error, best):
        one = shapes[0 if w == "main" else 1]
        inside = np.abs(t - at) < one[3]
        due = inside & (shape(one, t) >= one[2] / 2)
        seen.append({"which": w, "bjd": float(at), "verdict": v, "inside": int(inside.sum()), "due_half_depth": int(n),
                     "faded": int((inside & (off >= np.maximum(0.15, 4 * error))).sum()),
                     "faded_in": sorted(set(surveys[inside & (off >= np.maximum(0.15, 4 * error))])),
                     "measured_in": sorted(set(surveys[inside])),
                     "against": int((due & (error < one[2] / 8) & (off < one[2] / 4)).sum())})
    ahead_ = []
    for x, e in dates:
        utc = float(from_earth(x, ra, dec)[0])
        ahead_.append({"bjd": float(x), "utc_mjd": utc, "utc": clock(utc), "error_h": float(24 * e),
                       "begins": clock(utc - best[3]), "ends": clock(utc + best[3])})
    # how long two Suns' worth of stars, each the Sun's size, would take to pass each other at this period: a check of the eclipse's length
    a_km = (G * 2 * (best[1] * 86400) ** 2 / (4 * np.pi ** 2)) ** (1 / 3)
    speed = 2 * np.pi * a_km / (best[1] * 86400)
    return {"star": STAR, "measurements": len(t), "by_survey": {s: int((surveys == s).sum()) for s in sorted(set(surveys))}, "nights_or_visits_faded": len(fades), "fit": fit,
            "period_without_each_eclipse": [float(x) for x in others[:, 1]], "eclipses": seen, "ahead": ahead_,
            "apart": float(((best[0] - best[5]) % best[1]) / best[1]), "gaia": gaia,
            "two_suns": {"separation_au": float(a_km / AU_KM), "speed_km_s": float(speed), "central_crossing_days": float(4 * SUN_KM / speed / 86400)}}


def figure(folder, got):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from gaia_rare import light
    t, off, error = fn.read(folder / "measurements.csv")
    p = np.array([v[0] for v in got["fit"].values()])
    fig, ax = plt.subplots(figsize=(6, 3.8))
    phase = (t - p[0] + p[1] / 2) % p[1] - p[1] / 2
    near = np.abs(phase) < 4
    ax.errorbar(phase[near], off[near], yerr=error[near], fmt="o", ms=3, color="#33658a", ecolor="#9db4c0", lw=0.8)
    x = np.linspace(-4, 4, 600)
    ax.plot(x, light(p, p[0] + x), color="#c8553d", lw=1.5)
    ax.set_title(f"The main eclipse, every {p[1]:.2f} days")
    ax.set_xlabel("days from the eclipse's middle")
    ax.set_ylabel("magnitudes below usual")
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(folder / "eclipse.png", dpi=150)
    plt.close(fig)


def text(got, commit, draft):
    f, a, s, two = got["fit"], got["ahead"][0], got["gaia"]["source"], got["two_suns"]
    mains = [e for e in got["eclipses"] if e["which"] == "main"]
    others = [e for e in got["eclipses"] if e["which"] != "main"]
    seen_main = [e for e in mains if e["verdict"] == "observed"]
    seen_other = [e for e in others if e["verdict"] == "observed"]
    distance = 1000 / float(s["parallax"])
    return f"""{"**DRAFT, not published: it awaits review.**" + chr(10) + chr(10) if draft else ""}## Summary

Gaia DR4 {STAR} (G {float(s['phot_g_mean_mag']):.1f}, BP−RP {float(s['bp_rp']):.2f}; about {float(s['teff']):,.0f} K and log g {float(s['logg']):.1f} by Gaia DR4, a star much like the Sun,
about {distance:,.0f} pc away by its parallax) faded by about {f['depth'][0]:.2f} mag for about {2 * f['half_length'][0]:.1f} days {len(seen_main)} times between 2013 and 2022, in ASAS-SN's, Gaia's and ZTF's
measurements, every {f['period'][0]:.2f} ± {f['period'][1]:.2f} days. It is most likely a pair of stars eclipsing each other on a wide orbit. The next eclipse is foretold for
**{a['utc']} UTC ± {a['error_h']:.0f} hours**. This note gives the forecast before the eclipse, so that it can be tested.

## What was measured

{got['measurements']} measurements ({", ".join(f"{s} {n}" for s, n in got['by_survey'].items())}; ASAS-SN's by the night), of which {got['nights_or_visits_faded']} are faint. Two eclipses a turn were fitted to all of them at once
(`gaia_rare.fitted`): a main eclipse {2 * f['half_length'][0]:.2f} ± {2 * f['half_length'][1]:.2f} days long and {f['depth'][0]:.2f} ± {f['depth'][1]:.2f} mag deep, and a second
{f['other_depth'][0]:.2f} ± {f['other_depth'][1]:.2f} mag deep, {got['apart']:.3f} of a turn before it, which rests on {len(seen_other)} turn seen, so is barely fixed. The errors are the
spread of the fits made leaving out, in turn, each turn in which a main eclipse was seen, with all its measurements (a jackknife): how much the answer leans on any one
eclipse, not an independent test. Each eclipse due in the years measured, with its measurements: within it; where the fit has it at half its depth or more; showing a fade
(at least 0.15 mag and 4 errors below usual); and against it (where half its depth is due, an error under an eighth of the depth, and less than a quarter of the depth seen):

| Eclipse | Middle (BJD TDB − 2400000.5) | Verdict | Within | Half depth due | Fade shown | Against | Measured by | Faded in |
|---|---|---|---|---|---|---|---|---|
{chr(10).join(f"| {e['which'] if e['which'] == 'main' else 'second'} | {e['bjd']:.2f} | {e['verdict']} | {e['inside']} | {e['due_half_depth']} | {e['faded']} | {e['against']} | {', '.join(e['measured_in']) or '–'} | {', '.join(e['faded_in']) or '–'} |" for e in got['eclipses'])}

None due is contradicted, but every main eclipse seen was used to find the period: none was seen that had not been. With each such turn left out, the period is
{', '.join(f'{x:.3f}' for x in got['period_without_each_eclipse'])} days.

**The eclipse's length.** Two stars of the Sun's mass on a circular orbit of this period would be {two['separation_au']:.2f} au apart and pass each other at about
{two['speed_km_s']:.0f} km/s, so a central eclipse of two Sun-sized stars would last about {two['central_crossing_days']:.1f} days, near the {2 * f['half_length'][0]:.2f} seen. That is a check that a
pair of ordinary stars can make such eclipses, not a measurement of the stars.

## Other periods and chance

From the project's record (telescope-targets.md, 22 and 23 December 2026, `gaia_rare.py period`, not worked again here): of every period from 1.5 to 1,500 days, no other
leaves every fade inside an eclipse with none contradicted. Half this period (275.0 days), the next best, has a normal measurement in the middle of an eclipse and leaves two
fades unexplained; 183.3, 137.5 and 91.7 days leave three or four. 550 days is close to a year and a half (547.9 days), and half the eclipses fall in June, when the star is
little measured. Fades made up on nights when it was measured and normal, as many as the real ones, gave no period free of contradiction in 250 sets put at random times
and in 250 put at the real fades' times of year. With none in 250, the chance of such a period under each of those two ways of making up fades is under
about 1.2%, at 95% confidence, not none; that is a bound on these made-up fades, not a probability that the star is a pair. Those sets went through the
first search only, not the fit of the whole shape. The records are the project's (telescope-targets.md), quoted here, not worked again by `check`.

**The night left out, and why a fade is 0.15 mag.** ASAS-SN has the star 0.10 mag down at MJD 61247, not in an eclipse due. On the same images one of its
20 neighbours was down as much, and their spread was 0.05 mag, where it was 0.04 or less at the real fades. Those neighbours were 0.10 mag down by a
fault of the images on 14 of 19,937 nights, and 0.15 down on 2, so a night must be 0.15 mag down to count as a fade. That is a reason to leave the night
out, not proof that the star did not fade then (telescope-targets.md, 23 December 2026). A period twice this one, with two like eclipses a turn, is not ruled out and foretells the same dates.

## The forecast

| Eclipse | Middle (UTC) | ± hours | Begins | Ends |
|---|---|---|---|---|
{chr(10).join(f"| main | {x['utc']} | {x['error_h']:.0f} | {x['begins']} | {x['ends']} |" for x in got['ahead'])}

The errors assume the period stays as fitted, and the cycle count is right. The June 2027 eclipse falls in a short night in the north; the December 2028 one in a long one.

## Known before

Gaia DR3 already listed it as variable (its variability summary, Gaia Collaboration 2022, VizieR I/358/varisum, row in `gaia.json`), with every class
flag of its specialised searches at 0, eclipsing pairs among them. Gaia DR4 lists it as variable, with no eclipsing-binary solution and no orbit. What
this note adds is the period and the forecast, not that the star varies. It is in none of the catalogues asked at its place, within 5 arcseconds, through VizieR's
copy at the Center for Astrophysics on 23 December 2026: VSX, the GCVS, ASAS-SN's, ZTF's (Chen and others 2020), TESS's eclipsing binaries (Prša and others 2022),
ATLAS's (Heinze and others 2018), WISE's (Chen and others 2018), ASAS-3's, Catalina's (Drake and others 2014), the Multiple Star Catalogue (Tokovinin 2018) and the
WDS. SIMBAD did not answer.

## Limits

The forecast rests on {len(seen_main)} main eclipses, each seen in a few faint nights or visits. Which star is eclipsed, and whether the second eclipse is real, are not
known. A fade that is not an eclipse, repeating by chance near this period, is unlikely by the test above but not ruled out.

## Data and how it was made

The record holds this note, `measurements.csv` and `fades.csv` (the measurements used), `surveys.csv` (each measurement's survey, in order), `gaia.json` (Gaia's rows), `results.json` (every number here), the figure,
`SHA256SUMS.txt` and the source code at the commit below. All of it was made by `tools/pair550_note.py` at commit {commit} of
<https://github.com/Ryan-Clinton/SignalSearchYoke>, whose `check` works every number out again from the files.

![The measurements near the main eclipse, folded at the period, with the fitted shape](eclipse.png)

## How this was made

Most of the work, including the code, analysis and note, was undertaken by AI tools (Claude and ChatGPT) under my direction. I retain responsibility
for the project's objectives, its direction, and the decision to publish.

## References

- Gaia Collaboration 2016, A&A 595, A1 (the mission); Gaia Data Release 4.
- Shappee, B. J. and others 2014, ApJ 788, 48; Kochanek, C. S. and others 2017, PASP 129, 104502; Hart, K. and others 2023, arXiv:2304.03791 (ASAS-SN).
- Bellm, E. C. and others 2019, PASP 131, 018002 (ZTF).
- Chen, X. and others 2018, ApJS 237, 28; Chen, X. and others 2020, ApJS 249, 18; Drake, A. J. and others 2014, ApJS 213, 9; Heinze, A. N. and others 2018, AJ 156,
  241; Prša, A. and others 2022, ApJS 258, 16; Tokovinin, A. 2018, ApJS 235, 6 (catalogues asked).

## Acknowledgements

This work uses data from the European Space Agency mission Gaia (<https://www.cosmos.esa.int/gaia>), processed by the Gaia Data Processing and
Analysis Consortium; from ASAS-SN (Shappee and others 2014; Kochanek and others 2017; Hart and others 2023); from the Zwicky Transient Facility; and
VizieR (CDS, Strasbourg), through its copy at the Center for Astrophysics.
"""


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
    body = text(got, commit, draft)
    pdf = f"note-v{VERSION}.pdf"
    summary = f"Gaia DR4 {STAR}, a Sun-like star eclipsed every {got['fit']['period'][0]:.2f} days: the next eclipse foretold for {got['ahead'][0]['utc'][:11]}."
    head = ["+++", f'title = "{TITLE}"', f'summary = "{summary}"', f'version = "{VERSION}"', f"date = {date.today()}", f'commit = "{commit}"', f'pdf = "{pdf}"',
            *([f'doi = "{doi}"'] if doi else []), 'based_on = ["https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/", "https://www.ztf.caltech.edu/"]', "",
            "[[revisions]]", f'version = "{VERSION}"', f"date = {date.today()}", 'note = "First version."', f'pdf = "{pdf}"', *([f'doi = "{doi}"'] if doi else []), "+++", ""]
    (FOLDER / "report.md").write_text("\n".join(head) + body, encoding="utf-8", newline="\n")
    report_publish.TITLE = TITLE
    plain = re.sub(r"<(https?://[^>]+)>", r"\1", body)
    report_publish.pdf(f"# {TITLE}\n\nRyan Clinton, independent researcher. Version {VERSION}, {date.today():%d %B %Y}.{f' doi:{doi}.' if doi else ''}\n\n{plain}",
                       sorted(FOLDER.glob("*.png")), FOLDER / pdf)
    subprocess.run(["git", "archive", "--format=zip", f"--prefix=SignalSearchYoke-source-{commit[:7]}/", "-o", str(FOLDER / f"SignalSearchYoke-source-{commit[:7]}.zip"),
                    commit], cwd=ROOT, check=True)
    (FOLDER / "SHA256SUMS.txt").write_text("".join(f"{h}  {n}\n" for n, h in fn.sums(FOLDER).items()), encoding="utf-8", newline="\n")
    print(FOLDER)


def check(folder):
    """Refuses a folder whose files are not those listed, then works every number out again and says whether they are results.json's."""
    from eclipse_report import same
    kept = dict(reversed(line.split("  ")) for line in (folder / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines())
    if kept != fn.sums(folder):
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
