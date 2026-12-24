"""Our per-star route, timed: IRSA ZTF light-curve service one star at a time; Gaia TAP for the 529 ids."""
import json, sys, time
from pathlib import Path
import requests

REPO = Path(sys.argv[1]); OUT = Path(sys.argv[2])
F = REPO / "data/analysis/gaia_overlap/fades"
keys = set(json.load(open(F / "confidence.json")))
stars = [s for s in json.load(open(F / "ranked.json"))["stars"] if s["source_id"] in keys]
ZTF = "https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves"
res = {"ztf": []}
for s in stars[:10]:
    t = time.time()
    try:
        r = requests.get(ZTF, params={"POS": f"CIRCLE {s['ra']:.6f} {s['dec']:.6f} 0.0005", "FORMAT": "CSV"}, timeout=120)
        res["ztf"].append({"id": s["source_id"], "s": round(time.time() - t, 2), "status": r.status_code, "rows": r.text.count("\n") - 1})
    except Exception as e:
        res["ztf"].append({"id": s["source_id"], "s": round(time.time() - t, 2), "error": repr(e)[:200]})
    print(res["ztf"][-1], flush=True)
ids = ",".join(s["source_id"] for s in stars)
t = time.time()
try:
    r = requests.post("https://gea.esac.esa.int/tap-server/tap/sync", data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
        "QUERY": f"SELECT source_id, ra, dec, phot_g_mean_mag, ruwe FROM gaiadr4.gaia_source WHERE source_id IN ({ids})"}, timeout=300)
    res["gaia_tap"] = {"s": round(time.time() - t, 1), "status": r.status_code, "rows": r.text.count("\n") - 1}
except Exception as e:
    res["gaia_tap"] = {"s": round(time.time() - t, 1), "error": repr(e)[:200]}
print(res["gaia_tap"])
json.dump(res, open(OUT / "baseline.json", "w"), indent=1)
