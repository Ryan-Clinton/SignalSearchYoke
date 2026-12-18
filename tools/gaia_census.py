"""What the census of Gaia's strange stars in the radio archive's beams is made
from (docs/gaia-dr4-proposal.md, step 1). Both downloads keep every answer and
go on from where they stopped.

    python tools/gaia_census.py archive     every file record of the Breakthrough Listen archive
    python tools/gaia_census.py stars       DR4's position and brightness for each star of the
                                            dip catalogue's run list
    python tools/gaia_census.py count       which of those stars lie in a recorded radio beam

The archive's listing answers at most 10,000 rows, so it is asked by windows of
time, halved whenever an answer is full (the way SETI Commons' pointing audit
lists it). The run list, `15_runlist_classes_v1.csv` of Zenodo 25324447 (CC
BY-NC 4.0), has 46,337 stars; the catalogue's own file gives places for 17,929.

A recording's place is used only when it can be trusted (`place`): northern
records, southern ones SETI Commons' corrections cover, and Parkes' survey
fields whose beam lies where the 13-beam receiver puts it round the centre the
field is named for. Other southern records are counted and left out, since most
checked ones are wrong. Stars are taken at DR4's epoch: their motion in a few
years is far below a beam.

The catalogue's first and last event times are those of its first and last
marked measurements, not a dip's beginning and end, and several dips may lie
between them. So a recording between the two is only a star to look at again.
"""
import collections
import csv
import gzip
import hashlib
import io
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import requests

from gaia_overlap import COMMONS, GAIA_MJD, SPAN, fetch, unit

OUT = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap"
API = "http://seti.berkeley.edu/opendata/api/query-files"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
RUN_LIST = ("https://zenodo.org/api/records/25324447/files/15_runlist_classes_v1.csv/content",
            "f83de6b19917e5d3cc4c938a0c2a93f1691b8d1e4c510fe1871f8ca505f27de8")
CORRECTIONS = (f"https://raw.githubusercontent.com/torlakciksahin/seticommons/{COMMONS}"
               "/searches/bl-pointing-audit/results/position_corrections.csv.gz",
               "509529f8d8360ddf9405a18b5d6f7db2bf405355fd8cc3fda9bcca045bab7016")
OTHERS = {                      # lists in YourKey/gaia-dr4-anomalies at one commit
    "allsky_meta.csv": ("smooth one-sided dimmings, whole sky",
        "b6eba2778894bbfc59844decad187f6004a02d1bf22ca1491d6316ac03af4194"),
    "allsky2_meta.csv": ("dips over 0.15 mag and 8 sigma",
        "ab1fba805c2650ca8171ee6715d21bcd35945ce803953425b97e0ae4cf551206"),
    "allsky3_meta.csv": ("a third, wider selection",
        "c33f7cf9bbe111d7b30f98b073fe6944edc94a44792abc9cd51c0fc29cbf49d0"),
    "tz2025_dippers.csv": ("Tzanidakis et al. 2025's ZTF dippers",
        "8ef5ec0bf1200edc8f54a8c7719913d118014be778b907676eb06bf97afb19f5"),
}
OTHERS_AT = "https://raw.githubusercontent.com/YourKey/gaia-dr4-anomalies/d7acba0f4832604863311d03ddd11f58fc8761e1/data/"
FIELD = re.compile(r"G(\d+\.?\d*)([+-]\d+\.?\d*)(?:_.*)?$")
GALACTIC = np.array([[-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],     # ICRS to galactic
                     [0.4941094278755837, -0.4448296299600112, 0.7469822444972189],
                     [-0.8676661490190047, -0.1980763734312015, 0.4559837761750669]])
RINGS = (0.0, 29.3, 50.9)       # arcminutes of Parkes' 13 beams from the centre
RING_SLACK = 1.5
CAP = 10000
KEEP = ("id", "target", "ra", "decl", "mjd", "telescope", "center_freq", "file_type", "url", "size")
COLUMNS = ("source_id", "ra", "dec", "ref_epoch", "pmra", "pmdec", "parallax", "parallax_error", "phot_g_mean_mag",
           "phot_bp_mean_mag", "phot_rp_mean_mag")
PART = 500
THREADS = 3                     # requests at once to either server


def ask(call, tries=5):
    """call()'s reply, asked again after a pause when the server fails."""
    for k in range(tries):
        try:
            reply = call()
            if reply.status_code == 200:
                return reply
            why = f"{reply.status_code} {reply.text[-300:]}"
        except requests.RequestException as e:
            why = repr(e)
        if k < tries - 1:
            time.sleep(5 * 2 ** k)
    raise RuntimeError(why)


