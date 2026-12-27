"""The data release of publishing queue item 8: every good eclipsing pair VSX does not list, north and south, with Gaia's periods, the marks and
each star's word from nine catalogues and its verdict from TESS.

    .venv-gaia\\Scripts\\python tools/gaia_unlisted_release.py make --from FOLDER [--draft] [--doi DOI]   publish/drafts/unlisted-pairs-1.1/
    .venv-gaia\\Scripts\\python tools/gaia_unlisted_release.py check FOLDER                    the table and every count made again from FOLDER alone

The pairs are `gaia_unlisted_catalogues.py`'s (1,694 north, 1,898 south): single in Gaia's images, a good eclipse fit (global ranking 0.5 or more),
eclipses 0.1 mag deep or more, G 10.5 to 14, not in VSX. Their marks are `gaia_pairs_strange.py`'s; their catalogue verdicts
`gaia_unlisted_catalogues.py`'s rule (committed at 282e957 before any answer was read), worked out again here from the answers as VizieR gave them.

Version 1.1 is made from 1.0's frozen files (`--from` its folder; 1.0 was made at e6d7f5f into publish/drafts/unlisted-pairs) with one more:
Kostov and others' TESS quadruples (2022, VizieR J/ApJS/259/66/table1), as a tenth catalogue, matched by Gaia source id (its table gives
one), each pair's period judged by the same rule; kept as kostov.json. Nothing else of 1.0 is read again. A folder without kostov.json
(1.0's) is checked as before.
"""
import csv
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import gaia_north
import gaia_period_release as gpr

ROOT = Path(__file__).resolve().parent.parent
DATA = gaia_north.HERE.parent
FOLDER = ROOT / "publish" / "drafts" / "unlisted-pairs-1.1"
VERSION = "1.1"
FIRST_DOI = "10.5281/zenodo.25573242"                          # 1.0's
KOSTOV = "J/ApJS/259/66/table1"
KOSTOV_LABEL = "TESS quadruples (Kostov et al. 2022)"
CATALOGUES = {**gpr.CATALOGUES, KOSTOV: (KOSTOV_LABEL, "Per")}
SKIES = ("north", "south")
FROZEN = ("pairs.json", "marks.json", "catalogues.json", "tess.json")
TITLE = "{:,} Gaia DR4 eclipsing-binary candidates absent from VSX: catalogue cross-matches and TESS photometric assessments"
COLUMNS = ("sky", "gaia_dr4_source_id", "ra_deg", "dec_deg", "g_mag", "bp_rp", "parallax_mas", "gaia_eclipse_period_d", "gaia_eclipse_reference_time",
           "primary_depth_mag", "secondary_depth_mag", "secondary_phase", "global_ranking", "model_type", "marks", "gaia_orbit_solution",
           "gaia_orbit_period_d", "catalogue_verdict", "catalogues_listing", "catalogues_with_gaia_period", "tess_dips", "tess_verdict",
           "tess_candidate_period_d", "tess_period_test_p", "tess_period_test_scrambles_with_a_period", "tess_period_test_status")
AGREEING = "with Gaia's period, by"
KEPT = ("source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax", "eclipse")
LICENCES = """Whose each file is, and its terms

pairs.json, marks.json
    Rows of Gaia Data Release 4 (gaia_source, vari_eclipsing_binary, nss_two_body_orbit, nss_acceleration_astro, nss_masses) for the stars, and the
    marks worked out from them and from AllWISE (Cutri and others 2013): the rows ESA/Gaia/DPAC's, under CC BY-NC 3.0 IGO
    (https://www.cosmos.esa.int/web/gaia-users/license); the marks the author's, under CC BY 4.0.

tess.json
    Each star's TESS verdict, count of dips and own period, worked out by the author from MIT's Quick-Look Pipeline light curves of TESS's full-frame images
    (Huang and others 2020, MAST doi:10.17909/t9-r086-e880): the verdicts the author's, under CC BY 4.0.

catalogues.json
    Each star's answer from the nine catalogues, as VizieR's mirror at the Center for Astrophysics gave it. Not the author's: cite the
    catalogues' papers, as the release names them.

kostov.json
    Kostov and others' table of TESS quadruple candidates (2022, ApJS 259, 66), as VizieR's mirror at the Center for Astrophysics gave it.
    Not the author's: cite the paper.

unlisted_pairs.csv, results.json, report.md, the PDF
    The author's, under CC BY 4.0, but for Gaia's numbers in the table, under Gaia's terms above.

SignalSearchYoke-source-*.zip
    The project's code at the commit named, under its own licence (LICENSE in it).
"""


