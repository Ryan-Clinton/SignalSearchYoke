"""Known elsewhere, beyond CDS (S27): the stars not explained, asked of services that do not sit with SIMBAD and VizieR.

    python tools/gaia_elsewhere.py       data/analysis/gaia_overlap/fades/elsewhere.json, for the not explained of confidence.json and of the guard's
                                         re-check (fades/guard/supported/confidence.json)
    python tools/gaia_elsewhere.py fold  the ZTF objects ALeRCE's light-curve classifiers call periodic or eclipsing (LEAST alerts or more): how far
                                         from the star, ALeRCE's period, and whether its alerts fold at it better than shuffled (fold.json)
    python tools/gaia_elsewhere.py ned   NED's objects within WITHIN_NED of each not explained star: a galaxy, a radio or X-ray source, an
                                         infrared source behind or on it (ned.json)

SIMBAD, VizieR's VSX and Gaia's tables there all sit at CDS and fail together (docs/outside-tools.md, AstroMCP). These do not:

- **ExoFOP's TESS objects of interest** (TOIs and community TOIs), read whole once: a candidate transit within one TESS pixel (WITHIN_TESS);
- **ALeRCE's ZTF objects** within WITHIN_ZTF: ZTF raised an alert there, and ALeRCE's classifiers' first choice for it;
- **SkyBoT**, the known asteroids and comets within WITHIN_SKY of the star at each fade's first faint visit, seen from Gaia (observatory
  code 258). A passing body adds light, so it explains a brightening or a spoilt background, not a fade; it is asked as a guard.

TNS (known transients) needs an account's key, which this has not; CacaSN and AstroMCP use it so. Nothing here explains a fade by itself:
it says where else a star is listed, for the reading of its grade.
"""
import csv
import io
import json
import math
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests

from gaia_fades_period import HERE

WITHIN_TESS, WITHIN_ZTF, WITHIN_SKY = 21.0, 2.0, 10.0      # arcseconds
EXOFOP = "https://exofop.ipac.caltech.edu/tess/download_{}.php?sort={}&output=csv"
ALERCE = "https://api.alerce.online/ztf/v1/objects/"
WITHIN_NED = 5.0                                            # arcseconds
SKYBOT = "https://ssp.imcce.fr/webservices/skybot/api/conesearch.php"
GAIA_SITE = "258"
TRIES = 3


def get(url, **params):
    for k in range(TRIES):
        try:
            r = requests.get(url, params=params, timeout=120)
            if r.status_code in (200, 204):
                return r
            why = f"answered {r.status_code}"
        except requests.RequestException as e:
            why = f"{type(e).__name__}"
    raise OSError(f"{url}: {why}")


def apart(ra1, dec1, ra2, dec2):
    """Arcseconds between two places (degrees)."""
    r1, d1, r2, d2 = map(math.radians, (ra1, dec1, ra2, dec2))
    c = math.sin(d1) * math.sin(d2) + math.cos(d1) * math.cos(d2) * math.cos(r1 - r2)
    return math.degrees(math.acos(max(-1.0, min(1.0, c)))) * 3600


def sexagesimal(text, hours):
    sign = -1 if text.strip().startswith("-") else 1
    parts = [abs(float(p)) for p in text.replace("+", "").replace("-", "").split(":")]
    value = parts[0] + parts[1] / 60 + parts[2] / 3600
    return sign * value * (15 if hours else 1)


def interest():
    """[(kind, name, ra, dec, disposition)] of every TOI and community TOI."""
    out = []
    for kind, key in (("TOI", "toi"), ("CTOI", "ctoi")):
        rows = csv.DictReader(io.StringIO(get(EXOFOP.format(key, key)).text))
        for r in rows:
            try:
                ra, dec = sexagesimal(r["RA"], True), sexagesimal(r["Dec"], False)
            except (ValueError, IndexError, KeyError):
                continue
            out.append((kind, r.get(kind.upper()) or r.get("CTOI") or r.get("TOI"), ra, dec, r.get("TFOPWG Disposition") or r.get("User Disposition") or ""))
    return out


