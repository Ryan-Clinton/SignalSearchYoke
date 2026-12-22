"""A note foretelling a giant's next eclipse, 469659419765261312's of January 2027, made whole from frozen measurements (docs/publishing.md, "What is
to be published next", order 1).

    python tools/forecast_note.py make [--doi DOI] [--draft]    publish/drafts/giant-january-2027/: the note, its figure, PDF, data and checksums
    python tools/forecast_note.py check FOLDER                  every number worked out again from the folder's files

The measurements are those `gaia_rare.py next 469659419765261312 904.745 --longest 16 --without 58718.64 58768.26` reads (ASAS-SN by the night,
Gaia's G, ZTF), frozen in measurements.csv and fades.csv; the fit and the dates are `gaia_rare.ahead`'s, as gaia-fades.md recorded them on
20 December 2026. Gaia's two orbits for the star (from its wobble on the sky and from its velocities, neither using its light) are frozen in gaia.json.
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
FOLDER = ROOT / "publish" / "drafts" / "giant-january-2027"
STAR, PERIOD, LONGEST, START = "469659419765261312", 904.745, 16.0, 61420.0
WITHOUT = (58718.64, 58768.26)            # two single faint nights of ASAS-SN's, outside both eclipses
TITLE = "A red giant's 15-day eclipse foretold for January 2027: Gaia DR4 469659419765261312"
VERSION = "1.0"


def frozen(folder):
    """Writes the measurements, the fades and Gaia's rows into the folder, as read now."""
    from gaia_ground import ask
    from gaia_rare import seen
    fades, deep, _, (t, off, error) = seen(STAR)
    stray = lambda x: np.abs(np.subtract.outer(x, WITHOUT)).min(1) < 0.02                       # noqa: E731
    keep, keep_t = ~stray(fades), ~stray(t)
    rows(folder / "measurements.csv", ["bjd_tdb_minus_2400000.5", "mag_below_usual", "error_mag"], zip(t[keep_t], off[keep_t], error[keep_t]))
    rows(folder / "fades.csv", ["bjd_tdb_minus_2400000.5", "mag_below_usual"], zip(fades[keep], deep[keep]))
    rows(folder / "left_out.csv", ["bjd_tdb_minus_2400000.5", "mag_below_usual", "error_mag"], zip(t[~keep_t], off[~keep_t], error[~keep_t]))
    rows(folder / "left_out_fades.csv", ["bjd_tdb_minus_2400000.5", "mag_below_usual"], zip(fades[~keep], deep[~keep]))
    source = ask(f"SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, parallax_error, teff, logg FROM gaiadr4.gaia_source WHERE source_id={STAR}")[0]
    orbits = ask(f"SELECT source_id, solution_type, period, period_error, eccentricity, eccentricity_error, inclination, inclination_error "
                 f"FROM gaiadr4.nss_two_body_orbit WHERE source_id={STAR}")
    (folder / "gaia.json").write_text(json.dumps({"source": source, "orbits": orbits}, indent=1), encoding="utf-8", newline="\n")


