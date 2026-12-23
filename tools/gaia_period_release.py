"""The table of the unlisted eclipsing pairs whose Gaia eclipse period TESS's light does not keep and their velocity orbit's does, both skies (publishing queue item 3).

    .venv-gaia\\Scripts\\python tools/gaia_period_release.py              data/analysis/gaia_overlap/north/period_release.csv and .json
    .venv-gaia\\Scripts\\python tools/gaia_period_release.py catalogues   asks the catalogues first (north/period_catalogues/, one file a star)
    .venv-gaia\\Scripts\\python tools/gaia_period_release.py make [--draft] [--doi DOI]
                                        publish/drafts/gaia-periods/: both skies' table, the records it is made from, the release text, its PDF,
                                        the source at the commit and checksums
    .venv-gaia\\Scripts\\python tools/gaia_period_release.py check FOLDER  the table and every count made again from the folder's files alone

Made from the records, nothing measured again: `north/pairs_periods.json` (`gaia_pairs_periods.py`: TESS's dips keep the orbit's period and
not the eclipses' for 68) and `north/pairs_timed.json` (`gaia_pairs_timed.py`: of those left not settled, the eclipse fit times 19 at the
orbit's period or twice it and at neither of the eclipses'). Gaia's numbers are from `north/picked.json` and the orbit table already held.

A pair is **near a simple ratio** when Gaia's eclipse period is within 3% of p/q times the orbit's, p and q 1 to 3 and p/q not 1 (the rule
of gaia-everyone.md, 22 December 2026). The 87 are a selected sample, the unlisted pairs whose orbit Gaia fitted from velocities: their
share says nothing of Gaia's eclipsing pairs at large.

**Other catalogues**, the rule fixed on 23 December 2026 before any was read for these stars. Each star is asked of CATALOGUES (VizieR, through
its Harvard mirror), within RADIUS of Gaia's place. A catalogue lists a star if any row is that near; the nearest row is kept. Its period
**agrees with TESS's** if it is within 1% of TESS's period, half it or twice it (eclipsing pairs are often listed at half); **agrees with
Gaia's eclipses** the same way with Gaia's eclipse period; otherwise it is **another period**, or **no period** where the row gives none.
Each star's verdict: **listed with TESS's period** if any catalogue agrees with TESS's; else **listed, other period** if a catalogue gives a
period; else **listed, period unavailable** if one lists it with none; else **not found**; and **query failed or incomplete** where VizieR's reply
does not say every catalogue was examined without error (`answered`; added 23 December 2026, when every reply held passed it). Only a star not found adds a period no catalogue held; a star listed with TESS's period was known, and only Gaia's fit is
put right.
"""
import csv
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import time
from datetime import date
from fractions import Fraction
from pathlib import Path

import requests

import numpy as np

import gaia_everyone as ge
import gaia_north

HERE = gaia_north.HERE
NEAR = 0.03
RATIOS = sorted({Fraction(p, q) for p in (1, 2, 3) for q in (1, 2, 3)} - {Fraction(1)})
WRONG = "Gaia's eclipse period wrong"
COLUMNS = ("sky", "gaia_dr4_source_id", "ra_deg", "dec_deg", "g_mag", "bp_rp", "gaia_eclipse_period_d", "gaia_orbit_solution", "gaia_orbit_period_d",
           "tess_test", "tess_evidence", "tess_period_d", "tess_period_other_d", "tess_period_status", "tess_dips_or_eclipses", "tess_sectors", "tess_other_periods_keeping",
           "eclipse_to_orbit_ratio", "near_simple_ratio", "catalogue_verdict", "catalogues_listing", "catalogues_with_tess_period")
MIRROR = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
RADIUS = 3.0         # arcseconds
CATALOGUES = {"B/vsx/vsx": ("VSX", "Period"), "B/gcvs/gcvs_cat": ("GCVS", "Period"), "II/366/catv2021": ("ASAS-SN", "Per"),
              "J/ApJS/249/18/table2": ("ZTF (Chen et al. 2020)", "Per"), "J/ApJS/258/16/tess-ebs": ("TESS EBs (Prsa et al. 2022)", "Per"),
              "J/AJ/156/241/table4": ("ATLAS (Heinze et al. 2018)", "fp-LSper"), "J/ApJS/237/28/table2": ("WISE (Chen et al. 2018)", "Per"),
              "II/264/asas3": ("ASAS-3", "Per"), "J/ApJS/213/9/table3": ("CRTS (Drake et al. 2014)", "Per")}
