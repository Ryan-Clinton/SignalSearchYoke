"""The eclipsing pairs VSX does not list, north and south, read in other catalogues (publishing queue item 8).

    .venv-gaia\\Scripts\\python tools/gaia_unlisted_catalogues.py       HERE/unlisted_catalogues.json; the answers kept in HERE/period_catalogues/

HERE is `gaia_north.HERE` (north/, or south/ with SSY_SKY=south). The pairs are `gaia_pairs_strange.py`'s: single in Gaia's images, a good eclipse
fit (ranking 0.5 or more), eclipses of 0.1 mag or more, G 10.5 to 14, not in VSX (1,694 in the north and 1,898 in the south, as strange_pairs.json
counts them). The rule, fixed on
23 December 2026 before any answer was read for these stars, is `gaia_period_release.py`'s (committed at ce646e4), with Gaia's eclipse period in
place of TESS's: each star asked of its nine catalogues within 3 arcseconds through VizieR's Harvard mirror; a catalogue's period **agrees** if it is
within 1% of Gaia's eclipse period, half it or twice it. Each star's verdict: **listed with Gaia's period** if any catalogue agrees; **listed, other
period** if it is listed at all; **not found** otherwise. Only a star not found is new to these catalogues; one listed with Gaia's period was known.
The answers are kept one file a star, so a star is asked once, and the stars of `gaia_period_release.py` already asked are not asked again.
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import gaia_north
import gaia_period_release as gpr

HERE = gaia_north.HERE
WORKERS = 3            # at once, to be gentle with the mirror


def pairs():
    picked = json.loads((HERE / "picked.json").read_text(encoding="utf-8"))["stars"]
    return sorted((x for x in picked if "eclipse" in x and (x["eclipse"]["derived_primary_ecl_depth"] or 0) >= gaia_north.DEEP
                   and (x["eclipse"]["global_ranking"] or 0) >= gaia_north.GOOD and not x["vsx"]), key=lambda x: int(x["source_id"]))


def one(x):
    star = {"gaia_dr4_source_id": x["source_id"], "ra_deg": round(x["ra"], 6), "dec_deg": round(x["dec"], 6),
            "tess_period_d": 1 / x["eclipse"]["frequency"]}           # judged's field for the period it compares with: here Gaia's
    verdict, listing, agreeing = gpr.judged(star, gpr.ask(star))
    verdict = verdict.replace("TESS's period", "Gaia's period")              # judged names the period it was given as TESS's
    return {"source_id": x["source_id"], "gaia_eclipse_period_d": round(star["tess_period_d"], 5), "verdict": verdict, "listed_in": listing,
            "with_gaia_period": agreeing}


def main(argv):
    gpr.HERE = HERE
    stars = pairs()
    rows = []
    with ThreadPoolExecutor(WORKERS) as pool:
        for k, r in enumerate(pool.map(one, stars)):
            rows.append(r)
            if (k + 1) % 50 == 0:
                print(f"{k + 1} of {len(stars)} answers", flush=True)
    tally = {v: sum(r["verdict"] == v for r in rows) for v in sorted({r["verdict"] for r in rows})}
    by = {label: sum(label in r["listed_in"].split("; ") for r in rows) for label, _ in gpr.CATALOGUES.values()}
    agree = {label: sum(r["with_gaia_period"].startswith(label) or f"; {label}" in r["with_gaia_period"] for r in rows) for label, _ in gpr.CATALOGUES.values()}
    out = {"pairs": len(rows), "tally": tally, "listed by": by, "with Gaia's period, by": agree, "stars": rows}
    (HERE / "unlisted_catalogues.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "stars"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