def rows(path, head, body):
    with open(path, "w", newline="\n", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows([repr(float(x)) for x in r] for r in body)


def read(path):
    with open(path, encoding="utf-8") as f:
        got = list(csv.reader(f))[1:]
    return [np.array([float(r[i]) for r in got]) for i in range(len(got[0]))]


def numbers(folder):
    """Every number of the note, from the folder's files alone."""
    from gaia_eclipse import clock, from_earth
    from gaia_rare import ahead, verdicts
    t, off, error = read(folder / "measurements.csv")
    fades, deep = read(folder / "fades.csv")
    gaia = json.loads((folder / "gaia.json").read_text(encoding="utf-8"))
    ra, dec = float(gaia["source"]["ra"]), float(gaia["source"]["dec"])
    best, others, dates = ahead(t, off, error, fades, PERIOD, LONGEST, START)
    lt, loff, lerror = read(folder / "left_out.csv")
    lf, ldeep = read(folder / "left_out_fades.csv")
    k = np.argsort(np.concatenate([t, lt]))
    all_t, all_off, all_error = (np.concatenate(x)[k] for x in ((t, lt), (off, loff), (error, lerror)))
    with_them, _, with_dates = ahead(all_t, all_off, all_error, fades, PERIOD, LONGEST, START)   # as fades they would make a third group of
    # eclipses, which the two-eclipse fit cannot take, so they are kept as measurements
    from gaia_rare import eclipses, light, shape
    left_seen = [float(light(best, np.array([x]))[0]) for x in lt]
    left_read = [bool(min(abs((x - m + best[1] / 2) % best[1] - best[1] / 2) for m in (best[0], best[5])) < LONGEST) for x in lt]
    spread = others.std(0) * np.sqrt(len(others) - 1)
    names = ["middle", "period", "depth", "half_length", "flat_share", "other_middle", "other_depth", "other_half_length", "other_flat_share"]
    fit = {n: [float(x), float(e)] for n, x, e in zip(names, best, spread)}
    seen = []
    shapes = eclipses(best)
    for w, at, v, n in verdicts(t, off, error, best):
        one = shapes[0 if w == "main" else 1]
        inside = np.abs(t - at) < one[3]
        due = inside & (shape(one, t) >= one[2] / 2)
        seen.append({"which": w, "bjd": float(at), "verdict": v, "inside": int(inside.sum()), "due_half_depth": int(n),
                     "faded": int((inside & (off >= np.maximum(0.15, 4 * error))).sum()),
                     "against": int((due & (error < one[2] / 8) & (off < one[2] / 4)).sum())})
    rivals = {}
    main = shapes[0]
    for k_ in (2, 3):
        at = np.concatenate([main[0] + (n + j / k_) * main[1] for n in range(int((t.min() - main[0]) // main[1]) - 1, int((t.max() - main[0]) // main[1]) + 2) for j in range(1, k_)])
        near = np.abs(np.subtract.outer(t, at)).min(1) < main[3] / 2
        rivals[f"1/{k_}"] = {"measured": int(near.sum()), "against": int((near & (error < main[2] / 8) & (off < main[2] / 4)).sum()),
                             "faded": int((near & (off >= np.maximum(0.15, 4 * error))).sum())}
    ahead_ = []
    for x, e in dates:
        utc = float(from_earth(x, ra, dec)[0])
        ahead_.append({"bjd": float(x), "utc_mjd": utc, "utc": clock(utc), "error_h": float(24 * e),
                       "begins": clock(utc - best[3]), "ends": clock(utc + best[3])})
    apart = float(((best[0] - best[5]) % best[1]) / best[1])
    return {"star": STAR, "measurements": len(t), "nights_or_visits_faded": len(fades), "fit": fit,
            "period_without_each_eclipse": [float(x) for x in others[:, 1]], "eclipses": seen, "ahead": ahead_, "apart": apart,
            "gaia": gaia, "left_out": [[float(a), float(b), float(c), s, r] for a, b, c, s, r in zip(lt, loff, lerror, left_seen, left_read)], "left_out_fades": len(lf),
            "with_left_out": {"period": float(with_them[1]), "next_bjd": float(with_dates[0][0]), "next_error_days": float(with_dates[0][1]),
                              "shift_hours": float(24 * (with_dates[0][0] - dates[0][0]))},
            "rivals": rivals}


def gap(eclipse, orbit):
    """How many of their combined errors apart the eclipses' period ([value, error]) and one of Gaia's orbits are."""
    return abs(eclipse[0] - float(orbit["period"])) / np.hypot(eclipse[1], float(orbit["period_error"]))


def figure(folder, got):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from gaia_rare import light
    t, off, error = read(folder / "measurements.csv")
    p = np.array([v[0] for v in got["fit"].values()])
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, (middle, name) in zip(axes, ((p[0], "the 15-day eclipse"), (p[5], "the 10-day eclipse"))):
        phase = (t - middle + p[1] / 2) % p[1] - p[1] / 2
        near = np.abs(phase) < 25
        ax.errorbar(phase[near], off[near], yerr=error[near], fmt="o", ms=3, color="#33658a", ecolor="#9db4c0", lw=0.8)
        x = np.linspace(-25, 25, 600)
        ax.plot(x, light(p, middle + x), color="#c8553d", lw=1.5)
        ax.set_title(f"{name}, every {p[1]:.1f} days")
        ax.set_xlabel("days from the eclipse's middle")
    axes[0].set_ylabel("magnitudes below usual")
    axes[0].invert_yaxis()
    fig.tight_layout()
    fig.savefig(folder / "eclipses.png", dpi=150)
    plt.close(fig)


def text(got, commit, draft):
    f, a = got["fit"], got["ahead"][0]
    orbits = got["gaia"]["orbits"]
    said = "; ".join(f"from {'its velocities' if 'SB' in o['solution_type'] else 'its wobble on the sky'} ({o['solution_type']}), "
                     f"{float(o['period']):.0f} ± {float(o['period_error']):.0f} days" for o in orbits)
    s = got["gaia"]["source"]
    periods = sorted((float(o["period"]), float(o["period_error"])) for o in orbits)
    if len(orbits) == 2:
        orbit_words = (f"Gaia also fitted an orbit to the star twice, with no use of its light: {said}. Taking each error at its word, the eclipses' period differs "
                       f"from the first by {gap(f['period'], orbits[0]):.1f} and from the second by {gap(f['period'], orbits[1]):.1f} of their combined errors, and the two "
                       f"orbits from each other by {(periods[1][0] - periods[0][0]) / np.hypot(periods[0][1], periods[1][1]):.1f}. Why they differ is not known; the "
                       "eclipse in January, timed, would test the period the eclipses give.")
    else:
        orbit_words = f"Gaia also fitted an orbit to the star, with no use of its light: {said}."
    return f"""{"**DRAFT, not published: it awaits review.**" + chr(10) + chr(10) if draft else ""}## Summary

Gaia DR4 {STAR} (G {float(s['phot_g_mean_mag']):.1f}, BP−RP {float(s['bp_rp']):.2f}; about {float(s['teff']):,.0f} K and log g {float(s['logg']):.1f} by Gaia DR4, so a red giant) is eclipsed every {f['period'][0]:.1f} ± {f['period'][1]:.1f} days. Its main
eclipse lasts about {2 * f['half_length'][0]:.0f} days and is {f['depth'][0]:.2f} mag deep. The next is foretold for **{a['utc']} UTC ± {a['error_h']:.0f} hours**: from about
{a['begins'][:6]} to {a['ends'][:6]} 2027. This note gives the forecast before the eclipse, so that it can be tested.

## What was measured

{got['measurements']} measurements from ASAS-SN (by the night), Gaia and ZTF, of which {got['nights_or_visits_faded']} are faint. Two eclipses a turn were fitted to all of them at once
(`gaia_rare.fitted`): a main eclipse {2 * f['half_length'][0]:.1f} ± {2 * f['half_length'][1]:.1f} days long and {f['depth'][0]:.3f} ± {f['depth'][1]:.3f} mag deep, and a second
{2 * f['other_half_length'][0]:.1f} ± {2 * f['other_half_length'][1]:.1f} days long and {f['other_depth'][0]:.3f} ± {f['other_depth'][1]:.3f} mag deep, {got['apart']:.3f} of a turn
before it. The errors are the spread of the fits made leaving out, in turn, each turn of the orbit in which a main eclipse was seen, with all its measurements
(a jackknife): how much the answer leans on any one eclipse, not an independent test of it. Each eclipse due in the years measured, with its measurements:
within it; where the fit has it at half its depth or more; showing a fade (at least 0.15 mag and 4 errors below usual, the rule of the verdict); and against it
(where half its depth is due, an error under an eighth of the depth, and less than a quarter of the depth seen):

| Eclipse | Middle (BJD TDB − 2400000.5) | Verdict | Within | Half depth due | Fade shown | Against |
|---|---|---|---|---|---|---|
{chr(10).join(f"| {'main' if e['which'] == 'main' else 'second'} | {e['bjd']:.2f} | {e['verdict']} | {e['inside']} | {e['due_half_depth']} | {e['faded']} | {e['against']} |" for e in got['eclipses'])}

With each such turn left out, the period is {', '.join(f'{x:.2f}' for x in got['period_without_each_eclipse'])} days.

**Two nights left out.** Two single faint nights of ASAS-SN's, at {' and '.join(f"{x[0]:.2f} ({x[1]:.2f} mag)" for x in got['left_out'])}, fall in neither eclipse
(the fit has {' and '.join(f"{x[3]:.2f}" for x in got['left_out'])} mag there) and were left out of the fit; they are in the record as `left_out.csv`. Whether they are
the star's or the survey's is not known. As fades they would make a third group, which a fit of two eclipses a turn cannot take; kept as ordinary measurements,
{sum(x[4] for x in got['left_out'])} of them within the {LONGEST} days either side of an eclipse that the fit reads, the period is {got['with_left_out']['period']:.2f} days and January's middle moves by
{got['with_left_out']['shift_hours']:+.1f} hours. A third kind of dimming, if they are the star's, is not ruled out.

**Other periods.** A period of a half or a third of this one would put eclipses between those seen. Within a quarter of an eclipse's length of those times,
{"; ".join(f"for {k}: {v['measured']} measurements, {v['faded']} showing a fade and {v['against']} sure ones of usual brightness" for k, v in got['rivals'].items())}.
A period twice this one, or more, would need the eclipses seen in successive turns to be alike and still foretells one in January. The forecast is conditional on
the cycle count and on the period staying as it was.

{orbit_words}

## The forecast

| Eclipse | Middle (UTC) | ± hours | Begins | Ends |
|---|---|---|---|---|
{chr(10).join(f"| main | {x['utc']} | {x['error_h']:.0f} | {x['begins']} | {x['ends']} |" for x in got['ahead'])}

The errors assume the period stays as fitted.

## Known before

The star is not in SIMBAD (asked 20 December 2026) or in VSX, and is in none of the lists of eclipsing stars searched at its place (VizieR's every
table within 2 arcseconds, through its Harvard copy, 22 December 2026). ATLAS's catalogue of variable stars (Heinze and others 2018) lists it, as
"dubious", with no period near this one. Gaia DR4's orbits are listed above.

## Limits

The forecast rests on {sum(e['which'] == 'main' and e['verdict'] == 'observed' for e in got['eclipses'])} main eclipses seen by ground surveys and Gaia, each in a few faint nights.  Which star of the two is eclipsed is not known.

## Data and how it was made

The record holds this note, `measurements.csv` and `fades.csv` (the measurements used), `left_out.csv` and `left_out_fades.csv` (the two nights left
out), `gaia.json` (Gaia's rows), `results.json` (every number here),
the figure, `SHA256SUMS.txt` and the source code at the commit below. All of it was made by `tools/forecast_note.py` at commit {commit} of
<https://github.com/Ryan-Clinton/SignalSearchYoke>, whose `check` works every number out again from the files.

![The measurements near each eclipse, folded at the period, with the fitted shapes](eclipses.png)

## How this was made

Most of the work, including the code, analysis and note, was undertaken by AI tools (Claude and ChatGPT) under my direction. I retain responsibility
for the project's objectives, its direction, and the decision to publish.

## References

- Gaia Collaboration 2016, A&A 595, A1 (the mission); Gaia Data Release 4.
- Heinze, A. N. and others 2018, AJ 156, 241 (ATLAS's variable stars).
- Shappee, B. J. and others 2014, ApJ 788, 48; Kochanek, C. S. and others 2017, PASP 129, 104502; Hart, K. and others 2023, arXiv:2304.03791 (ASAS-SN).
- Bellm, E. C. and others 2019, PASP 131, 018002 (ZTF).

## Acknowledgements

This work uses data from the European Space Agency mission Gaia (<https://www.cosmos.esa.int/gaia>), processed by the Gaia Data Processing and
Analysis Consortium; from ASAS-SN (Shappee and others 2014; Kochanek and others 2017; Hart and others 2023); and from the Zwicky Transient Facility.
"""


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
    body = text(got, commit, draft)
    pdf = f"note-v{VERSION}.pdf"
    summary = f"Gaia DR4 {STAR}, a red giant eclipsed every {got['fit']['period'][0]:.1f} days: the next 15-day eclipse foretold for {got['ahead'][0]['utc'][:11]}."
    head = ["+++", f'title = "{TITLE}"', f'summary = "{summary}"', f'version = "{VERSION}"', f"date = {date.today()}", f'commit = "{commit}"', f'pdf = "{pdf}"',
            *([f'doi = "{doi}"'] if doi else []), 'based_on = ["https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/"]', "",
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
    """Refuses a folder whose files are not those listed, then works every number out again and says whether they are results.json's."""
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