def alerce(x):
    items = get(ALERCE, ra=x["ra"], dec=x["dec"], radius=WITHIN_ZTF, page_size=20).json().get("items") or []
    out = []
    for o in items:
        first = None
        try:
            ranked = [p for p in get(ALERCE + o["oid"] + "/probabilities").json() if p.get("ranking") == 1]
            choice = next((p for p in ranked if p["classifier_name"].startswith("lc_classifier")), None) or next(
                (p for p in ranked if p["classifier_name"] == "stamp_classifier"), None)
            first = choice and f"{choice['class_name']} ({choice['classifier_name']}, {choice['probability']:.2f})"
        except (OSError, ValueError):
            pass
        out.append({"oid": o["oid"], "alerts": o.get("ndet"), "first": o.get("firstmjd"), "class": first})
    return out


def bodies(x):
    """Known bodies within WITHIN_SKY at each fade's first faint visit, as Gaia saw it."""
    out = []
    for f in x.get("fades", []):
        mjd = f["mjd"][0]
        r = get(SKYBOT, **{"-ep": f"{mjd + 2400000.5:.5f}", "-ra": x["ra"], "-dec": x["dec"], "-rd": WITHIN_SKY / 3600,
                           "-mime": "text", "-output": "object", "-loc": GAIA_SITE, "-filter": "0"})
        rows = [line.split("|") for line in r.text.splitlines() if line.strip() and not line.startswith("#")] if r.status_code == 200 else []
        out.append({"mjd": mjd, "bodies": [{"name": p[1].strip(), "class": p[4].strip(), "V": p[5].strip(), "arcsec": p[7].strip()} for p in rows if len(p) >= 8]})
    return out


def stars():
    """The not explained, each with its place and fades, from the main search and the guard's re-check."""
    out = {}
    for folder, source in ((HERE, "search"), (HERE / "guard" / "supported", "guard"), (HERE / "guard_lowered" / "supported", "guard, lowered score")):
        if not (folder / "confidence.json").exists():
            continue
        level = json.loads((folder / "confidence.json").read_text(encoding="utf-8"))
        for x in json.loads((folder / "ranked.json").read_text(encoding="utf-8"))["stars"]:
            if level.get(x["source_id"], {}).get("level") == "not explained":
                out[x["source_id"]] = {**x, "from": source}
    return out