def keep(path, make):
    """make()'s JSON, from path when it is already there. Written whole or not at all."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        part.write_bytes(gzip.compress(json.dumps(make()).encode("utf-8")))
        part.replace(path)
    return json.loads(gzip.decompress(path.read_bytes()))


def window(lo, hi):
    params = {"target": "", "time-start": f"{lo:.6f}", "time-end": f"{hi:.6f}"}
    reply = ask(lambda: requests.get(API, params=params, timeout=600)).json()
    if reply.get("data") is None and reply.get("result") != "success":
        raise RuntimeError(f"{params}: {str(reply)[:200]}")
    return [{k: r.get(k) for k in KEEP} for r in reply.get("data") or []]


def archive():
    edges = [0.0, *(50000.0 + 64 * i for i in range(183)), 100000.0]
    todo, rows, whole = list(zip(edges, edges[1:])), {}, 0
    with ThreadPoolExecutor(THREADS) as pool:
        while todo:
            now, todo = todo, []
            got = pool.map(lambda w: keep(OUT / "archive" / f"{w[0]:.6f}_{w[1]:.6f}.json.gz", lambda: window(*w)), now)
            for (lo, hi), found in zip(now, got):
                if len(found) >= CAP:
                    todo += [(lo, (lo + hi) / 2), ((lo + hi) / 2, hi)]
                    continue
                whole += 1
                rows.update((r["id"], r) for r in found)
            print(f"{whole} windows whole, {len(rows)} files, {len(todo)} windows to go", flush=True)
    (OUT / "archive.json.gz").write_bytes(gzip.compress(json.dumps(sorted(rows.values(), key=lambda r: r["id"])).encode()))


def pinned(name, url, sha):
    """The path of an input, downloaded once and checked."""
    path = OUT / "inputs" / name
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(ask(lambda: requests.get(url, timeout=600)).content)
    got = hashlib.sha256(path.read_bytes()).hexdigest()
    if got != sha:
        raise SystemExit(f"{name}: SHA-256 {got}, expected {sha}")
    return path


def run_list():
    with open(pinned("15_runlist_classes_v1.csv", *RUN_LIST), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def stars():
    ids = sorted((r["source_id"] for r in run_list()), key=int)
    parts = [ids[i:i + PART] for i in range(0, len(ids), PART)]

    def part(p):
        query = f"SELECT {', '.join(COLUMNS)} FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(p)})"
        form = {"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}
        return list(csv.DictReader(io.StringIO(ask(lambda: requests.post(TAP, data=form, timeout=120)).text)))

    found = []
    with ThreadPoolExecutor(THREADS) as pool:
        for n, got in enumerate(pool.map(lambda p: keep(OUT / "stars" / f"{p[0]}_{p[-1]}.json.gz", lambda: part(p)), parts), 1):
            found += got
            if n % 10 == 0 or n == len(parts):
                print(f"{n} of {len(parts)} parts, {len(found)} stars", flush=True)
    missing = sorted(set(ids) - {r["source_id"] for r in found}, key=int)
    (OUT / "stars.json.gz").write_bytes(gzip.compress(json.dumps({"stars": found, "not_in_gaia_source": missing}).encode()))
    print(f"{len(found)} of {len(ids)} stars placed, {len(missing)} not in gaia_source")


def apart(a, b):
    """Arcminutes between two unit vectors."""
    return float(np.degrees(2 * np.arcsin(min(1.0, np.linalg.norm(a - b) / 2))) * 60)


def place(row, corrected):
    """A file's (kind, declination), the declination None when the record can't be trusted."""
    if row["url"] in corrected:
        dec = corrected[row["url"]]
        return ("corrected or checked", float(dec)) if dec else ("known wrong", None)
    field = FIELD.match(str(row["target"]).strip())
    if field and row["telescope"] == "Parkes":
        lon, lat = np.radians(float(field[1])), np.radians(float(field[2]))
        centre = GALACTIC.T @ np.array([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])
        off = apart(centre, unit(row["ra"], row["decl"]))
        on_ring = min(abs(off - r) for r in RINGS) <= RING_SLACK
        return ("field, on the receiver's pattern", row["decl"]) if on_ring else ("field, off the pattern", None)
    if row["decl"] >= 0:
        return "north", row["decl"]
    return "south, not checked", None


def half_width(telescope, mhz):
    """Half the half-power beam width in degrees: 12.6'/GHz at Green Bank, 14.0' at 1,382 MHz at Parkes."""
    return (12600 / mhz if telescope == "GBT" else 14.0 * 1382 / mhz) / 120


def looks(files, corrected):
    """Recordings: files of one telescope, name, minute and place together, at their middle frequency."""
    kinds, groups = collections.Counter(), collections.defaultdict(list)
    for r in files:
        if r["telescope"] not in ("GBT", "Parkes"):
            continue
        if r["ra"] is None or r["decl"] is None or not r["mjd"] or not r["center_freq"] or (r["ra"] == 0 and r["decl"] == 0):
            kinds["no place, time or frequency"] += 1
            continue
        kind, dec = place(r, corrected)
        kinds[kind] += 1
        if dec is not None:
            groups[r["telescope"], r["target"], round(r["mjd"] * 1440), round(r["ra"], 2), round(dec, 2)].append((r, dec, kind))
    out = []
    for (telescope, target, *_), got in groups.items():
        mhz = float(np.median([float(r["center_freq"]) for r, _, _ in got]))
        out.append({"telescope": telescope, "target": target, "mjd": got[0][0]["mjd"], "ra": got[0][0]["ra"],
                    "dec": got[0][1], "mhz": mhz, "field": got[0][2].startswith("field"), "url": got[0][0]["url"]})
    return out, kinds


def in_beams(places, beams, edge, chunk=500):
    """For each star the recordings whose half-power beam holds it."""
    for i in range(0, len(places), chunk):
        inside = places[i:i + chunk] @ beams.T >= edge
        for k in np.flatnonzero(inside.any(1)):
            yield i + int(k), np.flatnonzero(inside[k])


def count(files=None):
    files = files or json.loads(gzip.decompress((OUT / "archive.json.gz").read_bytes()))
    with gzip.open(pinned("position_corrections.csv.gz", *CORRECTIONS), "rt", encoding="utf-8", newline="") as f:
        corrected = {r["url"]: r["dec_corrected"] for r in csv.DictReader(f)}
    recordings, kinds = looks(files, corrected)
    beams = unit(np.array([r["ra"] for r in recordings]), np.array([r["dec"] for r in recordings]))
    edge = np.cos(np.radians([half_width(r["telescope"], r["mhz"]) for r in recordings]))
    mjd = np.array([r["mjd"] for r in recordings])
    field = np.array([r["field"] for r in recordings])

    placed = json.loads(gzip.decompress((OUT / "stars.json.gz").read_bytes()))
    listed = {r["source_id"]: r for r in run_list()}
    detail = {r["source_id"]: r for r in fetch("01_candidates_v1.csv")}
    stars = placed["stars"]
    places = unit(np.array([float(s["ra"]) for s in stars]), np.array([float(s["dec"]) for s in stars]))
    found = []
    for k, at in in_beams(places, beams, edge):
        star, more = stars[k], detail.get(stars[k]["source_id"], {})
        first, last = more.get("t_first_event"), more.get("t_last_event")
        between = None
        if first:
            first, last = float(first) + GAIA_MJD, float(last or first) + GAIA_MJD
            between = int(((mjd[at] >= first) & (mjd[at] <= last)).sum())
        found.append({**{c: star[c] for c in COLUMNS}, "class": listed[star["source_id"]]["candidate_class"],
                      "sign": listed[star["source_id"]]["event_sign"], "episodes": more.get("n_episodes"),
                      "first_marked_mjd": first or None, "last_marked_mjd": last or None,
                      "recordings": len(at), "nights": len({int(mjd[j]) for j in at}),
                      "recordings_in_gaia_span": int(((mjd[at] >= SPAN[0]) & (mjd[at] <= SPAN[1])).sum()),
                      "mjds": sorted({round(float(mjd[j]), 3) for j in at}),
                      "recordings_between_marks": between, "only_in_fields": bool(field[at].all()),
                      "bands_mhz": sorted({round(recordings[j]["mhz"]) for j in at}),
                      "targets": sorted({str(recordings[j]["target"]) for j in at})[:6]})

    others = {}
    for name, (what, sha) in OTHERS.items():
        with open(pinned(name, OTHERS_AT + name, sha), encoding="utf-8", newline="") as f:
            rows = list({r["source_id"]: r for r in csv.DictReader(f)}.values())
        where = unit(np.array([float(r["ra"]) for r in rows]), np.array([float(r["dec"]) for r in rows]))
        held = [{"source_id": rows[k]["source_id"], "ra": rows[k]["ra"], "dec": rows[k]["dec"], "recordings": len(at),
                 "nights": len({int(mjd[j]) for j in at}), "only_in_fields": bool(field[at].all()),
                 "also_in_run_list": rows[k]["source_id"] in listed,
                 "targets": sorted({str(recordings[j]["target"]) for j in at})[:6]} for k, at in in_beams(where, beams, edge)]
        others[name] = {"what": what, "stars": len(rows), "in_a_beam": held}

    def tally(some):
        return {"stars": len(some), "by_class": dict(collections.Counter(s["class"] for s in some)),
                "by_sign": dict(collections.Counter(s["sign"] or "none given" for s in some))}
    result = {"files": len(files), "file_places": dict(kinds), "recordings": len(recordings),
              "recordings_of_fields": int(field.sum()), "run_list": len(listed), "stars_placed": len(stars),
              "run_list_by_class": dict(collections.Counter(r["candidate_class"] for r in listed.values())),
              "in_a_beam": tally(found), "in_a_beam_of_a_named_target": tally([s for s in found if not s["only_in_fields"]]),
              "recorded_on_two_nights_or_more": sum(s["nights"] > 1 for s in found),
              "with_marked_times": sum(s["recordings_between_marks"] is not None for s in found),
              "recorded_between_marks": [s["source_id"] for s in found if s["recordings_between_marks"]],
              "other_lists": others, "stars": sorted(found, key=lambda s: int(s["source_id"]))}
    (OUT / "census.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k not in ("stars", "other_lists")}, indent=1))
    for name, o in others.items():
        held = o["in_a_beam"]
        print(f"{name}: {len(held)} of {o['stars']} in a beam, {sum(s['also_in_run_list'] for s in held)} of them in the run list too")


if __name__ == "__main__":
    {"archive": archive, "stars": stars, "count": count}[sys.argv[1]]()