def number(x, form):
    return "" if x is None or x != x else format(x, form)


def held(sky):
    """The frozen inputs of one sky, from the project's records."""
    here = DATA / sky
    gaia_north.HERE = here
    import gaia_unlisted_catalogues as guc
    guc.HERE = here
    pairs = [{k: x[k] for k in KEPT} for x in guc.pairs()]
    marks = {x["source_id"]: {"marks": x["marks"], "orbit": x["orbit"]} for x in json.loads((here / "strange_pairs.json").read_text(encoding="utf-8"))["stars"]}
    answers = {x["source_id"]: (here / "period_catalogues" / f"{x['source_id']}.tsv").read_text(encoding="utf-8") for x in pairs}
    tess = json.loads((here / "unlisted_tess.json").read_text(encoding="utf-8"))["stars"]
    own = json.loads((here / "unlisted_tess_own_scrambles.json").read_text(encoding="utf-8"))["stars"]
    for s, v in own.items():                                   # TESS's own period, for the stars its second test reached (gaia_unlisted_tess_own.py scrambles)
        if "verdict" in v:
            tess[s] = {**tess[s], "own period": v["found"], "own verdict": v["verdict"], "own p": v["p"], "own hits": v["scrambles with a period"]}
    return pairs, {k: v for k, v in marks.items() if k in answers}, answers, {str(x["source_id"]): tess[str(x["source_id"])] for x in pairs}


def kostov_periods(text):
    """{Gaia source id: [each pair's period]} from Kostov and others' table as VizieR gave it (TIC, pair, Gaia, period, tab-separated)."""
    out = {}
    for line in text.splitlines():
        q = line.split("\t")
        if len(q) >= 4 and q[0].strip().isdigit() and q[2].strip().isdigit():
            try:
                out.setdefault(q[2].strip(), []).append(float(q[3]))
            except ValueError:
                continue
    return out


def tenth(period, verdict, listing, agreeing, theirs):
    """1.0's verdict with Kostov's table as a tenth catalogue: listed there, and agreeing where a pair's period is within AGREE of Gaia's,
    half it or twice it (gpr's rule)."""
    if theirs is None:
        return verdict, listing, agreeing
    listing = "; ".join(x for x in (listing, KOSTOV_LABEL) if x)
    fits = [q for q in theirs if any(abs(q * k - period) / period <= gpr.AGREE for k in (0.5, 1, 2))]
    if fits:
        agreeing = "; ".join(x for x in (agreeing, f"{KOSTOV_LABEL} {fits[0]:g}") if x)
        return "listed with Gaia's period", listing, agreeing
    if verdict in ("not found", "listed, period unavailable"):
        verdict = "listed, other period"
    return verdict, listing, agreeing