def main():
    todo = stars()
    toi = interest()
    print(f"{len(todo)} stars; {len(toi)} TESS objects of interest", flush=True)
    out = {}

    def one(item):
        s, x = item
        got = {"from": x["from"], "TESS objects of interest": [{"kind": k, "name": n, "arcsec": round(apart(x["ra"], x["dec"], ra, dec), 1), "disposition": d}
                                                               for k, n, ra, dec, d in toi if abs(dec - x["dec"]) < 0.01 and apart(x["ra"], x["dec"], ra, dec) <= WITHIN_TESS]}
        for name, call in (("ZTF alerts (ALeRCE)", alerce), ("known bodies (SkyBoT)", bodies)):
            try:
                got[name] = call(x)
            except (OSError, ValueError) as e:
                got[name] = {"not answered": str(e)[:160]}
        return s, got
    with ThreadPoolExecutor(4) as pool:
        for n, (s, got) in enumerate(pool.map(one, todo.items()), 1):
            out[s] = got
            if n % 20 == 0 or n == len(todo):
                print(f"{n} of {len(todo)}", flush=True)
    count = {"stars": len(out),
             "with a TESS object of interest": sum(bool(v["TESS objects of interest"]) for v in out.values()),
             "with a ZTF alert": sum(isinstance(v["ZTF alerts (ALeRCE)"], list) and bool(v["ZTF alerts (ALeRCE)"]) for v in out.values()),
             "with a known body at a fade": sum(isinstance(v["known bodies (SkyBoT)"], list) and any(f["bodies"] for f in v["known bodies (SkyBoT)"]) for v in out.values()),
             "not answered": sum(any(isinstance(v[k], dict) for k in ("ZTF alerts (ALeRCE)", "known bodies (SkyBoT)")) for v in out.values())}
    (HERE / "elsewhere.json").write_text(json.dumps({"count": count, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(count)
    for s, v in out.items():
        if v["TESS objects of interest"] or (isinstance(v["ZTF alerts (ALeRCE)"], list) and v["ZTF alerts (ALeRCE)"]) or (
                isinstance(v["known bodies (SkyBoT)"], list) and any(f["bodies"] for f in v["known bodies (SkyBoT)"])):
            print(s, v["from"], json.dumps({k: v[k] for k in v if k != "from"})[:400])


LEAST, SHUFFLES, BINS = 20, 200, 10


def theta(phase, mag, bins=BINS):
    """Stellingwerf's phase dispersion: the spread within phase bins over the whole spread; low when the curve repeats."""
    k = np.floor(phase * bins).astype(int)
    inside = sum(np.var(mag[k == b]) * (np.sum(k == b) - 1) for b in range(bins) if np.sum(k == b) > 1)
    return inside / max((len(mag) - bins), 1) / np.var(mag)


def fold():
    d = json.loads((HERE / "elsewhere.json").read_text(encoding="utf-8"))["stars"]
    where = {**{x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]},
             **{x["source_id"]: x for x in json.loads((HERE / "guard" / "supported" / "ranked.json").read_text(encoding="utf-8"))["stars"]}}
    rng, out = np.random.default_rng(5), {}
    for s, v in d.items():
        for o in v["ZTF alerts (ALeRCE)"]:
            c = o["class"] or ""
            if "lc_classifier" not in c or (o["alerts"] or 0) < LEAST or c.startswith(("SNIa", "AGN")):
                continue
            obj = get(ALERCE + o["oid"]).json()
            feats = [f for f in get(ALERCE + o["oid"] + "/features").json() if f["name"] == "Multiband_period" and f["value"]]
            period = next((f["value"] for f in feats if not f["version"].endswith("transitional")), feats[0]["value"] if feats else None)
            det = [x for x in get(ALERCE + o["oid"] + "/detections").json() if x.get("magpsf_corr") is not None and x.get("isdiffpos") == 1]
            x = where[s]
            row = {"oid": o["oid"], "class": c, "arcsec from the star": round(apart(x["ra"], x["dec"], obj["meanra"], obj["meandec"]), 2), "period": period, "folded": {}}
            for fid, band in ((1, "g"), (2, "r")):
                t = np.array([y["mjd"] for y in det if y["fid"] == fid])
                m = np.array([y["magpsf_corr"] for y in det if y["fid"] == fid])
                if not period or len(t) < LEAST:
                    continue
                th = theta((t / period) % 1, m)
                chance = [theta((t / period) % 1, rng.permutation(m)) for _ in range(SHUFFLES)]
                fade = [round(float(((np.mean(f["mjd"]) / period) % 1)), 3) for f in x.get("fades", [])]
                row["folded"][band] = {"alerts": len(t), "swing": round(float(np.percentile(m, 95) - np.percentile(m, 5)), 3), "theta": round(float(th), 3),
                                       "share of shuffles as low": round(float(np.mean(np.array(chance) <= th)), 3), "phase of Gaia's fades": fade,
                                       "phase of the faintest alert": round(float((t[np.argmax(m)] / period) % 1), 3)}
            out.setdefault(s, []).append(row)
            print(s, json.dumps(row), flush=True)
    (HERE / "fold.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def ned():
    """NED's objects within WITHIN_NED of each not explained star; NED sits at IPAC, not CDS."""
    import astropy.units as u
    from astropy.coordinates import SkyCoord
    from astroquery.ipac.ned import Ned
    out = {}
    for n, (s, x) in enumerate(stars().items(), 1):
        for attempt in range(TRIES):
            try:
                t = Ned.query_region(SkyCoord(x["ra"], x["dec"], unit="deg"), radius=WITHIN_NED * u.arcsec)
                out[s] = [{"name": str(r["Object Name"]), "type": str(r["Type"]) if "Type" in t.colnames else str(r["Phys Type"]),
                           "arcsec": round(float(r["Separation"]) * 60, 2), "redshift": None if np.ma.is_masked(r["Redshift (z)"]) else float(r["Redshift (z)"])}
                          for r in t]
                break
            except Exception as e:  # astroquery raises its own kinds for 'nothing there' and for a failed call
                if "No object found" in str(e) or "no objects" in str(e).lower():
                    out[s] = []
                    break
                out[s] = {"not answered": str(e)[:160]}
        if n % 20 == 0:
            print(f"{n} of {len(out)}", flush=True)
    count = {"stars": len(out), "with a NED object": sum(isinstance(v, list) and bool(v) for v in out.values()),
             "not answered": sum(isinstance(v, dict) for v in out.values())}
    (HERE / "ned.json").write_text(json.dumps({"count": count, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(count)
    for s, v in out.items():
        if isinstance(v, list) and v:
            print(s, json.dumps(v)[:300])


if __name__ == "__main__":
    import sys
    {"fold": fold, "ned": ned}.get((sys.argv[1:] or [""])[0], main)()