AGREE = 0.01
ROOT = Path(__file__).resolve().parent.parent
FOLDER = ROOT / "publish" / "drafts" / "gaia-periods"
VERSION = "1.0"
TITLE = "{} candidate corrections to Gaia DR4 eclipsing-binary periods from TESS photometry"
LICENCES = """Whose each file is, and its terms

gaia.json
    Rows of Gaia Data Release 4 for the stars (gaia_source, vari_eclipsing_binary and nss_two_body_orbit): ESA/Gaia/DPAC, under CC BY-NC 3.0
    IGO (https://www.cosmos.esa.int/web/gaia-users/license).

tess_periods.json, tess_timed.json
    Worked out here from MIT's Quick-Look Pipeline light curves from TESS (Huang and others 2020; Kunimoto and others 2021;
    doi:10.17909/t9-r086-e880), as served by MAST. The author's, under CC BY 4.0.

catalogues.json
    Each star's answer from the nine catalogues, as VizieR's mirror at the Center for Astrophysics gave it. Not the author's: cite the
    catalogues' papers, as the release names them.

period_release.csv, results.json, report.md, the PDF
    The author's, under CC BY 4.0, but for Gaia's numbers in the table (its places, magnitudes, colours and periods), under Gaia's terms above.

SignalSearchYoke-source-*.zip
    The project's code at the commit named, under its own licence (LICENSE in it).
"""


def other_periods(times, period, tries=400, seed=20261223):
    """The share of periods from 0.5 to 2.5 times the orbit's, P and 2P left out (within 3%), that keep the dips as well: how specific the dips
    are to P. Near 0, few periods would pass; large, the dips are too few or too close together for the test to single P out."""
    from gaia_pairs_periods import keeps
    rng = np.random.default_rng(seed)
    q = rng.uniform(0.5, 2.5, tries) * period
    q = q[(np.abs(q / period - 1) > 0.03) & (np.abs(q / (2 * period) - 1) > 0.03)]
    return float(np.mean([keeps(times, x) for x in q]))


def near(ratio):
    hits = [f for f in RATIOS if abs(ratio - float(f)) <= NEAR * float(f)]
    return f"{hits[0].numerator}:{hits[0].denominator}" if hits else ""


def blocks(text):
    """{catalogue: [row dicts]} from VizieR's tab-separated answer of several tables."""
    out, name, head, ruled = {}, None, None, False
    for line in text.splitlines():
        if line.startswith("#Name: "):
            name, head, ruled = line[7:].strip(), None, False
        elif name and not line.startswith("#") and line.strip():
            if head is None:
                head = line.split("\t")
            elif not ruled:             # the units line, then the dashes under it
                ruled = set(line.strip()) <= set("- \t")
            else:
                out.setdefault(name, []).append(dict(zip(head, line.split("\t"))))
    return out


def ask(star):
    """One star's answer from every catalogue as VizieR gave it, kept so it is asked once."""
    path = HERE / "period_catalogues" / f"{star['gaia_dr4_source_id']}.tsv"
    if not path.exists():
        params = [("-source", " ".join(CATALOGUES)), ("-c", f"{star['ra_deg']} {star['dec_deg']:+}"), ("-c.rs", RADIUS),
                  ("-out.add", "_r"), ("-out.max", 50), ("-out", "_r"), *[("-out", c) for c in sorted({c for _, c in CATALOGUES.values()})]]
        for attempt in range(4):
            try:
                r = requests.get(MIRROR, params=params, timeout=90)
                r.raise_for_status()
                break
            except requests.RequestException:
                if attempt == 3:
                    raise
                time.sleep(20)
        path.parent.mkdir(exist_ok=True)
        path.write_text(r.text, encoding="utf-8")
    return path.read_text(encoding="utf-8")


def agrees(period, target):
    """The factor (1, 0.5 or 2) at which a catalogue's period agrees with the target, or None."""
    return next((f for f in (1, 0.5, 2) if abs(period - f * target) <= AGREE * f * target), None)


