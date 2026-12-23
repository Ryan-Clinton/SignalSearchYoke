"""The table of the 87 unlisted eclipsing pairs whose Gaia eclipse period TESS shows to be wrong (publishing queue item 3).

    .venv-gaia\\Scripts\\python tools/gaia_period_release.py              data/analysis/gaia_overlap/north/period_release.csv and .json
    .venv-gaia\\Scripts\\python tools/gaia_period_release.py catalogues   asks the catalogues first (north/period_catalogues/, one file a star)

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
Each star's verdict: **listed with TESS's period** if any catalogue agrees with TESS's; else **listed, other period** if it is listed at all;
else **not found**. Only a star not found adds a period no catalogue held; a star listed with TESS's period was known, and only Gaia's fit is
put right.
"""
import csv
import io
import json
import sys
import time
from fractions import Fraction

import requests

import numpy as np

import gaia_everyone as ge
import gaia_north

HERE = gaia_north.HERE
NEAR = 0.03
RATIOS = sorted({Fraction(p, q) for p in (1, 2, 3) for q in (1, 2, 3)} - {Fraction(1)})
WRONG = "Gaia's eclipse period wrong"
COLUMNS = ("gaia_dr4_source_id", "ra_deg", "dec_deg", "g_mag", "bp_rp", "gaia_eclipse_period_d", "gaia_orbit_solution", "gaia_orbit_period_d",
           "tess_test", "tess_period_d", "tess_dips_or_eclipses", "eclipse_to_orbit_ratio", "near_simple_ratio",
           "catalogue_verdict", "catalogues_listing", "catalogues_with_tess_period")
MIRROR = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
RADIUS = 3.0         # arcseconds
CATALOGUES = {"B/vsx/vsx": ("VSX", "Period"), "B/gcvs/gcvs_cat": ("GCVS", "Period"), "II/366/catv2021": ("ASAS-SN", "Per"),
              "J/ApJS/249/18/table2": ("ZTF (Chen et al. 2020)", "Per"), "J/ApJS/258/16/tess-ebs": ("TESS EBs (Prsa et al. 2022)", "Per"),
              "J/AJ/156/241/table4": ("ATLAS (Heinze et al. 2018)", "fp-LSper"), "J/ApJS/237/28/table2": ("WISE (Chen et al. 2018)", "Per"),
              "II/264/asas3": ("ASAS-3", "Per"), "J/ApJS/213/9/table3": ("CRTS (Drake et al. 2014)", "Per")}
AGREE = 0.01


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
    """One star's answer from every catalogue, kept so it is asked once."""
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
    return blocks(path.read_text(encoding="utf-8"))


def agrees(period, target):
    return any(abs(period - f * target) <= AGREE * f * target for f in (0.5, 1, 2))


def judged(star):
    found, listing, with_tess = ask(star), [], []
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
        if period == period and agrees(period, star["tess_period_d"]):
            with_tess.append(f"{label} {period:g}")
    verdict = "listed with TESS's period" if with_tess else "listed, other period" if listing else "not found"
    return verdict, "; ".join(listing), "; ".join(with_tess)


def rows():
    periods = json.loads((HERE / "pairs_periods.json").read_text(encoding="utf-8"))["stars"]
    timed = json.loads((HERE / "pairs_timed.json").read_text(encoding="utf-8"))["stars"]
    picked = {x["source_id"]: x for x in json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"]}
    chosen = [(s, "dips keep the orbit's period") for s, v in periods.items() if v["verdict"] == WRONG]
    chosen += [(s, "eclipses timed at the orbit's period") for s, v in timed.items() if v["verdict"] == WRONG]
    ids = np.array([int(s) for s, _ in chosen])
    order = np.argsort(ids)
    chosen, ids = [chosen[k] for k in order], ids[order]
    orbit, _ = ge.joined(ids, "orbit", ("solution_type", "period"))
    out = []
    for k, (s, test) in enumerate(chosen):
        x, p = picked[s], periods[s]
        tess_period, count = p["orbit period"], p["dips"]
        if test.startswith("eclipses"):
            fits = timed[s]["tried"]
            best = min((f for name, f in fits.items() if f and name in ("orbit", "twice the orbit")), key=lambda f: f["reduced chi squared"])
            tess_period, count = best["period"], best["eclipses"]
        ratio = p["eclipse period"] / p["orbit period"]
        out.append({"gaia_dr4_source_id": s, "ra_deg": round(x["ra"], 6), "dec_deg": round(x["dec"], 6), "g_mag": round(x["phot_g_mean_mag"], 3),
                    "bp_rp": None if x["bp_rp"] is None else round(x["bp_rp"], 3), "gaia_eclipse_period_d": round(p["eclipse period"], 5),
                    "gaia_orbit_solution": str(orbit["solution_type"][k]), "gaia_orbit_period_d": round(p["orbit period"], 5),
                    "tess_test": test, "tess_period_d": round(tess_period, 5), "tess_dips_or_eclipses": count,
                    "eclipse_to_orbit_ratio": round(ratio, 4), "near_simple_ratio": near(ratio)})
    return out


def main(argv):
    ge.northern()
    table = rows()
    asked = "catalogues" in argv or (HERE / "period_catalogues").exists()
    for k, star in enumerate(table):
        star["catalogue_verdict"], star["catalogues_listing"], star["catalogues_with_tess_period"] = judged(star) if asked else ("not asked", "", "")
        if "catalogues" in argv:
            print(k + 1, star["gaia_dr4_source_id"], star["catalogue_verdict"], star["catalogues_listing"], flush=True)
    text = io.StringIO()
    w = csv.DictWriter(text, COLUMNS, lineterminator="\n")
    w.writeheader()
    w.writerows(table)
    (HERE / "period_release.csv").write_text(text.getvalue(), encoding="utf-8")
    by = {t: [r for r in table if r["tess_test"] == t] for t in sorted({r["tess_test"] for r in table})}
    summary = {"pairs": len(table), **{t: {"pairs": len(v), "near a simple ratio": sum(bool(r["near_simple_ratio"]) for r in v)} for t, v in by.items()},
               "ratios": {f: sum(r["near_simple_ratio"] == f for r in table) for f in sorted({r["near_simple_ratio"] for r in table} - {""})},
               "catalogues": {v: sum(r["catalogue_verdict"] == v for r in table) for v in sorted({r["catalogue_verdict"] for r in table})},
               "listed by": {label: sum(label in r["catalogues_listing"].split("; ") for r in table) for label, _ in CATALOGUES.values()}}
    (HERE / "period_release.json").write_text(json.dumps({"summary": summary, "stars": table}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
