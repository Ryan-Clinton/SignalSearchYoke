"""Did MAST list a TESS sector twice for any unlisted pair? A sector counted twice counts its eclipses twice in the dip tests.

    .venv-gaia\\Scripts\\python tools/gaia_tess_duplicates.py      HERE/tess_duplicates.json (HERE north/, or south/ with SSY_SKY=south)

Before `gaia_triples.one_per_sector` (23 December 2026) `gaia_triples.light` read every QLP product MAST returned, so a sector listed twice, as the
same file or two versions of it, gave its dips twice. Each unlisted pair (`gaia_unlisted_catalogues.pairs`, which holds the 174 of the period release
and the rest) is asked of MAST as `light` asks, and the sectors listed more than once are recorded. Only the stars named need their tests worked again.
"""
import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import gaia_north
import gaia_unlisted_catalogues as guc
from gaia_tess import mast, number

HERE = gaia_north.HERE
PASSES = 3


def products(x):
    found = number(x)
    if not found:
        return x["source_id"], {"tic": None}
    rows = mast("Mast.Caom.Filtered", params={"columns": "provenance_name,sequence_number,dataURL", "filters": [
        {"paramName": "obs_collection", "values": ["HLSP"]}, {"paramName": "provenance_name", "values": ["QLP"]}, {"paramName": "target_name", "values": [found[0]]}]})
    each = Counter(int(r["sequence_number"]) for r in rows if r["dataURL"])
    return x["source_id"], {"tic": found[0], "sectors": len(each), "twice": {str(s): n for s, n in each.items() if n > 1}}


def main():
    pairs = guc.pairs()
    out = {}

    def tried(x):
        try:
            return products(x)
        except Exception as e:                  # noqa: BLE001 (MAST busy: asked again in the next pass)
            return x["source_id"], {"not read": str(e)[:80]}
    for _ in range(PASSES):
        left = [x for x in pairs if str(x["source_id"]) not in out or "not read" in out[str(x["source_id"])]]
        with ThreadPoolExecutor(4) as pool:
            for k, (s, v) in enumerate(pool.map(tried, left), 1):
                out[str(s)] = v
                if k % 250 == 0:
                    print(f"{k} of {len(left)} stars", flush=True)
    twice = {s: v for s, v in out.items() if v.get("twice")}
    tally = {"stars": len(out), "not read": sum("not read" in v for v in out.values()), "with a sector listed twice": len(twice)}
    (HERE / "tess_duplicates.json").write_text(json.dumps({"tally": tally, "twice": twice, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(tally), json.dumps(twice)[:2000])


if __name__ == "__main__":
    main()