def answered(answer):
    """Whether VizieR's reply says the query went through for every catalogue: no error or overflow, and all of CATALOGUES examined
    (VizieR answers a failed query with a page that looks like an empty one)."""
    from gaia_known import failed
    got = re.search(r"CatalogsExamined=(\d+)", answer)
    return "#INFO" in answer and not failed(answer) and bool(got) and int(got.group(1)) == len(CATALOGUES)


def judged(star, answer):
    if not answered(answer):
        return "query failed or incomplete", "", ""
    found, listing, with_tess, numbered = blocks(answer), [], [], False
    for cat, (label, column) in CATALOGUES.items():
        got = found.get(cat)
        if not got:
            continue
        row = min(got, key=lambda x: float(x.get("_r") or 99))
        listing.append(label)
        try:
            period = float(row.get(column) or "nan")
        except ValueError:
            period = float("nan")
        numbered = numbered or period == period
        f = agrees(period, star["tess_period_d"]) if period == period else None
        if f:
            with_tess.append(f"{label} {period:g}" + {1: "", 0.5: " (half)", 2: " (twice)"}[f])
    verdict = ("listed with TESS's period" if with_tess else "listed, other period" if numbered else "listed, period unavailable" if listing
               else "not found")
    return verdict, "; ".join(listing), "; ".join(with_tess)


def chosen(periods, timed):
    """The 87, by Gaia number: (number, which TESS test found Gaia's eclipse period wrong)."""
    got = [(s, "dips keep the orbit's period") for s, v in periods.items() if v["verdict"] == WRONG]
    got += [(s, "eclipses timed at the orbit's period") for s, v in timed.items() if v["verdict"] == WRONG]
    return sorted(got, key=lambda x: int(x[0]))


def table(periods, timed, gaia, answers, sky):
    """The rows of one sky, from the two TESS records, Gaia's rows for the stars and the catalogues' answers (None where not asked)."""
    out = []
    for s, test in chosen(periods, timed):
        x, p = gaia[s], periods[s]
        if test.startswith("eclipses"):
            fits = timed[s]["tried"]
            kept = [fits[name] for name in ("orbit", "twice the orbit") if fits.get(name)]     # each fit that times the eclipses
            first = min(kept, key=lambda f: f["reduced chi squared"])
            periods_kept, count, sectors = [f["period"] for f in kept], first["eclipses"], timed[s].get("sectors", [])
            evidence = "period fitted from eclipse timings"
            specific = ""
        else:
            each = p["each keeps"]
            periods_kept = [q for name, q in (("orbit", p["orbit period"]), ("twice the orbit", 2 * p["orbit period"])) if each[name]]
            count, sectors, evidence = p["dips"], p.get("sectors", []), "period supported by dips"
            specific = round(other_periods(p["dip times"], p["orbit period"]), 3)
        one = periods_kept[0] if len(periods_kept) == 1 or not test.startswith("eclipses") else first["period"]
        other = [q for q in periods_kept if q != one]
        ratio = p["eclipse period"] / p["orbit period"]
        row = {"sky": sky, "gaia_dr4_source_id": s, "ra_deg": round(x["ra"], 6), "dec_deg": round(x["dec"], 6), "g_mag": round(x["phot_g_mean_mag"], 3),
               "bp_rp": None if x["bp_rp"] is None else round(x["bp_rp"], 3), "gaia_eclipse_period_d": round(p["eclipse period"], 5),
               "gaia_orbit_solution": x["orbit_solution_type"], "gaia_orbit_period_d": round(p["orbit period"], 5),
               "tess_test": test, "tess_evidence": evidence, "tess_period_d": round(one, 5), "tess_period_other_d": round(other[0], 5) if other else "",
               "tess_period_status": "P or 2P: both keep them" if other else "unique of the orbit's P and 2P", "tess_dips_or_eclipses": count,
               "tess_sectors": " ".join(map(str, sectors)), "tess_other_periods_keeping": specific,
               "eclipse_to_orbit_ratio": round(ratio, 4), "near_simple_ratio": near(ratio)}
        row["catalogue_verdict"], row["catalogues_listing"], row["catalogues_with_tess_period"] = \
            judged(row, answers[s]) if answers is not None else ("not asked", "", "")
        out.append(row)
    return out


