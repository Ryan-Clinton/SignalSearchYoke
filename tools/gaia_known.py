"""Is a star already in the lists? Each lookup is kept with the table asked, the server, the date and whether the server found a star it does have.

    python tools/gaia_known.py [all] SOURCE_ID[:RA:DEC] ...      data/analysis/gaia_overlap/known.json; places by Gaia's own list, or as given; --wait=MINUTES waits first

"listed" and "not in this list" are said only where the same server, asked the same way in the same run, found a star known to be in that table, and the
reply for the star itself says the query went through (VizieR answers a failed query with a page that looks like an empty one). Anything else is "no answer":
a server that is down, a wrong table name and an empty reply all look like a star that is not there. "listed, more than one" is several rows within WITHIN
arcseconds: which is the star is not said; the rows are kept, nearest first, with their distance. A reply with ROWS rows may have been cut short, and says so. Not being in a list does not make
a star, or what it does, new; and a star that is listed may do something nobody has noted. With `all`, every table VizieR has is asked as well, which takes
minutes a star and finds the lists nobody thought of; a reply cut short says so.
"""
import datetime
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

import catalogues
from catalogues import failed  # noqa: F401 (others import it from here)
from gaia_ground import OUT

SIMBAD = catalogues.SIMBAD      # every copy CDS's page lists (catalogues.py), asked in turn; the one that answered is kept with each lookup
VIZIER = catalogues.VIZIER
WITHIN = 5                      # arcseconds
ROWS = 20                       # asked for at most
# the table, what it is, and a star in it
TABLES = {"B/vsx/vsx": ("AAVSO's variable star index", (291.36629, 42.78436)),
          "II/366/catv2021": ("ASAS-SN's variable stars, 2021", (300.08082, 40.05611)),
          "J/ApJS/249/18/table2": ("ZTF's periodic variable stars, 2020", (300.08071, 40.05626)),
          "J/AJ/156/241/table4": ("ATLAS's variable stars, 2018; many are only 'dubious'", (297.19081, 22.55313)),
          "J/ApJS/279/50/table3": ("Kostov and others, 2025: new eclipsing pairs in TESS, checked, with periods", (243.496472, -41.192966)),
          "J/ApJS/279/50/table2": ("the same: 900,000 stars a program thought might eclipse, unchecked, no periods", (297.190847, 22.553215)),
          "J/A+A/691/A242/obaf-eb1": ("IJspeert and others, 2024: eclipsing pairs picked out by program in TESS", (332.946205, 56.684653)),
          "J/A+A/714/A90/ghelix": ("Gaia-HELIX, 2026: H-alpha emission found in Gaia's XP spectra (Be stars, young stars, others)",
                                   (27.795810, 64.764324))}
ALGOL = (47.04221, 40.95567)


def vizier(server, table, place):
    """The rows there, nearest first, each with its distance in arcseconds first, or None for no answer."""
    r = requests.get(f"{server}/viz-bin/asu-tsv", params={"-source": table, "-c": f"{place[0]:.6f} {place[1]:+.6f}", "-c.rs": WITHIN, "-out.max": ROWS,
                                                          "-out.add": "_r", "-sort": "_r"}, timeout=(20, 120))
    if not r.ok or "#INFO" not in r.text or failed(r.text):
        return None
    return [" ".join(x.split()) for x in r.text.splitlines() if x and x[0] != "#"][3:]


def result(rows):
    if rows is None:
        return "no answer"
    return "not in this list" if not rows else "listed" if len(rows) == 1 else "listed, more than one"


def simbad(server, _, place):
    r = requests.get(f"{server}/simbad/sim-coo", params={"Coord": f"{place[0]:.6f} {place[1]:+.6f}", "CooFrame": "ICRS", "Radius": WITHIN, "Radius.unit": "arcsec",
                                                         "output.format": "ASCII"}, timeout=(20, 120))
    if not r.ok:
        return None
    rows = [" ".join(x.split("---")[:2]).strip() for x in r.text.splitlines() if x.startswith("Object ")]
    return rows or ([] if "No astronomical object found" in r.text else None)


