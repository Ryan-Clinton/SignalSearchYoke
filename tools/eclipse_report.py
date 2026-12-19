"""The report on four eclipsing pairs: its numbers, tables, figures and PDF, all made from the light curves.

    python tools/eclipse_report.py numbers      time every eclipse (minutes), kept in data/analysis/gaia_overlap/eclipse_report.json
    python tools/eclipse_report.py write        the report, figures, tables and PDF, in publish/drafts/four-eclipsing-pairs/

Needs docs/environments/gaia-ground-windows.txt. Nothing is posted from here. The measurements are ASAS-SN's and Gaia's: the tables hold
what was worked out from them, with one median a visit, and `tools/gaia_eclipse.py` fetches the measurements themselves.
"""
import csv
import json
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import date, timedelta

import numpy as np

import gaia_eclipse as ge
import gaia_orbit
from gaia_ground import ERROR, LEAST, OUT, ask, share

TITLE = "Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN, one with a 4.3-year period"
VERSION = "1.0"
KEPT = OUT / "eclipse_report.json"
FOLDER = OUT.parents[2] / "publish" / "drafts" / "four-eclipsing-pairs"
GIANT, SIX, THREE, FIVE = "1983808186729549696", "519576350012736640", "523649593913651072", "2198402757348761344"
REACH = 15
FIRST = {SIX: (57015.334, 20.56435, 57027.2), THREE: (57020.7645, 12.35408, 57017.396), FIVE: (57010.665, 7.75832, 57015.098)}
START, END = 61405, 62501         # MJD of 1 January 2027 and of 1 January 2030
GAIA_DAY = 55197.0                # Gaia's times and the dip catalogue's are days after JD 2455197.5
SEEN = {GIANT: 2848.1738, SIX: 2784.7474}       # the one fade each has in Juenemann's catalogue
GREEN, BROWN = "#1b7f79", "#b5542b"


def light(star):
    """(MJD, magnitudes from the usual, band) of every good measurement, and the usual magnitude of each band."""
    import pandas as pd
    d = pd.read_csv(OUT / "ground" / f"{star}.csv")
    d = d[(d.quality == 0) & (d.flux > 0) & (d.flux_err < ERROR * d.flux)]
    parts = [(x.bjd - 2400000.5, -2.5 * np.log10(x.flux / x.flux.median()), b, -2.5 * np.log10(x.flux.median() / 3631e3)) for (_, _, b), x in d.groupby(["camera", "field", "band"]) if len(x) >= LEAST]
    t, off = (np.concatenate([p[i] for p in parts]) for i in (0, 1))
    band = np.concatenate([[p[2]] * len(p[0]) for p in parts])
    usual = {b: round(float(np.average([p[3] for p in parts if p[2] == b], weights=[len(p[0]) for p in parts if p[2] == b])), 2) for b in sorted(set(band))}
    k = np.argsort(t)
    return t[k], off[k], band[k], usual


def eclipse(middle, depth, whole, flat, errors, period, period_error, draws, place, length):
    """What the report says of one eclipse. `draws` are of (middle, period)."""
    nexts = []
    for n in range(int(np.ceil((START - middle) / period)), int((length - middle) / period) + 1):
        utc, _ = ge.from_earth(middle + n * period, *place)
        nexts.append([round(utc, 4), round(float((draws[:, 0] + n * draws[:, 1]).std()), 4)])
    return {"bjd": middle + 2400000.5, "hjd": ge.from_earth(middle, *place)[1], "period": period, "period_error": period_error, "depth": depth, "whole": 2 * whole,
            "flat": 2 * flat, "errors": [float(x) for x in errors], "next": nexts}