def table(pairs, marks, answers, tess, sky, kostov=None):
    rows = []
    for x in pairs:
        e = x["eclipse"]
        period = 1 / e["frequency"]
        star = {"tess_period_d": period}                       # judged's name for the period it compares with: here Gaia's
        verdict, listing, agreeing = gpr.judged(star, answers[x["source_id"]])
        if kostov is not None:
            verdict, listing, agreeing = tenth(period, verdict.replace("TESS's period", "Gaia's period"), listing, agreeing,
                                               kostov.get(str(x["source_id"])))
        m = marks.get(x["source_id"], {"marks": [], "orbit": None})
        orbit = m["orbit"] or {}
        rows.append({"sky": sky, "gaia_dr4_source_id": x["source_id"], "ra_deg": number(x["ra"], ".6f"), "dec_deg": number(x["dec"], ".6f"),
                     "g_mag": number(x["phot_g_mean_mag"], ".3f"), "bp_rp": number(x["bp_rp"], ".3f"), "parallax_mas": number(x["parallax"], ".4f"),
                     "gaia_eclipse_period_d": f"{period:.6f}", "gaia_eclipse_reference_time": number(e["reference_time"], ".5f"),
                     "primary_depth_mag": number(e["derived_primary_ecl_depth"], ".4f"), "secondary_depth_mag": number(e["derived_secondary_ecl_depth"], ".4f"),
                     "secondary_phase": number(e["derived_secondary_ecl_phase"], ".4f"), "global_ranking": number(e["global_ranking"], ".3f"),
                     "model_type": e["model_type"] or "", "marks": "; ".join(m["marks"]), "gaia_orbit_solution": orbit.get("type", ""),
                     "gaia_orbit_period_d": number(orbit.get("period"), ".4f"),
                     "catalogue_verdict": verdict.replace("TESS's period", "Gaia's period"), "catalogues_listing": listing,
                     "catalogues_with_gaia_period": agreeing, "tess_dips": tess[str(x["source_id"])].get("dips", ""),
                     "tess_verdict": tess[str(x["source_id"])]["verdict"].split(":")[0],
                     "tess_candidate_period_d": number(tess[str(x["source_id"])].get("own period"), ".6f"),
                     "tess_period_test_p": number(tess[str(x["source_id"])].get("own p"), ".2f"),
                     "tess_period_test_scrambles_with_a_period": tess[str(x["source_id"])].get("own hits", ""),
                     "tess_period_test_status": {"taken": "passed", "not taken": "failed"}.get(tess[str(x["source_id"])].get("own verdict"), "")})
    return rows


def summary(rows, cats=None):
    cats = cats or gpr.CATALOGUES
    out = {"pairs": len(rows)}
    for sky in SKIES:
        mine = [r for r in rows if r["sky"] == sky]
        out[sky] = {"pairs": len(mine),
                    "verdicts": {v: sum(r["catalogue_verdict"] == v for r in mine) for v in sorted({r["catalogue_verdict"] for r in rows})},
                    "with a mark": sum(bool(r["marks"]) for r in mine),
                    "tess": {v: sum(r["tess_verdict"] == v for r in mine) for v in sorted({r["tess_verdict"] for r in rows})},
                    "tess own": {v: sum(r["tess_period_test_status"] == v for r in mine) for v in ("passed", "failed")},
                    "listed by": {label: sum(label in r["catalogues_listing"].split("; ") for r in mine) for label, _ in cats.values()},
                    "with Gaia's period, by": {label: sum(any(x.startswith(label + " ") for x in r["catalogues_with_gaia_period"].split("; ")) for r in mine)
                                               for label, _ in cats.values()}}
    out["marks"] = {k: sum(k in r["marks"].split("; ") for r in rows) for k in sorted({k for r in rows for k in r["marks"].split("; ") if k})}
    return out


def as_csv(rows):
    text = io.StringIO()
    w = csv.DictWriter(text, COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return text.getvalue()


def sums(folder):
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(folder.iterdir()) if f.is_file() and f.name != "SHA256SUMS.txt"}


def from_folder(folder):
    """The frozen inputs by sky, and Kostov's periods (None for a folder without kostov.json, as 1.0's)."""
    got = [json.loads((folder / name).read_text(encoding="utf-8")) for name in FROZEN]
    k = folder / "kostov.json"
    kostov = kostov_periods(json.loads(k.read_text(encoding="utf-8"))["text"]) if k.exists() else None
    return {sky: tuple(g[sky] for g in got) for sky in SKIES}, kostov


def rows_of(got):
    inputs, kostov = got
    return [r for sky in SKIES for r in table(*inputs[sky], sky, kostov=kostov)]


def duplicates():
    """What the scan of MAST for sectors listed twice found (gaia_tess_duplicates.py), both skies: (stars, not read, with a sector twice)."""
    got = [json.loads((DATA / sky / "tess_duplicates.json").read_text(encoding="utf-8"))["tally"] for sky in SKIES]
    return tuple(sum(g[k] for g in got) for k in ("stars", "not read", "with a sector listed twice"))