def look(call, servers, table, known, places):
    """{star: {result, rows, server}} of one list: the first server that finds the star it should have is the one believed."""
    for server in servers:
        try:
            if not call(server, table, known):
                continue
        except requests.RequestException:
            continue

        def one(place, first=server):
            for other in (first, *(x for x in servers if x != first)):          # a star the first server gives no answer for is asked of the others
                try:
                    got = call(other, table, place)
                except requests.RequestException:
                    got = None
                if got is not None:
                    return got, other
            return None, None
        with ThreadPoolExecutor(3) as pool:
            got = list(pool.map(one, places.values()))
        return {s: {"result": result(g), "rows": g or [], "server": by, **({"may be cut short": True} if g and len(g) >= ROWS else {})} for s, (g, by) in zip(places, got)}
    return {s: {"result": "no answer", "rows": [], "server": None} for s in places}


def everywhere(place):
    """({table: [title, its row]} of every table VizieR has with the star in it, whether the reply was whole, the copy that gave it): each
    copy in turn, three times round, until one gives a whole reply."""
    best, whole, by = "", False, None
    for server in (*VIZIER, *VIZIER, *VIZIER):
        text = ""
        try:
            with requests.get(f"{server}/viz-bin/asu-tsv", params={"-source": "", "-c": f"{place[0]:.6f} {place[1]:+.6f}", "-c.rs": 2, "-out.max": 1,
                                                                      "-out.add": "_r", "-sort": "_r"}, timeout=(20, 60), stream=True) as r:
                for some in r.iter_content(8192):
                    text += some.decode("utf-8", "replace")
            if r.ok and "#RESOURCE" in text and (not failed(text) or len(text) > len(best)):
                best, whole, by = text, not failed(text), server   # one row a table, the nearest: it says only which tables have a star within 2 arcseconds
            if whole:
                break
        except requests.RequestException:
            if len(text) > len(best):
                best, by = text, server
    return tables(best), whole, by


def tables(text):
    out = {}
    for part in re.split(r"(?=#RESOURCE)", text):
        title = re.search(r"#Title:\s*([^\n]+)", part)
        for table in re.split(r"(?=#Table\s)", part)[1:]:
            name, rows = re.search(r"#Name:\s*(\S+)", table), [x for x in table.splitlines() if x and x[0] != "#"]
            if name and len(rows) > 3:
                out[name[1]] = [title[1].strip() if title else "", " ".join(f"{a.strip()}={b.strip()}" for a, b in zip(rows[0].split("\t"), rows[3].split("\t")) if b.strip())]
    return out


def main(names):
    wait = [n for n in names if n.startswith("--wait=")]
    if wait:                                                   # minutes to wait first, when every copy has just failed
        time.sleep(60 * float(wait[0].split("=")[1]))
    wide, names = "all" in names, [n for n in names if n != "all" and not n.startswith("--wait=")]
    if not names:
        sys.exit(__doc__)
    places = {n.split(":")[0]: tuple(float(v) for v in n.split(":")[1:]) for n in names}
    need = [s for s, p in places.items() if not p]
    if need:
        query = f"SELECT source_id, ra, dec FROM {{gaia_source}} WHERE source_id IN ({','.join(need)})"
        rows, route = catalogues.gaia(query, dr3=query)        # a place within 5 arcseconds: DR3's serves when no copy of DR4 answers
        print(f"places from Gaia, {route}", flush=True)
        for r in rows:
            places[r["source_id"]] = float(r["ra"]), float(r["dec"])
    lists = {"SIMBAD": look(simbad, SIMBAD, None, ALGOL, places)} | {t: look(vizier, VIZIER, t, known, places) for t, (_, known) in TABLES.items()}
    path = OUT / "known.json"
    kept = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    for s, p in places.items():
        for name, got in lists.items():
            if got[s]["result"] == "no answer" and name in kept.get(s, {}):
                continue                                       # an earlier answer is worth more than none
            kept.setdefault(s, {})[name] = got[s] | {"asked": now, "place": [round(v, 6) for v in p], "within": WITHIN}
        if wide:
            got, whole, by = everywhere(p)
            if got and (whole or not kept[s].get("everywhere", {}).get("whole")):
                kept[s]["everywhere"] = {"whole": whole, "tables": got, "asked": now, "server": by}
            print(f"{s}: in {len(got)} of VizieR's tables{'' if whole else ', the reply cut short'}")
        print(s + ": " + "; ".join(f"{n} {g[s]['result']}" + (f" ({g[s]['rows'][0][:70]})" if g[s]["rows"] else "") for n, g in lists.items()))
    path.write_text(json.dumps(kept, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