def short(star, place):
    middle, period, other = FIRST[star]
    t, off = ge.measurements(star)
    best, drawn = ge.timed(t, off, (middle, period))
    error = drawn.std(axis=0)
    one = eclipse(best[0], best[2], best[3], best[4], [error[0], error[2], 2 * error[3], 2 * error[4]], best[1], error[1], drawn[:, :2], place, END)
    two, tries = ge.second(t, off, other, best[1])
    e = tries.std(axis=0)
    pairs = np.stack([tries[:, 0], np.random.default_rng(6).normal(best[1], error[1], len(tries))], 1)
    two = eclipse(two[0], two[1], two[2], two[3], [e[0], e[1], 2 * e[2], 2 * e[3]], best[1], error[1], pairs, place, END)
    return [one, two], []


def giant(place):
    t, off = ge.measurements(GIANT)
    best, drawn = ge.timed(t, off, (58048.3, 1556.06), reach=REACH)
    events = ge.alone(t, off, best, REACH)
    (middle, period), cov = ge.line(events)
    e = drawn.std(axis=0)
    draws = np.random.default_rng(5).multivariate_normal((middle, period), cov, 4000)
    deep = eclipse(middle, best[2], best[3], best[4], [cov[0, 0] ** 0.5, e[2], 2 * e[3], 2 * e[4]], period, cov[1, 1] ** 0.5, draws, place, 62800)
    best, drawn = ge.timed(t, off, (58364.13, period), reach=REACH)
    late = ge.alone(t, off, best, REACH)
    e, draws = drawn.std(axis=0), ge.shared(late, period, cov[1, 1] ** 0.5, 4000)
    shallow = eclipse(float(draws[:, 0].mean()), best[2], best[3], best[4], [draws[:, 0].std(), e[2], 2 * e[3], 2 * e[4]], period, cov[1, 1] ** 0.5, draws, place, 62800)
    return [deep, shallow], [["deep", *x] for x in events] + [["shallow", *x] for x in late]


def one(star):
    row = ask(f"SELECT source_id, ra, dec, phot_g_mean_mag, parallax, parallax_error FROM gaiadr4.gaia_source WHERE source_id={int(star)}")[0]
    place = float(row["ra"]), float(row["dec"])
    both, events = giant(place) if star == GIANT else short(star, place)
    t, _, _, usual = light(star)
    out = {"star": star, **{k: float(v) for k, v in row.items() if k != "source_id"}, "usual": usual, "own_light": share(row, 16), "measurements": len(t),
           "from": float(t[0]), "to": float(t[-1]), "eclipses": both, "events": events}
    out["phase"] = ((both[1]["bjd"] - both[0]["bjd"]) / both[0]["period"]) % 1
    if star in SEEN:                 # how far from the nearest deep or second middle the catalogued fade fell
        at = SEEN[star] + GAIA_DAY
        out["seen"] = [[float((at - b["bjd"] + 2400000.5 + b["period"] / 2) % b["period"] - b["period"] / 2), b["whole"] / 2] for b in both]
    return out


def orbit():
    """Gaia's orbit of the giant, and when it has one star pass the other near the two eclipses; its errors taken as independent."""
    r = ask(f"SELECT * FROM gaiadr4.nss_two_body_orbit WHERE source_id={GIANT}")[0]
    names = ("period", "t_periastron", "eccentricity", "arg_periastron")
    rng = np.random.default_rng(1)
    draws = [np.r_[float(r[n]), rng.normal(float(r[n]), float(r[n + "_error"]), 20000)] for n in names]
    out = {n: [float(r[n]), float(r[n + "_error"])] for n in (*names, "inclination", "semi_amplitude_primary")}
    for name, near in (("deep", 58048.4), ("shallow", 58364.1)):
        for side in (90, 270):
            at = gaia_orbit.crossing(*draws, side, near)
            if abs(at[0] - near) < 100:
                out[name] = [float(at[0]), float(at[1:].std()), side]
    return out


def numbers():
    with ProcessPoolExecutor(4) as pool:
        stars = list(pool.map(one, (GIANT, SIX, THREE, FIVE)))
    KEPT.write_text(json.dumps({"stars": stars, "orbit": orbit()}, indent=1), encoding="utf-8")
    print(KEPT)