def summary(rows):
    if len({r["sky"] for r in rows}) > 1:
        return {"pairs": len(rows), "by sky": {sky: summary([r for r in rows if r["sky"] == sky]) for sky in sorted({r["sky"] for r in rows})},
                "catalogues": {v: sum(r["catalogue_verdict"] == v for r in rows) for v in sorted({r["catalogue_verdict"] for r in rows})},
                "near a simple ratio": sum(bool(r["near_simple_ratio"]) for r in rows),
                "both P and 2P": sum(bool(r["tess_period_other_d"]) for r in rows),
                "weakly specific": [r["gaia_dr4_source_id"] for r in rows if r["tess_other_periods_keeping"] != "" and r["tess_other_periods_keeping"] > 0.05]}
    by = {t: [r for r in rows if r["tess_test"] == t] for t in sorted({r["tess_test"] for r in rows})}
    return {"pairs": len(rows), **{t: {"pairs": len(v), "near a simple ratio": sum(bool(r["near_simple_ratio"]) for r in v)} for t, v in by.items()},
            "ratios": {f: sum(r["near_simple_ratio"] == f for r in rows) for f in sorted({r["near_simple_ratio"] for r in rows} - {""})},
            "catalogues": {v: sum(r["catalogue_verdict"] == v for r in rows) for v in sorted({r["catalogue_verdict"] for r in rows})},
            "listed by": {label: sum(label in r["catalogues_listing"].split("; ") for r in rows) for label, _ in CATALOGUES.values()}}


