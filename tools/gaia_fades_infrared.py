"""Infrared beyond the star: AllWISE's colours of the short fades no ordinary explanation fits, against the eclipsing pairs among the same fades.

    python tools/gaia_fades_infrared.py        data/analysis/gaia_overlap/fades/infrared.json
    python tools/gaia_fades_infrared.py SOURCE_ID ...      the same, for other stars, kept apart under "named" and marked by the same control

Dust that dims a star now and then, as Tabby's star's is supposed to, may also shine in the infrared. AllWISE (IRSA's table allwise_p3as_psd, the
nearest source within 3 arcseconds of Gaia's place) gives W1 to W4, 3.4 to 22 microns. A star's own light makes W1-W3 near nothing whatever its colour
in Gaia, bar the reddest; warm dust makes it more. Each unexplained star (not explained in confidence.json, a short fade of DEEP or more) is set against
the stars among the same fades that are eclipsing pairs (repeating, or eclipses in TESS), the control: ordinary stars of the same kind, chosen the same
way. A star is marked when W3 is measured well (SNR over GOOD) and W1-W3 is over EXCESS, more than nearly all the control's. Contaminated measurements
(AllWISE's cc_flags) are kept and said.
"""
import csv
import io
import json
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

from gaia_fades_period import HERE
from gaia_ground import ask

IRSA = "https://irsa.ipac.caltech.edu/TAP/sync"
DEEP = 0.08
GOOD = 5.0
EXCESS = 0.3
RADIUS = 3.0 / 3600


def wise(ra, dec):
    q = (f"SELECT w1mpro, w2mpro, w3mpro, w4mpro, w3snr, w4snr, cc_flags FROM allwise_p3as_psd "
         f"WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {RADIUS})) = 1")
    for _ in range(3):
        try:
            got = requests.get(IRSA, params={"QUERY": q, "FORMAT": "csv"}, timeout=180)
            if got.ok:
                rows = list(csv.DictReader(io.StringIO(got.text)))
                return rows[0] if rows else {}
        except requests.RequestException:
            continue
    return None


def colours(ids):
    places = {x["source_id"]: x for x in ask(f"SELECT source_id, ra, dec, bp_rp FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(ids)})")}
    with ThreadPoolExecutor(8) as pool:
        got = dict(zip(places, pool.map(lambda x: wise(float(x["ra"]), float(x["dec"])), places.values())))
    out = {}
    for s, w in got.items():
        if not w:
            out[s] = {"AllWISE": "no answer" if w is None else "none within 3 arcseconds"}
            continue
        f = {k: float(w[k]) if w[k] not in ("", None) else None for k in ("w1mpro", "w2mpro", "w3mpro", "w4mpro", "w3snr", "w4snr")}
        out[s] = {"bp_rp": float(places[s]["bp_rp"]) if places[s]["bp_rp"] else None, **f, "cc_flags": w["cc_flags"],
                  "W1-W2": round(f["w1mpro"] - f["w2mpro"], 3) if None not in (f["w1mpro"], f["w2mpro"]) else None,
                  "W1-W3": round(f["w1mpro"] - f["w3mpro"], 3) if None not in (f["w1mpro"], f["w3mpro"]) else None}
    return out


def named(ids):
    """Other stars' colours, marked against the control already measured."""
    path = HERE / "infrared.json"
    out = json.loads(path.read_text(encoding="utf-8"))
    got = colours(ids)
    for v in got.values():
        if v.get("W1-W3") is not None and (v.get("w3snr") or 0) > GOOD:
            v["more in the infrared"] = v["W1-W3"] > EXCESS
    out["named"] = {**out.get("named", {}), **got}
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    measured = [v for v in got.values() if "more in the infrared" in v]
    print(f"named: {len(got)}, W3 measured well for {len(measured)}, more in the infrared {sum(v['more in the infrared'] for v in measured)}")
    for s, v in got.items():
        print(f"  {s}: {v.get('AllWISE', '')}{', ' if v.get('AllWISE') else ''}bp-rp {v.get('bp_rp')}, W1-W2 {v.get('W1-W2')}, W1-W3 {v.get('W1-W3')} (W3 SNR {v.get('w3snr')}), flags {v.get('cc_flags')}")


def main():
    graded = json.loads((HERE / "confidence.json").read_text(encoding="utf-8"))
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    short = {s for s, x in stars.items() if "over a day apart" not in x["kind"]}
    left = [s for s, v in graded.items() if v["level"] == "not explained" and s in short and max(f["depth"] for f in stars[s]["fades"]) >= DEEP]
    pairs = [s for s, v in graded.items() if (v["level"] == "repeating" or v["level"].startswith("eclipses in TESS")) and s in short]
    out = {"unexplained": colours(left), "control": colours(pairs)}
    good = [v["W1-W3"] for v in out["control"].values() if v.get("W1-W3") is not None and (v.get("w3snr") or 0) > GOOD]
    out["control's W1-W3"] = {"stars": len(good), "median": round(float(np.median(good)), 3), "share over EXCESS": round(float(np.mean(np.array(good) > EXCESS)), 3)} if good else {}
    for v in out["unexplained"].values():
        if v.get("W1-W3") is not None and (v.get("w3snr") or 0) > GOOD:
            v["more in the infrared"] = v["W1-W3"] > EXCESS
    (HERE / "infrared.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("control:", out["control's W1-W3"])
    measured = [v for v in out["unexplained"].values() if "more in the infrared" in v]
    print(f"unexplained: {len(left)}, W3 measured well for {len(measured)}, more in the infrared {sum(v['more in the infrared'] for v in measured)}")
    for s, v in out["unexplained"].items():
        if v.get("more in the infrared"):
            print(f"  {s}: bp-rp {v['bp_rp']}, W1-W2 {v['W1-W2']}, W1-W3 {v['W1-W3']} (W3 SNR {v['w3snr']}), W4 SNR {v['w4snr']}, flags {v['cc_flags']}")


if __name__ == "__main__":
    named(sys.argv[1:]) if sys.argv[1:] else main()