def figures(stars):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    for s in stars:
        t, off, band, _ = light(s["star"])
        deep, other = s["eclipses"]
        period, start = deep["period"], deep["bjd"] - 2400000.5
        phase = (t - start) / period
        fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), gridspec_kw={"width_ratios": [1.5, 1, 1]})
        low = 1.25 * max(deep["depth"], other["depth"]) + 0.05
        for b, colour in (("g", GREEN), ("V", BROWN)):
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
        fig.savefig(FOLDER / f"{s['star']}.png", dpi=160)
        plt.close(fig)


def table(name, head, rows):
    with open(FOLDER / name, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([head, *rows])


def tables(stars):
    names = ("phase 0", "other")
    table("eclipses.csv", ["gaia_dr4", "eclipse", "phase", "epoch_bjd_tdb", "epoch_hjd_utc", "epoch_error_d", "period_d", "period_error_d", "depth_mag", "depth_error", "length_d", "length_error",
                           "flat_d", "flat_error"],
          [[s["star"], n, round(s["phase"] * i, 5), round(e["bjd"], 4), round(e["hjd"], 4), round(e["errors"][0], 4), round(e["period"], 6), round(e["period_error"], 6), round(e["depth"], 3),
            round(e["errors"][1], 3), round(e["whole"], 3), round(e["errors"][2], 3), round(e["flat"], 3), round(e["errors"][3], 3)] for s in stars for i, (n, e) in enumerate(zip(names, s["eclipses"]))])
    table("giant_eclipses_timed_alone.csv", ["eclipse", "turn", "middle_bjd_tdb", "error_d"], [[k, n, round(at + 2400000.5, 3), round(e, 3)] for k, n, at, e in stars[0]["events"]])
    table("predicted.csv", ["gaia_dr4", "eclipse", "middle_mjd_utc", "middle_utc", "error_h", "begins_utc", "ends_utc"],
          [[s["star"], n, at, ge.clock(at), round(24 * err, 2), ge.clock(at - e["whole"] / 2), ge.clock(at + e["whole"] / 2)] for s in stars for n, e in zip(names, s["eclipses"]) for at, err in e["next"]])
    rows = []
    for s in stars:
        t, off, band, _ = light(s["star"])
        for b in ("V", "g"):
            x, y = t[band == b], off[band == b]
            for k in np.split(np.arange(len(x)), np.flatnonzero(np.diff(x) > 0.02) + 1):
                rows.append([s["star"], b, round(float(x[k].mean()) + 2400000.5, 4), round(float(np.median(y[k])), 4), len(k)])
    table("visits.csv", ["gaia_dr4", "band", "bjd_tdb", "magnitudes_fainter_than_usual", "measurements"], rows)


def pm(value, error, places):
    return f"{value:,.{places}f} ± {max(error, 10.0 ** -places):.{places}f}"                # never an error of nothing


def day(mjd, year=False):
    d = date(1858, 11, 17) + timedelta(days=int(mjd))
    return f"{d.day} {d:%B}" + (f" {d.year}" if year else "")


def text(stars, gaia, commit):
    big, six, three, five = stars
    deep, shallow = big["eclipses"]
    soon = shallow["next"][0]
    later = deep["next"][0]
    events = [pm(at + 2400000.5, e, 2).replace(",", "") for k, _, at, e in big["events"] if k == "deep"]
    apart = (gaia["period"][0] - deep["period"]) / np.hypot(gaia["period"][1], deep["period_error"])
    off = {k: (gaia[k][0] - (e["bjd"] - 2400000.5), np.hypot(gaia[k][1], e["errors"][0])) for k, e in (("deep", deep), ("shallow", shallow))}
    rows = []
    for s, before in ((six, "ASAS-SN's 2021 list, as ASASSN-V J013719.92+673209.6: a rotating star, uncertain, no period. One unconfirmed fade in Juenemann 2026"),
                      (three, "Gaia DR4: eclipsing, 64.40 days, which is not its period"), (five, "Gaia DR4: eclipsing, no period. ATLAS: \"dubious\", 61.5 days")):
        a, b = s["eclipses"]
        rows.append(f"| {s['star']} | {s['phot_g_mean_mag']:.1f} | {pm(a['period'], a['period_error'], 5)} | {pm(a['hjd'], a['errors'][0], 3).replace(',', '')} | {pm(a['depth'], a['errors'][1], 2)} | "
                    f"{pm(b['depth'], b['errors'][1], 2)} at phase {s['phase']:.3f} | {before} |")
    seen, seen6 = min(big["seen"], key=lambda x: abs(x[0])), min(six["seen"], key=lambda x: abs(x[0]))
    blend = max(1 - s["own_light"] for s in stars)
    return f"""## Summary

Four stars are shown here to be pairs that eclipse each other, with the period, depth and length of both eclipses of each. None is in VSX, the American
Association of Variable Star Observers' index of variable stars, as of 19 December 2026. Parts were known before, and are listed below.

- **Gaia DR4 {GIANT} (TYC 3625-1772-1)** is an orange giant eclipsed once every {pm(deep['period'], deep['period_error'], 1)} days, about 4.3 years, with a second,
  shallower eclipse in between. Gaia's own orbit of it, measured another way, is edge-on with nearly the same period.
- **Its next eclipse is in March 2027:** the shallow one, from about {day(soon[0] - shallow['whole'] / 2)} to {day(soon[0] + shallow['whole'] / 2)}, its middle on {day(soon[0], True)}, give or take
  {24 * soon[1]:.0f} hours. As far as is known, no one has followed either eclipse from start to end.
- The other three have periods of {three['eclipses'][0]['period']:.2f}, {six['eclipses'][0]['period']:.2f} and {five['eclipses'][0]['period']:.2f} days, on orbits that are not circles.

These are ordinary pairs of stars, and nothing here suggests anything else. This report has not been peer reviewed.

## What was known, and what is added

| Contribution | Whose |
|---|---|
| The measurements of brightness | ASAS-SN, and Gaia |
| The giant's orbit (DR4), and a companion showing in its velocities (DR3) | Gaia |
| One fade each of the giant and {SIX}, unconfirmed, with no eclipse period | Juenemann 2026, first released 17 December 2026 |
| {SIX} as variable | ASAS-SN's list (Jayasinghe and others) |
| {THREE} and {FIVE} as eclipsing | Gaia DR4 |
| That the fades of the giant and {SIX} repeat; the four periods; both eclipses of each, timed and measured; the giant's eclipses matched to Gaia's orbit; the dates to come | This report, as far as the searches below could tell |

## How they were found

Gaia DR4's table of {2368401:,} stars north of declination -5 degrees, between magnitudes 10.5 and 14, was searched for stars that are steady but for a few deep fades. These four were
taken from the oddest for a closer look: they are not a complete sample of anything. Each was then looked up in twelve years of nights from the ASAS-SN survey, December 2014 to
December 2026. Gaia's measurements chose the stars but were not used in timing the eclipses.

One shape, straight in and out with a flat floor between, was fitted to all of a star's eclipses. Errors come from fitting again to eclipses drawn at random with repeats. The
giant has had only a few eclipses in that time, so each was timed by itself and the period's error comes from those times. Times are BJD (TDB) in the fits and the
tables, and UTC as seen from Earth in the predictions.

## The giant: {GIANT}

![Brightness of the giant over its whole orbit, and its two eclipses]({GIANT}.png)

It faded by {pm(deep['depth'], deep['errors'][1], 2)} mag for {deep['whole']:.0f} days in October 2017, January 2022 and April 2026. Timed by themselves, the middles were at BJD {events[0]}, {events[1]} and {events[2]}:
evenly spaced, {pm(deep['period'], deep['period_error'], 1)} days apart. The shallow eclipse, {pm(shallow['depth'], shallow['errors'][1], 2)} mag for {shallow['whole']:.0f} days, was seen well once, in August and September 2018.

**How the March 2027 date was reached.** The shallow eclipse's time comes from the one of 2018 alone, at BJD {pm(shallow['bjd'], shallow['errors'][0], 2).replace(',', '')}. Its period is taken from the deep eclipses, because two
stars on one orbit must repeat both at the same rate. Both errors are carried forward two turns. When it came round in late 2022 only one night fell in the well faded part, 2 December; it agrees with this date and was not used in timing it.

**Against Gaia's orbit.** Gaia finds, from the star's movement and velocity, {pm(*gaia['period'], 0)} days, eccentricity {gaia['eccentricity'][0]:.2f}, seen at {pm(*gaia['inclination'], 1)} degrees, where 90 is edge-on. The two are compatible
but do not match exactly. Gaia's period is {gaia['period'][0] - deep['period']:.0f} days longer, {apart:.1f} standard errors. Its orbit has the stars cross {off['deep'][0]:.0f} days after the deep eclipse seen and {-off['shallow'][0]:.0f} days before the
shallow one, {abs(off['deep'][0]) / off['deep'][1]:.1f} and {abs(off['shallow'][0]) / off['shallow'][1]:.1f} standard errors, taking Gaia's errors as independent. DR4 covers about one and a quarter turns, which may be why. The eclipses give the better period.

**Gaia's own light agrees.** The one fade in Juenemann's catalogue, in October 2017, fell {abs(seen[0]):.1f} days {'before' if seen[0] < 0 else 'after'} the middle of a deep eclipse that lasts {seen[1]:.1f} days each way.

## The three shorter pairs

| Gaia DR4 | G | Period, days | Eclipse at phase 0, HJD (UTC) | Depth, mag | Second eclipse, mag | Known before |
|---|---|---|---|---|---|---|
{chr(10).join(rows)}

![Brightness of {SIX} over its whole orbit, and its two eclipses]({SIX}.png)

![Brightness of {THREE} over its whole orbit, and its two eclipses]({THREE}.png)

![Brightness of {FIVE} over its whole orbit, and its two eclipses]({FIVE}.png)

None of the second eclipses is half way round, so none of the orbits is a circle. Which eclipse of {SIX} is the deeper is not settled, and phase 0 is the better covered one. The fade of it in Juenemann's
catalogue fell {abs(seen6[0]) * 24:.1f} hours {'before' if seen6[0] < 0 else 'after'} the middle of one of these eclipses, which last {seen6[1] * 24:.1f} hours each way.

## Limits

- **Whether they are new is not proven.** Checked on 19 December 2026: VSX, VizieR's lists of variable, eclipsing and binary stars at each position, Zenodo, arXiv, and the text of the closest papers found. SIMBAD's servers were
  down. Juenemann's catalogue found no SIMBAD entry for {SIX} on 16 December, and did not check the giant. A paper that names these stars another way could have been missed.
- **Depths are not corrected for neighbours.** Other stars inside ASAS-SN's aperture, 16 arcseconds, give at most {100 * blend:.0f}% of the light, by Gaia's magnitudes.
- **ASAS-SN's two filters, V and g, are fitted together.** Depths in the two may differ a little.
- **No masses or sizes are given.** That needs the companions' velocities, which nobody has measured.
- **The author has not observed these stars.** ASAS-SN has a few measurements a night at most, so the eclipses' shapes are rough.

## For observers

The giant is at RA 22h 41m 31.4s, Dec +47° 38′ 02″ (J2000), magnitude {big['usual']['g']:.1f} in g and {big['usual']['V']:.1f} in V. One careful measurement a night from late February to the end of March 2027, always through the same
filter, would give the shallow eclipse's shape for the first time. At {shallow['depth']:.1f} mag it needs nights that agree with each other to 1 or 2 per cent. The next deep eclipse is centred on {day(later[0], True)}, give or take {24 * later[1]:.0f} hours.
The dates of all four to the end of 2029, and the giant's in 2030, are in `predicted.csv`.

## Data and code

- `eclipses.csv`: both eclipses of each star, with errors. `giant_eclipses_timed_alone.csv`: the giant's, one by one.
- `predicted.csv`: eclipses to come, in UTC as seen from Earth. `visits.csv`: one median brightness a visit, worked out from ASAS-SN's measurements.
- Code: `tools/eclipse_report.py`, `tools/gaia_eclipse.py` and `tools/gaia_north.py` at commit {commit} of <https://github.com/Ryan-Clinton/SignalSearchYoke>. The first makes every number, table and figure here. The measurements themselves are fetched from ASAS-SN.

## How this was made

Most of the work, including the code, analysis and report, was undertaken by AI tools (Claude and ChatGPT) under my direction. I retain responsibility for the project's objectives, strategic direction, development
standards, quality assurance and publication decisions. I am not a professionally trained astrophysicist. The work has had extensive AI-assisted review but no formal peer review.

## References

- Gaia Collaboration, Gaia Data Release 4 (2026), and Data Release 3: Vallenari and others 2023, A&A 674, A1. This work has made use of data from the European Space Agency (ESA) mission Gaia, processed by the Gaia
  Data Processing and Analysis Consortium (DPAC).
- ASAS-SN: Shappee and others 2014, ApJ 788, 48; Kochanek and others 2017, PASP 129, 104502; Hart and others 2023, arXiv:2304.03791. Variable star list: Jayasinghe and others 2018 to 2021, VizieR II/366.
- Juenemann, F. 2026, Gaia DR4 dip candidate catalogue, release v1.0.1, doi:10.5281/zenodo.25384688.
- Heinze and others 2018, AJ 156, 241 (ATLAS variable stars).
- Watson and others 2006, the International Variable Star Index (VSX).
"""


def write():
    import report_publish
    kept = json.loads(KEPT.read_text(encoding="utf-8"))
    root = OUT.parents[2]
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=True).stdout.strip()[:12]
    if subprocess.run(["git", "status", "--porcelain", "--", "tools"], cwd=root, capture_output=True, text=True, check=True).stdout.strip():
        print("warning: tools/ has changes that are not committed, so the commit named is not the code used")
    FOLDER.mkdir(parents=True, exist_ok=True)
    figures(kept["stars"])
    tables(kept["stars"])
    body = text(kept["stars"], kept["orbit"], commit)
    pdf = f"report-v{VERSION}.pdf"
    summary = "Periods and both eclipses of four eclipsing binaries from Gaia DR4 and ASAS-SN, one a giant eclipsed every 4.3 years, next in March 2027."
    head = ["+++", f'title = "{TITLE}"', f'summary = "{summary}"', f'version = "{VERSION}"', f"date = {date.today()}", f'commit = "{commit}"', f'pdf = "{pdf}"', "",
            "[[revisions]]", f'version = "{VERSION}"', f"date = {date.today()}", 'note = "First release."', f'pdf = "{pdf}"', "+++", ""]
    (FOLDER / "report.md").write_text("\n".join(head) + body, encoding="utf-8", newline="\n")
    report_publish.TITLE = TITLE
    (FOLDER / pdf).unlink(missing_ok=True)
    report_publish.pdf(f"# {TITLE}\n\nRyan Clinton, independent researcher. Version {VERSION}, {date.today()}.\n\n{body}", sorted(FOLDER.glob("*.png")), FOLDER / pdf)
    print(FOLDER)


if __name__ == "__main__":
    if sys.argv[1:] not in (["numbers"], ["write"]):
        raise SystemExit(__doc__)
    numbers() if sys.argv[1] == "numbers" else write()