def as_csv(rows):
    text = io.StringIO()
    w = csv.DictWriter(text, COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return text.getvalue()


def held(asking, sky=None):
    """The inputs from the records already held, of one sky (that of SSY_SKY if none is named): the two TESS records cut to the stars
    whose Gaia eclipse period is wrong, Gaia's rows for them, and the catalogues' answers."""
    global HERE
    ge.northern()
    if sky:
        HERE = ge.HERE = gaia_north.OUT / sky
    periods = json.loads((HERE / "pairs_periods.json").read_text(encoding="utf-8"))["stars"]
    timed = json.loads((HERE / "pairs_timed.json").read_text(encoding="utf-8"))["stars"]
    stars = [s for s, _ in chosen(periods, timed)]
    picked = {x["source_id"]: x for x in json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"]}
    orbit, _ = ge.joined(np.array([int(s) for s in stars]), "orbit", ("solution_type", "period"))
    keep = ("source_id", "ra", "dec", "phot_g_mean_mag", "bp_rp", "parallax", "ruwe", "phot_variable_best_class", "eclipse")
    gaia = {s: {k: picked[s][k] for k in keep} | {"orbit_solution_type": str(orbit["solution_type"][k]), "orbit_period": float(orbit["period"][k])}
            for k, s in enumerate(stars)}
    periods = {s: periods[s] for s in stars if s in periods and periods[s]["verdict"] == WRONG} | \
              {s: periods[s] for s in stars if s in timed}          # the 19's own first verdicts, which give Gaia's two periods
    timed = {s: timed[s] for s in stars if s in timed and timed[s]["verdict"] == WRONG}
    answers = None
    if asking or (HERE / "period_catalogues").exists():
        answers = {}
        for k, s in enumerate(stars):
            answers[s] = ask({"gaia_dr4_source_id": s, "ra_deg": round(gaia[s]["ra"], 6), "dec_deg": round(gaia[s]["dec"], 6)})
            if asking:
                print(k + 1, s, flush=True)
    return periods, timed, gaia, answers


def main(argv):
    periods, timed, gaia, answers = held("catalogues" in argv)
    rows = table(periods, timed, gaia, answers, HERE.name)
    (HERE / "period_release.csv").write_text(as_csv(rows), encoding="utf-8")
    got = summary(rows)
    (HERE / "period_release.json").write_text(json.dumps({"summary": got, "stars": rows}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(got, indent=1))


def text(got, rows, commit, draft):
    """The release's words, every number from the table."""
    n, s = got["by sky"]["north"], got["by sky"]["south"]
    near = [r for r in rows if r["near_simple_ratio"]]
    known = [r for r in rows if r["catalogue_verdict"] == "listed with TESS's period"]
    other = [r for r in rows if r["catalogue_verdict"] == "listed, other period"]
    none = got["catalogues"].get("not found", 0)
    ratios = ", ".join(f"{k} at {f}" for f, k in sorted({f: sum(r["near_simple_ratio"] == f for r in rows) for f in {r["near_simple_ratio"] for r in near}}.items()))
    other_where = sorted({c for r in other for c in r["catalogues_listing"].split("; ")})
    banner = "**DRAFT, not for citing: for review only.**\n\n" if draft else ""
    cats = "; ".join(f"{label} (VizieR {cat})" for cat, (label, _) in CATALOGUES.items())
    test = lambda sky, name: sky[name]["pairs"]          # noqa: E731
    return f"""{banner}## What this is

A table of {got["pairs"]} candidate corrections to the eclipse period in Gaia Data Release 4's catalogue of eclipsing binaries
(vari_eclipsing_binary): stars whose TESS light keeps the period of Gaia's own orbit from velocities, or twice it, and not Gaia's eclipse period,
with that period: {n["pairs"]} in the northern sky and {s["pairs"]} in the
southern. For each, Gaia also fitted an orbit from the star's own velocities, or from its velocities and motion on the sky together (nss_two_body_orbit),
made without its light. TESS's eclipses keep that orbit's period, or twice it, and not Gaia's eclipse period. None of the {got["pairs"]} is in VSX, the
International Variable Star Index.

The {got["pairs"]} are a selected sample, and their number says nothing of how often Gaia's eclipse periods are wrong at large. They come from a search
of Gaia's whole sky (G 10.5 to 14; the north and south split at declination −5°, searched alike) for eclipsing binaries single in Gaia's images, with a
good eclipse fit (global ranking 0.5 or more) and eclipses 0.1 mag deep or more, not in VSX, whose velocity orbit's period is not within 2% of 1/3, 1/2,
1, 2 or 3 times the eclipse period. TESS was asked of each such star whose orbit came from velocities.

## How TESS decided

Two tests, each committed to the project's repository before any TESS light was read for it, and run unchanged on both skies:

1. **Which period TESS's dips keep** (`tools/gaia_pairs_periods.py`, commit 77eafe2). Dips found in hourly medians of MIT's Quick-Look Pipeline
   light (QLP) are folded at the orbit's period and at the eclipse period; a period keeps the dips if they fall at one or two phases of it. The
   orbit's period keeps them and the eclipse period does not for {test(n, "dips keep the orbit's period")} northern stars and {test(s, "dips keep the orbit's period")} southern.
2. **Eclipses timed at each period** (`tools/gaia_pairs_timed.py`, commit 95dc035), for those the first test left unsettled. The eclipses are fitted
   in QLP's light at the orbit's period and twice it, and at the eclipse period and twice it; a period times them if the fit holds 3 eclipses or
   more, ends within 0.1% of where it started, and its times scatter about it within 3 times their errors. The orbit's period or twice it times
   them and neither of the eclipse period's does for {test(n, "eclipses timed at the orbit's period")} more in the north and {test(s, "eclipses timed at the orbit's period")} in the south.

For those of the first test, tess_period_d is Gaia's orbit period P or twice it, whichever keeps TESS's dips; it is not measured afresh. For those
of the second, it is the period the eclipse fit found at P or 2P. Where both P and 2P keep the dips, or both fits time the eclipses, the column
tess_period_status says so and tess_period_other_d gives the other: {got["both P and 2P"]} of the {got["pairs"]}. TESS's light alone does not tell
those apart (two like eclipses a turn at 2P look like one at P).

**How sure.** Each row is a candidate correction supported by TESS, not a definitive period. The first test's rows are *period supported*: the dips
fall on the orbit's period, which came from Gaia's velocities, independently of the light. The second test's are *period fitted*: the eclipses are
timed at it. How specific the dips are to the period is given for the first test's rows (tess_other_periods_keeping: the share of periods from
0.5 to 2.5 times the orbit's, P and 2P aside, that keep the dips too; worked out after the review, not part of the test as fixed). For most it is 0;
for {len(got["weakly specific"])} it is over 5%, so their dips, mostly 4 or few sectors, single the period out only weakly: {", ".join(got["weakly specific"])}.
For none has it been checked in TESS's pixels that the dips are this star's and not a neighbour's (TESS's pixels are 21″ wide), nor that
every eclipse due was seen; a neighbour's eclipses, or a period that is a harmonic of the true one, would pass these tests. The dip times, the sectors
and each test's answer at every period tried are in the release, so any row can be looked at again without reading TESS afresh.

## Simple ratios

Gaia's eclipse period is within 3% of p/q times the orbit's (p and q 1 to 3, p/q not 1) for {len(near)} of the {got["pairs"]} ({sum(n["ratios"].values())} northern,
{sum(s["ratios"].values())} southern): {ratios}. Those may be aliases of a true period in Gaia's fit. The other {got["pairs"] - len(near)} are at no simple ratio.

## Other catalogues

Each star was asked of nine catalogues within {RADIUS:g}″ of Gaia's position through VizieR's mirror at the Center for Astrophysics (23 December
2026), by a rule committed before any answer was read (commit ce646e4): {cats}. A catalogue's period agrees with TESS's if it is within 1% of
TESS's period, half it or twice it (a broad screen: the table marks which). A reply counts only if it says every catalogue was examined without error.

- {none} of the {got["pairs"]} are in none of the nine.
- {len(known)} are listed with TESS's period already, so for them only Gaia's fit is put right: {"; ".join(f'{r["gaia_dr4_source_id"]} ({r["catalogues_with_tess_period"]} days)' for r in known)}.
- {len(other)} more are listed only with other periods, in {" and ".join(other_where)}.
- {got["catalogues"].get("listed, period unavailable", 0)} are listed with no period given; {got["catalogues"].get("query failed or incomplete", 0)} had a reply that did not say every catalogue was examined.

So for {got["pairs"] - len(known)} of the {got["pairs"]} no catalogue read held the period TESS keeps. SIMBAD did not answer at the time, and catalogues
not read here may list some.

## What it does not say

- It does not say the stars are odd. A wrong period in Gaia's fit is a fault of the fit; the stars are, as far as is known, ordinary eclipsing
  binaries.
- It does not give Gaia's error rate: the stars were chosen because two of Gaia's periods disagreed.
- That each period is the star's own and unique: see "How sure". The eclipses' shapes are not fitted here.

## The table

`period_release.csv`, one row a star: sky ("north" or "south" of declination −5°); gaia_dr4_source_id; ra_deg, dec_deg (Gaia's, epoch 2016.0);
g_mag; bp_rp; gaia_eclipse_period_d (from vari_eclipsing_binary's frequency); gaia_orbit_solution and gaia_orbit_period_d (nss_two_body_orbit);
tess_test (which test decided); tess_evidence ("period supported by dips" or "period fitted from eclipse timings"); tess_period_d;
tess_period_other_d (the other of P and 2P where both pass, else empty); tess_period_status; tess_dips_or_eclipses (the dips or eclipses it rests on);
tess_sectors (TESS sectors read); tess_other_periods_keeping (first test only, see "How sure"); eclipse_to_orbit_ratio; near_simple_ratio (p:q, or empty); catalogue_verdict ("listed with TESS's period",
"listed, other period", "listed, period unavailable", "not found" or "query failed or incomplete"); catalogues_listing; catalogues_with_tess_period
(each catalogue with its period, marked "(half)" or "(twice)" where it agrees at half or twice TESS's).

## Files

- `period_release.csv`: the table. `results.json`: its counts.
- `gaia.json`: Gaia DR4's rows for the {got["pairs"]} stars, by sky, as the table was made from them.
- `tess_periods.json`, `tess_timed.json`: the two tests' records for these stars, by sky: the dips' times (MJD) and the sectors read, each
  period's answer, and for the second test each fit's period, its error and the eclipses' times with their errors.
- `catalogues.json`: each star's answer from the nine catalogues, as VizieR gave it, by sky.
- `SignalSearchYoke-source-{commit[:7]}.zip`: the code at commit {commit}. `python tools/gaia_period_release.py check FOLDER` makes the table and
  every count again from this folder's files alone.
- `SHA256SUMS.txt`: a checksum of each file. `LICENCES.txt`: whose each file is, and its terms.

Gaia data: ESA/Gaia/DPAC (CC BY-NC 3.0 IGO). TESS light: MIT's Quick-Look Pipeline (Huang and others 2020; Kunimoto and others 2021), served by
MAST. Catalogues: as named, through VizieR (Ochsenbein and others 2000).
"""


def sums(folder):
    return {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(folder.iterdir()) if f.is_file() and f.name != "SHA256SUMS.txt"}


SKIES = ("north", "south")
FROZEN = ("tess_periods.json", "tess_timed.json", "gaia.json", "catalogues.json")


def from_folder(folder):
    """{sky: (periods, timed, gaia, answers)} from a release folder."""
    got = [json.loads((folder / name).read_text(encoding="utf-8")) for name in FROZEN]
    return {sky: tuple(g[sky] for g in got) for sky in SKIES}


def rows_of(inputs):
    return [r for sky in SKIES for r in table(*inputs[sky], sky)]


def make(argv):
    import report_publish
    if subprocess.run(["git", "status", "--porcelain", "--", "tools"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip():
        raise SystemExit("commit tools/ first: the release names the commit it was made with")
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()[:12]
    draft = "--draft" in argv
    doi = argv[argv.index("--doi") + 1] if "--doi" in argv else None
    inputs = {sky: held(False, sky) for sky in SKIES}
    if any(v[3] is None for v in inputs.values()):
        raise SystemExit("ask the catalogues first, for both skies: gaia_period_release.py catalogues")
    shutil.rmtree(FOLDER, ignore_errors=True)
    FOLDER.mkdir(parents=True)
    for k, name in enumerate(FROZEN):
        (FOLDER / name).write_text(json.dumps({sky: inputs[sky][k] for sky in SKIES}, indent=1) + "\n", encoding="utf-8", newline="\n")
    rows = rows_of(from_folder(FOLDER))
    got = summary(rows)
    (FOLDER / "period_release.csv").write_text(as_csv(rows), encoding="utf-8", newline="\n")
    (FOLDER / "results.json").write_text(json.dumps({"commit": commit, **got}, indent=1) + "\n", encoding="utf-8", newline="\n")
    (FOLDER / "LICENCES.txt").write_text(LICENCES, encoding="utf-8", newline="\n")
    body = text(got, rows, commit, draft)
    pdf = f"release-v{VERSION}.pdf"
    blurb = (f"{got['pairs']} eclipsing binaries not in VSX whose TESS light keeps the period of Gaia DR4's own velocity orbit, or twice it, and not Gaia's eclipse period: "
             "candidate corrections, with the evidence for each.")
    head = ["+++", f'title = "{TITLE.format(got["pairs"])}"', f'summary = "{blurb}"', f'version = "{VERSION}"', f"date = {date.today()}", f'commit = "{commit}"',
            f'pdf = "{pdf}"', *([f'doi = "{doi}"'] if doi else []),
            'based_on = ["https://gea.esac.esa.int/archive/", "https://archive.stsci.edu/hlsp/qlp", "https://vizier.cfa.harvard.edu/"]', "",
            "[[revisions]]", f'version = "{VERSION}"', f"date = {date.today()}", 'note = "First version."', f'pdf = "{pdf}"', *([f'doi = "{doi}"'] if doi else []), "+++", ""]
    (FOLDER / "report.md").write_text("\n".join(head) + body, encoding="utf-8", newline="\n")
    report_publish.TITLE = TITLE.format(got["pairs"])
    plain = re.sub(r"<(https?://[^>]+)>", r"\1", body)
    report_publish.pdf(f"# {TITLE.format(got['pairs'])}\n\nRyan Clinton, independent researcher. Version {VERSION}, {date.today():%d %B %Y}."
                       f"{f' doi:{doi}.' if doi else ''}\n\n{plain}", [], FOLDER / pdf)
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
    if as_csv(rows) != (folder / "period_release.csv").read_text(encoding="utf-8"):
        raise SystemExit("made again, the table differs from period_release.csv")
    results = json.loads((folder / "results.json").read_text(encoding="utf-8"))
    if {k: v for k, v in results.items() if k != "commit"} != json.loads(json.dumps(summary(rows))):
        raise SystemExit("made again, the counts differ from results.json")
    print("checksums right; the table and every count came out the same")


if __name__ == "__main__":
    if sys.argv[1:2] == ["make"]:
        make(sys.argv[2:])
    elif sys.argv[1:2] == ["check"] and len(sys.argv) == 3:
        check(Path(sys.argv[2]))
    else:
        main(sys.argv[1:])