def text(got, commit, draft, kostov_date=""):
    n, s = got["north"], got["south"]
    v = lambda sky, k: sky["verdicts"].get(k, 0)               # noqa: E731
    t = lambda sky, k: sky["tess"].get(k, 0)                   # noqa: E731
    tested = lambda sky: t(sky, "borne out") + t(sky, "not borne out") + t(sky, "not settled")  # noqa: E731
    found, other, none = "listed with Gaia's period", "listed, other period", "not found"
    cats = "; ".join(f"{label} (VizieR {cat})" for cat, (label, _) in gpr.CATALOGUES.items())
    by = lambda sky: ", ".join(f"{label} {sky['listed by'][label]} ({sky[AGREEING][label]} with Gaia's period)"  # noqa: E731
                               for _, (label, _c) in CATALOGUES.items() if sky["listed by"][label])
    silent = [label for _, (label, _c) in gpr.CATALOGUES.items() if not n["listed by"][label] and not s["listed by"][label]]
    kn, ks = n["listed by"][KOSTOV_LABEL], s["listed by"][KOSTOV_LABEL]
    marks = ", ".join(f"{k} {c}" for k, c in got["marks"].items())
    dup = duplicates()
    banner = "**DRAFT, not for citing: for review only.**\n\n" if draft else ""
    return f"""{banner}## What this is

A table of {got["pairs"]:,} eclipsing binary stars from Gaia Data Release 4's catalogue of eclipsing binaries (vari_eclipsing_binary) that VSX, the
International Variable Star Index, does not list: {n["pairs"]:,} in the northern sky and {s["pairs"]:,} in the southern (split at declination −5°),
with Gaia's eclipse periods, the marks the project gave them, and each star's word from ten catalogues of variable and eclipsing stars.

They come from a search of Gaia's whole sky for stars of G 10.5 to 14 that Gaia sees as single in its images, whose eclipse fit Gaia ranks 0.5 or
better (global_ranking) and whose deeper eclipse is 0.1 mag or more, and that are not in VSX. That is a selection: their number says nothing of how
many eclipsing binaries VSX lacks at large. The stars and their periods are Gaia's; what this release adds is the cross-matches and TESS's word
on each, not new discoveries: thousands of Gaia's candidates are not thereby newly found stars.

## Other catalogues

Each star was asked of nine catalogues within {gpr.RADIUS:g}″ of Gaia's position through VizieR's mirror at the Center for Astrophysics (23 December
2026), by a rule committed before any answer was read (the project's commit 282e957): {cats}. A catalogue's period agrees if it is within 1% of
Gaia's eclipse period, half it or twice it, as an eclipsing binary's period is often given at one or the other.

Version 1.1 adds a tenth: Kostov and others' TESS quadruple candidates (2022, VizieR {KOSTOV}), two eclipsing pairs seen in one TESS light
curve, missed in 1.0. It is matched by the Gaia source id its table gives, not by position, and each of its two pairs' periods is judged by
the same rule. It lists {kn} of the northern stars and {ks} of the southern; nothing else in the release is changed.

| | North | South |
|---|---|---|
| Listed with Gaia's period | {v(n, found):,} | {v(s, found):,} |
| Listed, with another period only | {v(n, other):,} | {v(s, other):,} |
| Listed, with no period given | {v(n, "listed, period unavailable"):,} | {v(s, "listed, period unavailable"):,} |
| In none of the ten | {v(n, none):,} | {v(s, none):,} |
| Reply not complete | {v(n, "query failed or incomplete"):,} | {v(s, "query failed or incomplete"):,} |

In the north: {by(n)}. In the south: {by(s)}. {", ".join(silent)} list none of them. Each of these catalogues' queries was checked at a star of
its own and found it, so these are absences: stars of G 10.5 to 14 are mostly too bright for ZTF and CRTS, and those bright enough for GCVS and
ASAS-3 are mostly in VSX already, which these were chosen not to be.

So {v(n, none) + v(s, none):,} of the {got["pairs"]:,} have no entry in any of the ten, and {got["pairs"] - v(n, found) - v(s, found):,} none with Gaia's period.
That a star is not in these lists does not make it new: SIMBAD did not answer at the time, and catalogues not read here may hold some. Where ATLAS's
period does not agree, it is given as ATLAS gives it; this release does not say which is right.

## TESS

Each star's Gaia eclipse period was put to TESS by a test committed before any of this light was read (the project's commit 1c00536,
`tools/gaia_unlisted_tess.py`). Dips were found in MIT's quick-look light curves of every TESS sector (hourly medians; a dip is 2 hours or more in a
row, more than 5 times the hour-to-hour scatter and 0.02 mag below the usual), and a period keeps them when every dip falls within 0.02 of two phases.
Gaia's period P is **borne out** when P or 2P keeps the dips and none of 0.97P, 1.03P, 1.94P or 2.06P does; **not borne out** when neither P nor
2P keeps them; **not settled** when a period 3% off keeps them too; **not testable** with fewer than 4 dips or no light.

| | North | South |
|---|---|---|
| Borne out | {t(n, "borne out"):,} | {t(s, "borne out"):,} |
| Not borne out | {t(n, "not borne out"):,} | {t(s, "not borne out"):,} |
| Not settled | {t(n, "not settled"):,} | {t(s, "not settled"):,} |
| Not testable | {t(n, "not testable"):,} | {t(s, "not testable"):,} |
| Not read | {t(n, "not read"):,} | {t(s, "not read"):,} |

So of the {tested(n) + tested(s):,} testable, Gaia's period is borne out for {t(n, "borne out") + t(s, "borne out"):,}. "Not borne out" is strict: one
stray dip, a neighbour's eclipses in TESS's large pixels, or a period off by a small part of a per cent over TESS's years fails it. It says TESS's
dips do not keep Gaia's period exactly, not that the period is wrong, and gives no period of its own. A TESS sector that MAST lists twice would
have its dips counted twice: asked again on 23 December 2026 (`tools/gaia_tess_duplicates.py`), MAST listed a sector twice for {dup[2]} of the
{dup[0] - dup[1]:,} stars it answered for ({dup[1]} not answered), and the TESS loader now keeps one product a sector.

### A candidate period from TESS's dips, exploratory

For the stars not borne out with 8 dips or more, the longest period from 0.2 to 50 days that keeps every dip was searched for blind
(`tools/gaia_unlisted_tess_own.py`, fixed before it ran at the project's commit 5d7f9e6), against the same search on the star's dips scrambled
once, each dip moved to a time drawn evenly within its own run of TESS light. That test failed as fixed: the scrambled dips found a period too
often (10% to 64% by number of dips, against the 5% allowed), so no period was taken from it. A second test was fixed after that failure, and
after the false rate by number of dips had been seen, before any of its scrambles was run (commit c8162d5): each star a period was found for has
its dips scrambled 19 more times, and the test is **passed** only if no scramble finds one (p 0.05). This is not blind to the data, as the first was.

| | North | South |
|---|---|---|
| Passed | {n["tess own"]["passed"]:,} | {s["tess own"]["passed"]:,} |
| Failed | {n["tess own"]["failed"]:,} | {s["tess own"]["failed"]:,} |

These are candidate periods of the dips' recurrence, given as exploratory evidence, not established periods. p 0.05 is each star's own: across this
many stars it is not a 5% rate of false ones among those passed, and up to 5% of all those searched may pass by chance. The scrambles move each dip
evenly between the first and last dips of its run of TESS light, gaps included, not only to times TESS was watching, so the test's chance is not
exactly that of TESS's real coverage. The longest period that keeps every dip need not be the star's: it may be a multiple, or a neighbour's in TESS's
21″ pixels. And the second run checked that the light read again gave the same number of dips, not the same times. The columns give the candidate
period for every star the search found one for, its p, how many of the 19 scrambles found a period, and whether it passed.

## The marks

Six marks were looked for (`tools/gaia_pairs_strange.py`): Gaia's orbit from velocities or motion on the sky at a period no simple ratio of the
eclipses' ("orbit disagrees"); a path on the sky that bends ("path bent"); a companion at least as heavy as the star and too faint to see ("heavy
dark companion"); infrared that no star of that colour has ("infrared excess"); light that does more than eclipse ("light does more"); and eclipses
more than 50 days apart ("long period", not strange by itself, marked so the strange among them are seen). Counts over both skies: {marks}; none has the heavy dark companion. {n["with a mark"] + s["with a mark"]:,} stars have one or more. A mark is a reason to look, not a finding: of the stars whose disagreeing
orbit came from velocities, TESS showed Gaia's eclipse period wrong for 174 of the 346 tested and the eclipses' period right for 10 (the project's release
of those 174).

## The table

`unlisted_pairs.csv`, one row a star: sky; gaia_dr4_source_id; ra_deg, dec_deg (epoch 2016.0); g_mag; bp_rp; parallax_mas; gaia_eclipse_period_d
(1 / vari_eclipsing_binary's frequency); gaia_eclipse_reference_time (Gaia's, in BJD − 2455197.5); primary_depth_mag, secondary_depth_mag,
secondary_phase, global_ranking and model_type (Gaia's); marks (separated by "; "); gaia_orbit_solution and gaia_orbit_period_d (nss_two_body_orbit,
for the marked); catalogue_verdict ("listed with Gaia's period", "listed, other period", "listed, period unavailable", "not found" or "query failed or
incomplete"); catalogues_listing; catalogues_with_gaia_period
(each catalogue with the period it gives); tess_dips (the dips found, empty where no light was read); tess_verdict; tess_candidate_period_d (the longest
period that keeps every dip, exploratory); tess_period_test_p; tess_period_test_scrambles_with_a_period (of 19); tess_period_test_status ("passed" or
"failed"; empty where the second test did not reach the star).

## Files

- `unlisted_pairs.csv`: the table. `results.json`: its counts.
- `pairs.json`: Gaia DR4's rows for the stars, by sky, as the table was made from them. `marks.json`: the marked stars' marks and orbits.
- `catalogues.json`: each star's answer from the nine catalogues of 1.0, as VizieR gave it, by sky. `kostov.json`: Kostov and others' table,
  the tenth, as VizieR gave it on {kostov_date}.
- `tess.json`: each star's TESS verdict and dips, as `tools/gaia_unlisted_tess.py` gave them, and its own period and verdict where
  `tools/gaia_unlisted_tess_own.py scrambles` reached it, by sky.
- `LICENCES.txt`: whose each file is.
- `SignalSearchYoke-source-{commit[:7]}.zip`: the code at commit {commit} of <https://github.com/Ryan-Clinton/SignalSearchYoke>.
  `python tools/gaia_unlisted_release.py check FOLDER` makes the table and every count again from this folder's files alone.
"""


