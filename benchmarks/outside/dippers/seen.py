"""Did Gaia DR4 measure each dipper near its ZTF dip time, and was it faint then?"""
import csv, json, sys
import numpy as np
from pathlib import Path
G0, END = 55197.0, 58868.0
dr3 = {r["source_id"]: r for r in csv.DictReader(open(sys.argv[3]))}
out = []
for r in csv.DictReader(open(sys.argv[1])):
    p = Path(sys.argv[2]) / f"{r['source_id']}.json"
    rows = json.loads(p.read_text()) if p.exists() else None
    x = {"id": r["source_id"], "G": round(float(dr3[r["source_id"]]["phot_g_mean_mag"]), 2), "dec": float(r["dec"]), "t0": float(r["t0dip"]), "ndips": int(r["ndips"])}
    if rows is None:
        x["fetched"] = False; out.append(x); continue
    a = np.array([[np.nan if v is None else v for v in row] for row in rows], float).reshape(-1, 6)
    t, g, n, foe, bp, rp = a.T; t = t + G0
    ok = np.isfinite(t + g) & (n >= 5)
    t, g, bp, rp = t[ok], g[ok], bp[ok], rp[ok]
    med = np.median(g); mad = 1.4826 * np.median(np.abs(g - med)); thr = max(5 * mad, 0.05)
    faint = g - med >= thr
    bpf = (bp - np.nanmedian(bp)) >= max(0.05, 5 * 1.4826 * np.nanmedian(np.abs(bp - np.nanmedian(bp))))
    rpf = (rp - np.nanmedian(rp)) >= max(0.05, 5 * 1.4826 * np.nanmedian(np.abs(rp - np.nanmedian(rp))))
    x.update(fetched=True, n=int(len(g)), median=round(med, 3), mad=round(mad, 4), deepest=round(float(np.max(g - med)), 3) if len(g) else None,
             faint=int(faint.sum()), faint_all3=int((faint & bpf & rpf).sum()),
             in_span=x["t0"] <= END)
    for w in (30, 100):
        k = np.abs(t - x["t0"]) <= w
        x[f"near{w}"] = int(k.sum()); x[f"faint{w}"] = int((k & faint).sum())
        x[f"dev{w}"] = round(float(np.max(g[k] - med)), 3) if k.any() else None
    x["faint_times"] = [round(v, 1) for v in t[faint][:12]]
    out.append(x)
json.dump(out, open(sys.argv[4], "w"), indent=1)
f = [x for x in out if x.get("fetched")]
span = [x for x in f if x["in_span"]]
print("fetched", len(f), "of", len(out), "; t0 in Gaia span", len(span))
print("in span with a Gaia epoch within 30 d", sum(x["near30"] > 0 for x in span), "within 100 d", sum(x["near100"] > 0 for x in span))
print("  of those faint (>=5 MAD, >=0.05) within 30 d", sum(x["faint30"] > 0 for x in span), "within 100 d", sum(x["faint100"] > 0 for x in span))
print("any faint epoch at all (all stars)", sum(x["faint"] > 0 for x in f), "faint in all three bands", sum(x["faint_all3"] > 0 for x in f))
for x in sorted(f, key=lambda x: -(x["deepest"] or 0)):
    if x["faint"] or (x["in_span"] and x["near100"]):
        print(x["id"], x["G"], "t0", x["t0"], "nd", x["ndips"], "n", x["n"], "mad", x["mad"], "deepest", x["deepest"], "faint", x["faint"], "all3", x["faint_all3"], "near30/100", x["near30"], x["near100"], "faint30/100", x["faint30"], x["faint100"], "dev100", x["dev100"], x["faint_times"][:6])
