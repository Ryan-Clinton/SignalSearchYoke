"""Known elsewhere, beyond CDS (S27): the stars not explained, asked of services that do not sit with SIMBAD and VizieR.

    python tools/gaia_elsewhere.py       data/analysis/gaia_overlap/fades/elsewhere.json, for the not explained of confidence.json and of the guard's
                                         re-check (fades/guard/supported/confidence.json)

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

import requests

from gaia_fades_period import HERE

WITHIN_TESS, WITHIN_ZTF, WITHIN_SKY = 21.0, 2.0, 10.0      # arcseconds
EXOFOP = "https://exofop.ipac.caltech.edu/tess/download_{}.php?sort={}&output=csv"
ALERCE = "https://api.alerce.online/ztf/v1/objects/"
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
    for folder, source in ((HERE, "search"), (HERE / "guard" / "supported", "guard")):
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


if __name__ == "__main__":
    main()