def kostov_text():
    """Kostov and others' table, as VizieR's mirror gives it now: (the text, the date)."""
    import catalogues
    got = catalogues.vizier({"-source": KOSTOV, "-out.max": 1000, "-out": "TIC,m_TIC,Gaia,Per"}, timeout=(20, 180))[0]
    if not kostov_periods(got):
        raise SystemExit("VizieR gave no rows of Kostov and others' table")
    return got, str(date.today())


def make(argv):
    import report_publish
    if subprocess.run(["git", "status", "--porcelain", "--", "tools"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip():
        raise SystemExit("commit tools/ first: the release names the commit it was made with")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()[:12]
    draft = "--draft" in argv
    doi = argv[argv.index("--doi") + 1] if "--doi" in argv else None
    if "--from" not in argv:
        raise SystemExit("make --from FOLDER: 1.1 is made from 1.0's frozen files")
    source = Path(argv[argv.index("--from") + 1])
    kostov, when = kostov_text()
    shutil.rmtree(FOLDER, ignore_errors=True)
    FOLDER.mkdir(parents=True)
    for name in FROZEN:
        shutil.copyfile(source / name, FOLDER / name)
    (FOLDER / "kostov.json").write_text(json.dumps({"source": f"VizieR {KOSTOV}, the mirror at the Center for Astrophysics", "date": when,
                                                    "text": kostov}, indent=1) + "\n", encoding="utf-8", newline="\n")
    rows = rows_of(from_folder(FOLDER))
    got = summary(rows, CATALOGUES)
    (FOLDER / "unlisted_pairs.csv").write_text(as_csv(rows), encoding="utf-8", newline="\n")
    (FOLDER / "results.json").write_text(json.dumps({"commit": commit, **got}, indent=1) + "\n", encoding="utf-8", newline="\n")
    (FOLDER / "LICENCES.txt").write_text(LICENCES, encoding="utf-8", newline="\n")
    body = text(got, commit, draft, when)
    title = TITLE.format(got["pairs"])
    pdf = f"release-v{VERSION}.pdf"
    blurb = f"{got['pairs']:,} eclipsing binaries from Gaia DR4 that VSX does not list, with Gaia's periods and each star's word from ten catalogues."
    head = ["+++", f'title = "{title}"', f'summary = "{blurb}"', f'version = "{VERSION}"', f"date = {date.today()}", f'commit = "{commit}"', f'pdf = "{pdf}"',
            *([f'doi = "{doi}"'] if doi else []), 'based_on = ["https://gea.esac.esa.int/archive/", "https://vizier.cfa.harvard.edu/"]', "",
            "[[revisions]]", 'version = "1.0"', "date = 2026-12-23", 'note = "First version."', 'pdf = "release-v1.0.pdf"', f'doi = "{FIRST_DOI}"', "",
            "[[revisions]]", f'version = "{VERSION}"', f"date = {date.today()}",
            'note = "Kostov and others\' TESS quadruple candidates (2022) added as a tenth catalogue, matched by Gaia id; nothing else changed."',
            f'pdf = "{pdf}"', *([f'doi = "{doi}"'] if doi else []), "+++", ""]
    (FOLDER / "report.md").write_text("\n".join(head) + body, encoding="utf-8", newline="\n")
    report_publish.TITLE = title
    plain = re.sub(r"<(https?://[^>]+)>", r"\1", body)
    report_publish.pdf(f"# {title}\n\nRyan Clinton, independent researcher. Version {VERSION}, {date.today():%d %B %Y}.{f' doi:{doi}.' if doi else ''}\n\n{plain}",
                       [], FOLDER / pdf)
    subprocess.run(["git", "archive", "--format=zip", f"--prefix=SignalSearchYoke-source-{commit[:7]}/", "-o", str(FOLDER / f"SignalSearchYoke-source-{commit[:7]}.zip"),
                    commit], cwd=ROOT, check=True)
    (FOLDER / "SHA256SUMS.txt").write_text("".join(f"{h}  {n}\n" for n, h in sums(FOLDER).items()), encoding="utf-8", newline="\n")
    print(FOLDER)
    print(json.dumps(got, indent=1))


def check(folder):
    kept = dict(reversed(line.split("  ")) for line in (folder / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines())
    if kept != sums(folder):
        raise SystemExit("the files are not those of SHA256SUMS.txt")
    rows = rows_of(from_folder(folder))
    if as_csv(rows) != (folder / "unlisted_pairs.csv").read_text(encoding="utf-8"):
        raise SystemExit("made again, the table differs from unlisted_pairs.csv")
    results = json.loads((folder / "results.json").read_text(encoding="utf-8"))
    cats = CATALOGUES if (folder / "kostov.json").exists() else gpr.CATALOGUES
    if {k: v for k, v in results.items() if k != "commit"} != json.loads(json.dumps(summary(rows, cats))):
        raise SystemExit("made again, the counts differ from results.json")
    print("checksums right; the table and every count came out the same")


if __name__ == "__main__":
    if sys.argv[1:2] == ["make"]:
        make(sys.argv[2:])
    elif sys.argv[1:2] == ["check"] and len(sys.argv) == 3:
        check(Path(sys.argv[2]))
    else:
        raise SystemExit(__doc__)
