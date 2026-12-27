"""GAMS's weighing of DR4's orbits, set against our stars and against the orbits OpenOrbit disputes (S25).

    python tools/gaia_gams.py      fades/gams.json

GAMS (arXiv:2612.15890; TAP at tap.gams-triage.org) copies each DR4 astrometric orbit and weighs it: from the orbit's size, the parallax and
the primary's mass, the astrometric mass-ratio function, and from it P_MS, the chance the orbit lies below the limit a main-sequence
companion can reach, and P_TR, below the limit a pair of main-sequence stars (an inner binary) can reach (Shahaf et al. 2023). An orbit
below the main-sequence limit is ordinary, a luminous companion explaining it; one above it has a companion too faint for its mass, a
triple's inner pair or a dark body, and one above the triple limit too, a dark body (a white dwarf, neutron star or black hole). GAMS refits nothing: its periods are DR4's, so this is not a
check of DR4's periods (that is OpenOrbit's, `gaia_orbit_light.py whole`). Fixed before it was run:

- A GAMS candidate: status ok (its mass and flags sound), the three DR3 cuts of Halbwachs et al. passed (q_dr3_all), no fit warning, and
  P_MS at most 1 - SURE ("above the main-sequence limit"); among those, P_TR at most 1 - SURE is "above the triple limit too".
- Corrected after the first run, before this one: the rule was first written the wrong way round (P_MS at least SURE, "below"), which
  the first run showed by calling 34 per cent of every northern GAMS row a candidate; that record is kept as gams_before_direction_fix.json.
- Our stars: every graded star (fades/confidence.json) with a GAMS row, each with its level; the candidates among them listed, each with
  its period, mass, q_min and colour excess. A graded star that is a GAMS candidate is a question (a dark body beside odd light), not a
  finding: a wrong DR4 orbit makes a false candidate, so each is set against OpenOrbit (north/openorbit_vs_dr4.json's disputes).
- The disputed orbits: the 565 where DR4 and OpenOrbit fit different periods (north/openorbit_vs_dr4.json "differ"): the share of GAMS
  candidates among those with a GAMS row, against the share among every GAMS row north of -5 degrees of the same solution types, counted on
  the TAP service. A share among the disputed orbits above the population's (binomial chance at most 0.001) says GAMS's candidates gather
  where the orbit is in doubt, so a candidate on a disputed orbit is to be doubted first.
"""
import csv
import io
import json
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
FADES = ROOT / "data" / "analysis" / "gaia_overlap" / "fades"
NORTH = ROOT / "data" / "analysis" / "gaia_overlap" / "north"
TAP = "https://tap.gams-triage.org/tap/sync"
COLUMNS = ("source_id, nss_solution_type, period, significance, m1, q_min, p_ms, p_tr, status, q_dr3_all, q_flags_no_fit_warning, "
           "ce_corr_2gyr, ce_2gyr_error, phot_g_mean_mag, dec")
SURE = 0.9
KINDS = ("Orbital", "OrbitalPoorlyConstrained", "AstroSpectroSB1", "OrbitalAlternative")
RULE = f"status = 'ok' AND q_dr3_all = 'true' AND q_flags_no_fit_warning = 'true' AND p_ms <= {1 - SURE:.2f}"


def ask(query):
    r = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}, timeout=300)
    r.raise_for_status()
    return list(csv.DictReader(io.StringIO(r.text)))


def rows(ids):
    out = {}
    ids = sorted(set(ids))
    for k in range(0, len(ids), 60):
        out.update({x["source_id"]: x for x in ask(f"SELECT {COLUMNS} FROM gams_dr4.catalog_default WHERE source_id IN ({','.join(ids[k:k + 60])})")})
    return out


def yes(v):
    return str(v).strip().lower() in ("1", "true", "t")


def number(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def candidate(x):
    """'above the triple limit too' | 'above the main-sequence limit' | None, by the rule fixed above."""
    if x.get("status") != "ok" or not yes(x.get("q_dr3_all")) or not yes(x.get("q_flags_no_fit_warning")):
        return None
    p_ms, p_tr = number(x.get("p_ms")), number(x.get("p_tr"))
    if p_ms is None or p_ms > 1 - SURE:
        return None
    return "above the triple limit too" if p_tr is not None and p_tr <= 1 - SURE else "above the main-sequence limit"


def main():
    from collections import Counter

    from scipy.stats import binom
    grades = json.loads((FADES / "confidence.json").read_text(encoding="utf-8"))
    disputes = json.loads((NORTH / "openorbit_vs_dr4.json").read_text(encoding="utf-8"))["differ"]
    disputed = {x["source_id"]: x for x in disputes}

    ours = rows(list(grades))
    mine = {}
    for s, x in ours.items():
        c = candidate(x)
        mine[s] = {"level": grades[s]["level"], "kind": x["nss_solution_type"], "period": number(x["period"]), "candidate": c,
                   "p_ms": number(x["p_ms"]), "p_tr": number(x["p_tr"]), "m1": number(x["m1"]), "q_min": number(x["q_min"]),
                   "colour excess (2 Gyr)": number(x["ce_corr_2gyr"]), "its error": number(x["ce_2gyr_error"]),
                   "status": x["status"], "OpenOrbit disputes the period": s in disputed}
    listed = {s: v for s, v in mine.items() if v["candidate"]}

    theirs = rows(list(disputed))
    kinds = {s: x for s, x in theirs.items() if x["nss_solution_type"] in KINDS}
    k = sum(bool(candidate(x)) for x in kinds.values())
    n = len(kinds)
    where = f"dec > -5 AND nss_solution_type IN ({','.join(repr(t) for t in KINDS)})"
    total = int(ask(f"SELECT COUNT(*) AS n FROM gams_dr4.catalog_default WHERE {where}")[0]["n"])
    hits = int(ask(f"SELECT COUNT(*) AS n FROM gams_dr4.catalog_default WHERE {where} AND {RULE}")[0]["n"])
    share = hits / total if total else 0.0
    chance = float(binom.sf(k - 1, n, share)) if k and n else 1.0
    out = {"rule": "tools/gaia_gams.py",
           "our stars": {"graded": len(grades), "with a GAMS row": len(mine), "by level": dict(Counter(v["level"] for v in mine.values())),
                         "candidates": dict(Counter(v["candidate"] for v in listed.values())),
                         "candidates by level": dict(Counter(v["level"] for v in listed.values()))},
           "disputed orbits": {"listed": len(disputed), "with a GAMS row": len(theirs), "of GAMS's solution types": n, "candidates": k,
                               "share": round(k / n, 4) if n else None},
           "northern GAMS rows": {"of these solution types": total, "candidates": hits, "share": round(share, 4)},
           "chance of so many candidates among the disputed": float(f"{chance:.3g}"),
           "verdict": ("GAMS's candidates gather on the disputed orbits" if chance <= 0.001 and n and k / n > share else
                       "no more GAMS candidates on the disputed orbits than elsewhere"),
           "our candidates": dict(sorted(listed.items(), key=lambda kv: (kv[1]["p_tr"] if kv[1]["p_tr"] is not None else 1))),
           "disputed candidates": {s: {"kind": x["nss_solution_type"], "DR4 period": disputed[s]["DR4 period"],
                                       "OpenOrbit period": disputed[s]["OpenOrbit period"], "p_ms": number(x["p_ms"]),
                                       "p_tr": number(x["p_tr"]), "candidate": candidate(x)}
                                   for s, x in kinds.items() if candidate(x)},
           "all ours": mine}
    (FADES / "gams.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in list(out)[:6]}, indent=1))


if __name__ == "__main__":
    main()
