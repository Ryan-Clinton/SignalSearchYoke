"""Where do our stars sit in Gaia DR4's own map of behaviour, and which stars of it are alone? (S20, looked at after, not a test fixed first)

    .venv-gaia\\Scripts\\python tools/gaia_unsupervised.py sample     data/analysis/gaia_overlap/unsupervised/sample.csv
    .venv-gaia\\Scripts\\python tools/gaia_unsupervised.py ours       data/analysis/gaia_overlap/unsupervised/ours.csv
    .venv-gaia\\Scripts\\python tools/gaia_unsupervised.py map        data/analysis/gaia_overlap/unsupervised/map.json, sample_alone.csv
    .venv-gaia\\Scripts\\python tools/gaia_unsupervised.py steady     unsupervised/steady.json: whether the sample's most alone stay so (S26)
    .venv-gaia\\Scripts\\python tools/gaia_unsupervised.py checks     unsupervised/steady_checked.json: what the steady most alone are (S26)
    python tools/gaia_unsupervised.py light                         unsupervised/steady_light.json: the neither's light (needs asassnV3 and pyarrow)
    python tools/gaia_unsupervised.py near                          unsupervised/near_checked.json, near_light.json: the 100 nearest Tabby's star, checked as the steady (S20)
    .venv-gaia\\Scripts\\python tools/gaia_unsupervised.py mismatch   unsupervised/mismatch.json: classed stars among another kind (S26)
    .venv-gaia\\Scripts\\python tools/gaia_unsupervised.py whose      unsupervised/mismatch_vsx.json: VSX's word on the well-kept classes' mismatches
    .venv-gaia\\Scripts\\python tools/gaia_unsupervised.py groups     unsupervised/groups.json: rare groups within the well-kept classes (S26)
    .venv-gaia\\Scripts\\python tools/gaia_unsupervised.py lpv        unsupervised/groups_lpv.json: the bright long-period groups in Gaia's long-period table
    .venv-gaia\\Scripts\\python tools/gaia_unsupervised.py scan       unsupervised/scan.json: whose light follows the scan angle (S26)

`gaiadr4.vari_unsupervised` gives each variable source the place of its light curve and spectra in an 18-dimensional space learnt without
classes (Huijse et al., arXiv:2612.03624), by one of two models (VADE_BRIGHT, G 15 and brighter; VADE_FAINT; places from different models are
not comparable), with each coordinate's error and a two-dimensional view. It publishes no score of how odd a star is; this makes one.

- **sample:** every source of the table in 120 HEALPix level-5 pixels chosen at random (seed 20261223), read by source_id ranges (a source_id
  holds its level-12 pixel), as the crowd to measure against. A join with gaia_source's random_index timed out at the archive. Each pixel is read
  in pages ordered by source_id, so no reply is cut at the archive's row limit (50,000 for a quick query; two pixels were, at first).
- **ours:** the 529 short-fade stars (fades/confidence.json, with their grade), the stars of S6, Tabby's star (KIC 8462852, Gaia DR3
  2081900940499099136), and as stars of known kind, Tzanidakis and others' 81 ZTF dippers and Kostov and others' 97 TESS quadruples (19 of
  them among our eclipsing pairs).
- **map:** within each model, the coordinates the model uses (the unused ones, DEAD, dropped; checked: they sit within 0.005 of zero) put on the
  sample's own scale (median and spread of each); for each star the mean distance to its K nearest in the sample (a KD-tree), and the share
  of the sample less alone than that (each of the sample's own K nearest, itself left out): near 1, a star few others behave like. In the
  bright model, how near each star is to Tabby's star, as the share of the sample nearer. A star of ours that is also in the sample is not
  counted as its own neighbour. The coordinates' published errors, on the same scale, are kept beside it (the median over the coordinates):
  they are the model's resolution at that place, not the noise of the measurements (Huijse and others).
- **What the map can see:** each light curve enters folded at twice its main period, with its spectra; one or two dips barely move a star's
  place, so being alone here speaks mostly of spectra and of steady variation, and a fading star that is not alone is not thereby shown
  ordinary. Sources whose light follows Gaia's scan angle stay in the table unflagged (18% of the bright model, 45% of the faint); a star
  enters only with a variability probability over 0.5 and 40 transits or more.
  The sample's own most alone, and those nearest Tabby's star, are written out as new stars to look at (sample_alone.csv).
- **steady (S26):** the sample's TOP most alone in each model, ranked again on the coordinates as published (not put on the sample's scale),
  and DRAWS times with every coordinate of every source moved at random by its own published error (seed 1): how many of the TOP stay in the
  TOP, and the share of the sample less alone each first-ranked star keeps. A ranking that moves within the model's own resolution is not
  one to read star by star.
"""
import csv
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import catalogues

HERE = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap" / "unsupervised"
FADES = HERE.parent / "fades"
WAITS = (20, 60, 180, 600)
COLUMNS = "source_id, model_name, visualization_coordinate1, visualization_coordinate2, latent_coordinates"
FIELDS = ["source_id", "model_name", "visualization_coordinate1", "visualization_coordinate2", "latent_coordinates", "latent_coordinates_error"]
PAGE, CAP = 40000, 50000
PIXELS, LEVEL, SEED, K = 120, 5, 20261223, 10
DEAD = {"VADE_BRIGHT": (1, 5, 14), "VADE_FAINT": (4, 12, 14, 17)}     # coordinates the models leave unused (Huijse et al.), counted from 0
TABBY = "2081900940499099136"
S6 = ["6109325588241559296", "458026719880692096", "1861222084858776576", "4474736351929729024", "2228172687493835392", "1972169512563266560",
      "5828427167959562752", "2056352761339940608", "370895959591587712", "469659419765261312", "1983808186729549696"]
TOP = 200
STEADY = 0.999                  # least share less alone over the draws: the top 0.1 per cent in every draw
VSX_WITHIN = 5                  # arcseconds


def ask(query):
    """The rows of an ADQL query, from ESA's archive or Potsdam's (catalogues.gaia), every route asked again after each wait."""
    return catalogues.gaia(query, timeout=600, waits=WAITS)[0]


def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def pixel(lo, hi):
    """Every source with lo <= source_id <= hi, in pages, so that no reply is cut short."""
    rows, start = [], lo
    while True:
        got = ask(f"SELECT TOP {PAGE} {COLUMNS}, latent_coordinates_error FROM gaiadr4.vari_unsupervised WHERE source_id BETWEEN {start} AND {hi} ORDER BY source_id")
        rows += got
        if len(got) < PAGE:
            return rows
        start = int(got[-1]["source_id"]) + 1


def sample():
    HERE.mkdir(parents=True, exist_ok=True)
    pixels = np.random.default_rng(SEED).choice(12 * 4 ** LEVEL, PIXELS, replace=False)
    step = 4 ** (12 - LEVEL) * 2 ** 35
    parts = HERE / "sample_parts"
    parts.mkdir(exist_ok=True)

    def one(p):
        path, whole, errors = parts / f"{p}.csv", parts / f"{p}.whole", parts / f"{p}.errors"
        kept = sum(1 for _ in open(path, encoding="utf-8")) - 1 if path.exists() else None
        if kept is None or not errors.exists() or (not whole.exists() and kept >= CAP):   # in pages; a part read before without its errors is read again
            write(path, pixel(int(p) * step, (int(p) + 1) * step - 1))
            whole.touch()
            errors.touch()
        return path
    with ThreadPoolExecutor(4) as pool:
        for n, _ in enumerate(pool.map(one, pixels), 1):
            if n % 10 == 0:
                print(f"{n} of {PIXELS} pixels", flush=True)
    rows = [r for p in pixels for r in csv.DictReader(open(parts / f"{p}.csv", encoding="utf-8"))]
    write(HERE / "sample.csv", rows)
    print(f"{len(rows)} sources in the sample", flush=True)


def known():
    """{source_id: kind} of the stars of known kind: the ZTF dippers and Kostov's quadruples."""
    out = {r["source_id"].strip(): "ZTF dipper" for r in csv.DictReader(open(HERE.parent / "inputs" / "tz2025_dippers.csv", encoding="utf-8"))}
    text, _ = catalogues.vizier({"-source": "J/ApJS/259/66", "-out.max": 1000, "-out": "Gaia"})
    out.update({x.strip(): "Kostov quadruple" for x in text.splitlines() if x.strip().isdigit() and len(x.strip()) > 12})
    return out


def ours():
    HERE.mkdir(parents=True, exist_ok=True)
    kinds = known()
    names = sorted(set(json.loads((FADES / "confidence.json").read_text(encoding="utf-8"))) | set(S6) | {TABBY} | set(kinds))
    rows = []
    for i in range(0, len(names), 300):
        rows += ask(f"SELECT {COLUMNS}, latent_coordinates_error FROM gaiadr4.vari_unsupervised WHERE source_id IN ({','.join(names[i:i + 300])})")
    write(HERE / "ours.csv", rows)
    (HERE / "known.json").write_text(json.dumps(kinds, indent=1) + "\n", encoding="utf-8")
    print(f"{len(rows)} of {len(names)} of ours are in the map: " + ", ".join(
        f"{k} {sum(r['source_id'] in [s for s, v in kinds.items() if v == k] for r in rows)} of {list(kinds.values()).count(k)}" for k in sorted(set(kinds.values()))), flush=True)


def vector(text):
    return [float(v) if v.strip() else np.nan for v in text.strip("()[]{} ").split(",")] if text.strip("()[]{} ") else [np.nan] * WIDE


def latent(rows, model, key="latent_coordinates"):
    return np.delete(np.array([vector(r[key]) for r in rows]), DEAD.get(model, ()), axis=1)


DRAWS = 5
WIDE = 18                                       # coordinates in a latent vector; an empty one is unknown in each


def checks(stars=None, name="steady_checked.json"):
    """The steady most alone (least share over the draws at least STEADY, and in the top unscaled): Gaia's record and class, and VSX within VSX_WITHIN".

    Fixed 25 December 2026, before any of these stars' records was read: **listed** where VSX has an entry within VSX_WITHIN arcseconds;
    **classed** where not, and Gaia DR4 gives a best class; **neither** otherwise. The neither go on to their light (ZTF, ASAS-SN, TESS).
    """
    from concurrent.futures import ThreadPoolExecutor

    import gaia_rank
    if stars is None:
        top = json.loads((HERE / "steady.json").read_text(encoding="utf-8"))
        stars = {x["source_id"]: model for model, v in top.items() for x in v["stars"]
                 if x["in the top unscaled"] and (x["least share less alone over the draws"] or 0) >= STEADY}
    rows = ask("SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, ruwe, phot_variable_best_class FROM gaiadr4.gaia_source "
               f"WHERE source_id IN ({','.join(stars)})")
    print(len(stars), "steady stars;", len(rows), "records", flush=True)

    def one(r):
        try:
            return r["source_id"], gaia_rank.known(r["ra"], r["dec"], within=VSX_WITHIN)
        except Exception as e:                   # noqa: BLE001 (said, not dropped)
            return r["source_id"], f"not read: {e}"[:100]
    with ThreadPoolExecutor(4) as pool:
        vsx = dict(pool.map(one, rows))
    out, count = {}, {}
    for r in rows:
        v = vsx[r["source_id"]]
        kind = "not read" if isinstance(v, str) else "listed" if v else "classed" if r["phot_variable_best_class"] else "neither"
        out[r["source_id"]] = r | {"model": stars[r["source_id"]], "vsx": v, "kind": kind}
        key = (stars[r["source_id"]], kind)
        count[" ".join(key)] = count.get(" ".join(key), 0) + 1
    classes = {}
    for r in out.values():
        c = r["phot_variable_best_class"] or "none"
        classes[c] = classes.get(c, 0) + 1
    result = {"rule": "tools/gaia_unsupervised.py " + ("checks" if name == "steady_checked.json" else "near"), "steady": len(stars), "records": len(rows), "count": count,
              "Gaia classes": dict(sorted(classes.items(), key=lambda a: -a[1])), "stars": out}
    (HERE / name).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "stars"}))


def near():
    """S20's last step, fixed before any of these stars' records or light was read (27 December 2026): the 100 sample stars nearest Tabby's
    star in the bright model (sample_alone.csv, "near Tabby's star") through the checks the steady most alone had, by the same rules:
    `checks` (listed in VSX within VSX_WITHIN, classed by Gaia, or neither; unsupervised/near_checked.json), then `light` for the neither
    (G only, borne out, not borne out, unsettled; unsupervised/near_light.json). The crowded-patch mark is worked out among these stars."""
    rows = list(csv.DictReader(open(HERE / "sample_alone.csv", encoding="utf-8")))
    stars = {r["source_id"]: r["model"] for r in rows if r["why"] == "near Tabby's star"}
    checks(stars, "near_checked.json")
    light("near_checked.json", "near_light.json")


CROWDED = 3.0                   # a patch holding this many times the steady stars its share of the sample would give, and 3 or more


def light(name="steady_checked.json", into="steady_light.json"):
    """The neither of `checks`: Gaia's light, its colours, ZTF and ASAS-SN, and whether it sits in a crowded patch.

    Fixed 25 December 2026, before any of these stars' light was read. Gaia DR4's epoch light from ESA's bulk files (the measurements
    gaia_second_way.read keeps). Gaia's swing is G's 5th to 95th percentile; each survey's (ZTF, ASAS-SN) by gaia_second_way.survey.
    **G only**: gaia_second_way.colours says a colour goes against most faint visits, by the median or by the first visits, or neither
    test finds a faint visit both colours bear out while 5 or more are faint in G. **Borne out**: not G only, and a survey with a swing at
    least half Gaia's. **Not borne out**: not G only, and every survey that answered swings under a quarter of Gaia's. **Unsettled**:
    the rest (no survey answered, or between). A star in a patch with CROWDED times its expected share of steady stars is marked, not judged.
    """
    import pyarrow as pa
    import pyarrow.compute
    import pyarrow.parquet

    import gaia_second_way as sw
    from gaia_curves import blocks, bulk_folders
    from gaia_eclipse import measurements
    from gaia_inject import COLUMNS
    from gaia_rare import ztf
    d = json.loads((HERE / name).read_text(encoding="utf-8"))["stars"]
    stars = {k: v for k, v in d.items() if v["kind"] == "neither"}
    pix = lambda sid: int(sid) // (34359738368 * 4 ** 7)          # noqa: E731 (a source_id's HEALPix level-5 pixel)
    crowd = list(csv.DictReader(open(HERE / "sample.csv", encoding="utf-8")))
    crowded = set()
    for model in {v["model"] for v in d.values()}:
        n, k = {}, {}
        for r in crowd:
            if r["model_name"] == model:
                n[pix(r["source_id"])] = n.get(pix(r["source_id"]), 0) + 1
        for sid, v in d.items():
            if v["model"] == model:
                k[pix(sid)] = k.get(pix(sid), 0) + 1
        total, kept = sum(n.values()), sum(k.values())
        crowded |= {(model, p) for p, c in k.items() if c >= 3 and c >= CROWDED * kept * n.get(p, 0) / total}
    folders, kept = bulk_folders(), HERE / "curves"
    kept.mkdir(exist_ok=True)
    out, count = {}, {}
    for sid, v in stars.items():
        path, why = kept / f"{sid}.parquet", None
        try:
            if not path.exists():
                got = pa.concat_tables(list(blocks(int(sid), folders, COLUMNS)))
                pa.parquet.write_table(got.filter(pa.compute.equal(got["source_id"], int(sid))), path)
            curve = sw.read([str(path)]).get(int(sid))
        except Exception as e:                   # noqa: BLE001 (said, not dropped)
            curve, why = None, f"{type(e).__name__} {e}"[:120]
        row = {"model": v["model"], "G": v["phot_g_mean_mag"], "crowded patch": (v["model"], pix(sid)) in crowded}
        if curve is None:
            row["verdict"] = "not read" + (f": {why}" if why else ": too few measurements")
        else:
            g = curve[1]
            swing = float(np.percentile(g, 95) - np.percentile(g, 5))
            c1, c2 = sw.colours(curve), sw.colours(curve, early=True)
            row |= {"Gaia": {"measurements": len(g), "swing": round(swing, 3), **(sw.survey(curve[0], g) or {})}, "colours": c1, "colours against its first visits": c2}
            for name, call in (("ZTF", lambda: ztf(sid, at=(float(v["ra"]), float(v["dec"])))), ("ASAS-SN", lambda: measurements(int(sid)))):
                try:
                    row[name] = sw.survey(*call()[:2])
                except (Exception, SystemExit) as e:
                    row[name] = {"not answered": f"{type(e).__name__} {e}"[:120]}
            g_only = "against" in (c1["colours"], c2["colours"]) or ("supported" not in (c1["colours"], c2["colours"]) and c1["faint visits"] >= 5)
            swings = [row[n]["swing"] for n in ("ZTF", "ASAS-SN") if row[n] and "swing" in row[n]]
            row["verdict"] = ("G only" if g_only else "borne out" if any(x >= swing / 2 for x in swings)
                              else "not borne out" if swings and all(x < swing / 4 for x in swings) else "unsettled")
        out[sid] = row
        key = row["verdict"].split(":")[0] + (" (crowded patch)" if row["crowded patch"] else "")
        count[key] = count.get(key, 0) + 1
        print(sid, json.dumps(row), flush=True)
    (HERE / into).write_text(json.dumps({"rule": "tools/gaia_unsupervised.py " + ("light" if into == "steady_light.json" else "near"), "count": count, "stars": out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(count))


FEWEST_IN_CLASS = 50            # a class needs this many in a model's sample to be judged


def classes():
    """{source_id: Gaia DR4's best class} of the sample's classed sources, read pixel by pixel (kept in sample_parts/PIXEL.classes.csv)."""
    pixels = np.random.default_rng(SEED).choice(12 * 4 ** LEVEL, PIXELS, replace=False)
    step = 4 ** (12 - LEVEL) * 2 ** 35
    parts = HERE / "sample_parts"

    def one(p):
        path = parts / f"{p}.classes.csv"
        if not path.exists():
            rows, start, hi = [], int(p) * step, (int(p) + 1) * step - 1
            while True:
                got = ask(f"SELECT TOP {PAGE} source_id, phot_variable_best_class FROM gaiadr4.gaia_source WHERE source_id BETWEEN {start} AND {hi} "
                          "AND phot_variable_best_class IS NOT NULL ORDER BY source_id")
                rows += got
                if len(got) < PAGE:
                    break
                start = int(got[-1]["source_id"]) + 1
            with open(path.with_suffix(".part"), "w", encoding="utf-8", newline="") as f:          # write() keeps the sample's own columns
                w = csv.DictWriter(f, ["source_id", "phot_variable_best_class"], extrasaction="ignore")
                w.writeheader()
                w.writerows(rows)
            path.with_suffix(".part").replace(path)
        return {r["source_id"]: r["phot_variable_best_class"] for r in csv.DictReader(open(path, encoding="utf-8"))}
    out = {}
    with ThreadPoolExecutor(4) as pool:
        for n, got in enumerate(pool.map(one, pixels), 1):
            out.update(got)
            if n % 10 == 0:
                print(f"{n} of {PIXELS} pixels' classes", flush=True)
    return out


def mismatch():
    """Classed stars that live among another kind in the map (S26).

    Fixed 25 December 2026, before any class of the sample was read. Within each model, the sample's coordinates on the sample's own
    scale as `map` puts them; of the sources Gaia DR4 gives a best class (classes with FEWEST_IN_CLASS or more in that model), each one's
    K nearest classed sources. **A mismatch**: none of the K shares its class. **Among another kind**: a mismatch whose K are 8 or more
    of one other class. Each class's share of mismatches is given; the stars among another kind are listed, with their K's class, and
    whether VSX has them (5 arcseconds) is asked next, not here.
    """
    from scipy.spatial import cKDTree
    kind = classes()
    crowd = list(csv.DictReader(open(HERE / "sample.csv", encoding="utf-8")))
    out = {"rule": "tools/gaia_unsupervised.py mismatch", "classed in the sample": 0, "models": {}}
    for model in sorted({r["model_name"] for r in crowd}):
        ref = [r for r in crowd if r["model_name"] == model]
        x = latent(ref, model)
        mid, spread = np.median(x, 0), 1.4826 * np.median(np.abs(x - np.median(x, 0)), 0)
        spread[spread == 0] = 1
        z = (x - mid) / spread
        names = np.array([kind.get(r["source_id"], "") for r in ref])
        sizes = {c: int((names == c).sum()) for c in set(names) if c}
        judged = np.flatnonzero(np.isin(names, [c for c, n in sizes.items() if n >= FEWEST_IN_CLASS]))
        out["classed in the sample"] += int((names != "").sum())
        near = cKDTree(z[judged]).query(z[judged], K + 1, workers=-1)[1][:, 1:]
        per, among = {}, []
        for row, i in enumerate(judged):
            mine, theirs = names[i], names[judged[near[row]]]
            miss = not (theirs == mine).any()
            c = per.setdefault(mine, {"in the sample": sizes[mine], "mismatches": 0})
            c["mismatches"] += int(miss)
            if miss:
                values, counts = np.unique(theirs, return_counts=True)
                if counts.max() >= 8:
                    among.append({"source_id": ref[i]["source_id"], "Gaia class": mine, "neighbours' class": str(values[counts.argmax()]), "of K": int(counts.max())})
        for c in per.values():
            c["share"] = round(c["mismatches"] / c["in the sample"], 3)
        out["models"][model] = {"sample": len(ref), "classed": int((names != "").sum()), "judged": len(judged),
                                "classes": dict(sorted(per.items(), key=lambda a: -a[1]["in the sample"])), "among another kind": among}
        print(model, len(judged), "judged;", sum(c["mismatches"] for c in per.values()), "mismatches;", len(among), "among another kind", flush=True)
    (HERE / "mismatch.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


KEPT_APART = 0.03               # a class mismatched this share or less is one the map keeps apart
VSX_KINDS = {"ECL": ("E", "EA", "EB", "EW"), "RR": ("RR",), "LPV": ("M", "SR", "L", "LPV", "MISC"),
             "DSCT|SXPHE": ("DSCT", "SXPHE", "HADS"), "AGN": ("AGN", "QSO", "BLLAC", "BLAZAR"), "SOLARLIKE": ("ROT", "BY", "SOLAR"),
             "ELL": ("ELL",), "YSO": ("YSO", "INS", "IN", "TTS", "CTTS", "WTTS", "UXOR", "FU"), "RS": ("RS",), "S": ("VAR", "S"),
             "GALAXY": ("GAL",)}


def vsx_kind(kind):
    """Gaia's class a VSX type falls in, by the first that its type begins with (the longest prefix first), or the type itself."""
    best = max(((c, p) for c, ps in VSX_KINDS.items() for p in ps if kind.upper().startswith(p)), key=lambda a: len(a[1]), default=None)
    return best[0] if best else kind


def whose():
    """VSX's word on the stars of well-kept classes that live among another kind (S26, mismatch.json).

    Fixed 25 December 2026, after mismatch.json was read (its 594 chosen after, as gaia-fades.md says) and before VSX was asked of any:
    the stars among another kind whose Gaia class is mismatched KEPT_APART or less in its model. VSX within VSX_WITHIN arcseconds, its
    type put in Gaia's classes (vsx_kind). **Gaia's class right**: VSX's type falls in it. **The map's right**: in the neighbours' class.
    **Neither**: in another. **Not listed**: VSX has none. Where VSX is right on Gaia's class, the star is of its kind and behaves like
    another, worth a look; where the map is, Gaia's class was wrong.
    """
    from concurrent.futures import ThreadPoolExecutor

    import gaia_rank
    d = json.loads((HERE / "mismatch.json").read_text(encoding="utf-8"))["models"]
    stars = {a["source_id"]: a | {"model": m} for m, v in d.items() for a in v["among another kind"]
             if v["classes"][a["Gaia class"]]["share"] <= KEPT_APART}
    ids = sorted(stars)
    place = {}
    for i in range(0, len(ids), 300):
        place.update({r["source_id"]: r for r in ask(f"SELECT source_id, ra, dec, phot_g_mean_mag FROM gaiadr4.gaia_source WHERE source_id IN ({','.join(ids[i:i + 300])})")})
    print(len(stars), "stars;", len(place), "places", flush=True)

    def one(sid):
        try:
            return sid, gaia_rank.known(place[sid]["ra"], place[sid]["dec"], columns="Type,Name", within=VSX_WITHIN)
        except Exception as e:                   # noqa: BLE001 (said, not dropped)
            return sid, f"not read: {e}"[:100]
    with ThreadPoolExecutor(4) as pool:
        vsx = dict(pool.map(one, [i for i in ids if i in place]))
    count = {}
    for sid in ids:
        a, v = stars[sid], vsx.get(sid, "not read: no place")
        if isinstance(v, str):
            verdict = "not read"
        elif not v:
            verdict = "not listed"
        else:
            kind = vsx_kind(v[0].split()[0])                    # the nearest entry's type (asked first, so the first word)
            a["VSX"], a["VSX as Gaia's class"] = v, kind
            verdict = "Gaia's class right" if kind == a["Gaia class"] else "the map's right" if kind == a["neighbours' class"] else "neither"
        a["verdict"], a["G"] = verdict, place.get(sid, {}).get("phot_g_mean_mag")
        key = a["Gaia class"] + " among " + a["neighbours' class"] + ": " + verdict
        count[key] = count.get(key, 0) + 1
    out = {"rule": "tools/gaia_unsupervised.py whose", "count": dict(sorted(count.items())), "stars": stars}
    (HERE / "mismatch_vsx.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out["count"], indent=0))


GROUP_LEAST, GROUP_SHARE = 10, 0.05


def groups():
    """Rare groups within the classes the map keeps apart (S26).

    Fixed 25 December 2026, before any grouping was run. Within each model, on the sample's own scale as `map`: the members of each class
    mismatched KEPT_APART or less (mismatch.json) and of FEWEST_IN_CLASS or more. Two members are linked when nearer than the class's
    median distance from a member to its K-th nearest fellow; a group is a set joined by links. **A rare group**: GROUP_LEAST members or
    more, under GROUP_SHARE of the class, and not the class's largest. For each: its members, its distance from the class's median place
    (in units of the class's median distance from it), and how many of the sample's patches of sky its members come from (one or two:
    a field or a scanning pattern more likely than a kind of star).
    """
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    kind = classes()
    kept = json.loads((HERE / "mismatch.json").read_text(encoding="utf-8"))["models"]
    crowd = list(csv.DictReader(open(HERE / "sample.csv", encoding="utf-8")))
    pix = lambda sid: int(sid) // (34359738368 * 4 ** 7)          # noqa: E731 (a source_id's HEALPix level-5 pixel)
    out = {"rule": "tools/gaia_unsupervised.py groups", "models": {}}
    for model in sorted({r["model_name"] for r in crowd}):
        ref = [r for r in crowd if r["model_name"] == model]
        x = latent(ref, model)
        mid, spread = np.median(x, 0), 1.4826 * np.median(np.abs(x - np.median(x, 0)), 0)
        spread[spread == 0] = 1
        z = (x - mid) / spread
        names = np.array([kind.get(r["source_id"], "") for r in ref])
        found = {}
        for c, v in kept[model]["classes"].items():
            if v["share"] > KEPT_APART:
                continue
            idx = np.flatnonzero(names == c)
            zc = z[idx]
            tree = cKDTree(zc)
            radius = float(np.median(tree.query(zc, K + 1, workers=-1)[0][:, -1]))
            pairs = tree.query_pairs(radius, output_type="ndarray")
            n, label = connected_components(coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(len(idx), len(idx))), directed=False)
            sizes = np.bincount(label)
            centre = np.median(zc, 0)
            usual = float(np.median(np.linalg.norm(zc - centre, axis=1)))
            rare = []
            for g in np.flatnonzero((sizes >= GROUP_LEAST) & (sizes < GROUP_SHARE * len(idx)) & (sizes < sizes.max())):
                members = idx[label == g]
                ids = [ref[i]["source_id"] for i in members]
                rare.append({"members": len(ids), "from the class's middle": round(float(np.linalg.norm(np.median(z[members], 0) - centre)) / usual, 2),
                             "patches of sky": len({pix(i) for i in ids}), "source_ids": ids})
            found[c] = {"members": len(idx), "radius": round(radius, 3), "groups": int(n), "largest": int(sizes.max()), "rare groups": rare}
            print(model, c, len(idx), "members;", n, "groups, largest", int(sizes.max()), ";", len(rare), "rare", flush=True)
        out["models"][model] = found
    (HERE / "groups.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def lpv():
    """The bright model's two rare long-period groups against the rest of their class, in gaiadr4.vari_long_period_variable (S26).

    Fixed 25 December 2026, after groups.json was read (the groups and their VSX types, as gaia-fades.md says) and before anything of
    the long-period table was read. **The prediction**: the group of 78 (BP-RP 3.5, almost none in VSX) holds a larger share of
    carbon-rich stars (chemical_type "C") than the rest of the class, by Fisher's one-sided test at 0.01; the Miras' group is given
    beside it. Also given, the medians of each: period (1 / model_phot_frequency), G amplitude, median_delta_wl_rp, score_lpv.
    """
    from scipy.stats import fisher_exact
    found = json.loads((HERE / "groups.json").read_text(encoding="utf-8"))["models"]["VADE_BRIGHT"]["LPV"]["rare groups"]
    kind = classes()
    crowd = [r["source_id"] for r in csv.DictReader(open(HERE / "sample.csv", encoding="utf-8")) if r["model_name"] == "VADE_BRIGHT"]
    members = [i for i in crowd if kind.get(i) == "LPV"]
    kept = HERE / "groups_lpv_rows.json"
    rows = json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else {}
    if not rows:
        for i in range(0, len(members), 300):
            rows.update({r["source_id"]: r for r in ask("SELECT source_id, chemical_type, model_phot_frequency, model_g_amplitude, median_delta_wl_rp, score_lpv "
                                                         f"FROM gaiadr4.vari_long_period_variable WHERE source_id IN ({','.join(members[i:i + 300])})")})
        kept.write_text(json.dumps(rows) + "\n", encoding="utf-8")
    print(len(members), "long-period members;", len(rows), "in the table", flush=True)

    def summary(ids):
        got = [rows[i] for i in ids if i in rows]
        first = lambda v: float(str(v).strip("()").split(",")[0])                         # noqa: E731 (a list, as frequencies are: its first, the main)
        num = lambda c: [first(r[c]) for r in got if r[c] not in ("", None, "()")]       # noqa: E731
        types = {}
        for r in got:
            types[r["chemical_type"] or "none"] = types.get(r["chemical_type"] or "none", 0) + 1
        period = [1 / f for f in num("model_phot_frequency") if f > 0]
        med = lambda v: round(float(np.median(v)), 3) if v else None                     # noqa: E731
        return {"stars": len(ids), "in the table": len(got), "chemical type": types, "period (median, days)": med(period),
                "G amplitude (median)": med(num("model_g_amplitude")), "median_delta_wl_rp (median)": med(num("median_delta_wl_rp")),
                "score_lpv (median)": med(num("score_lpv"))}
    out = {"rule": "tools/gaia_unsupervised.py lpv", "groups": {}}
    grouped = set()
    for g in found:
        grouped |= set(g["source_ids"])
    rest = [i for i in members if i not in grouped]
    out["rest of the class"] = summary(rest)
    for g in found:
        mine = summary(g["source_ids"])
        c_in = sum(rows[i]["chemical_type"] == "C" for i in g["source_ids"] if i in rows)
        c_rest = sum(rows[i]["chemical_type"] == "C" for i in rest if i in rows)
        n_in, n_rest = mine["in the table"], out["rest of the class"]["in the table"]
        mine["carbon-rich against the rest (Fisher, one-sided)"] = float(fisher_exact([[c_in, n_in - c_in], [c_rest, n_rest - c_rest]], alternative="greater").pvalue)
        out["groups"][f"{g['members']} members"] = mine
    (HERE / "groups_lpv.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


SCAN_SIG, CROWD_DRAW = 5.0, 2000


def scan():
    """Whose light follows Gaia's scan angle, from gaiadr4.spurious_signal (S26).

    Fixed 25 December 2026, before anything of spurious_signal was read. **Flagged**: phot_g_scanangle_sig24 SCAN_SIG or more (G's
    variation with the scan angle's second and fourth harmonics, in units of its error); a source not in the table is not flagged.
    **The prediction**: the bright long-period group of 78 (groups_lpv.json: median amplitude 0.011 mag) is flagged more often than the rest
    of its class, by Fisher's one-sided test at 0.01. Given beside it, not predicted: the Miras' group, the 159 steady most alone and their
    78 neither, the two periodic stars, against CROWD_DRAW of the sample drawn at random (seed 1) in each model.
    """
    from scipy.stats import fisher_exact
    found = json.loads((HERE / "groups.json").read_text(encoding="utf-8"))["models"]["VADE_BRIGHT"]["LPV"]["rare groups"]
    kind = classes()
    crowd = list(csv.DictReader(open(HERE / "sample.csv", encoding="utf-8")))
    bright = [r["source_id"] for r in crowd if r["model_name"] == "VADE_BRIGHT"]
    rng = np.random.default_rng(1)
    draw = {m: list(rng.choice([r["source_id"] for r in crowd if r["model_name"] == m], CROWD_DRAW, replace=False)) for m in ("VADE_BRIGHT", "VADE_FAINT")}
    checked = json.loads((HERE / "steady_checked.json").read_text(encoding="utf-8"))["stars"]
    sets = {"long-period, rest of the class": [i for i in bright if kind.get(i) == "LPV" and not any(i in g["source_ids"] for g in found)]}
    for g in found:
        sets[f"long-period group of {g['members']}"] = g["source_ids"]
    sets |= {"steady most alone": list(checked), "steady most alone, neither": [k for k, v in checked.items() if v["kind"] == "neither"],
             "the two periodic": ["5606956011099392128", "4255777403058711808"],
             "sample drawn, bright": draw["VADE_BRIGHT"], "sample drawn, faint": draw["VADE_FAINT"]}
    ids = sorted({i for v in sets.values() for i in v})
    kept = HERE / "scan_rows.json"
    sig = json.loads(kept.read_text(encoding="utf-8")) if kept.exists() else {}
    if not sig:
        for i in range(0, len(ids), 300):
            sig.update({r["source_id"]: r["phot_g_scanangle_sig24"] for r in ask("SELECT source_id, phot_g_scanangle_sig24 FROM gaiadr4.spurious_signal "
                                                                                  f"WHERE source_id IN ({','.join(ids[i:i + 300])})")})
            if (i // 300) % 10 == 0:
                print(f"{i + 300} of {len(ids)} asked", flush=True)
        kept.write_text(json.dumps(sig) + "\n", encoding="utf-8")
    flagged = lambda i: sig.get(i) not in (None, "") and float(sig[i]) >= SCAN_SIG                    # noqa: E731
    out = {"rule": "tools/gaia_unsupervised.py scan", "sets": {}}
    for name, v in sets.items():
        out["sets"][name] = {"stars": len(v), "in the table": sum(i in sig for i in v), "flagged": sum(flagged(i) for i in v),
                             "share flagged": round(sum(flagged(i) for i in v) / len(v), 3) if v else None}
    rest = sets["long-period, rest of the class"]
    for g in found:
        mine = sets[f"long-period group of {g['members']}"]
        a, b = sum(flagged(i) for i in mine), sum(flagged(i) for i in rest)
        out["sets"][f"long-period group of {g['members']}"]["against the rest (Fisher, one-sided)"] = float(fisher_exact([[a, len(mine) - a], [b, len(rest) - b]], alternative="greater").pvalue)
    (HERE / "scan.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


def steady():
    from scipy.spatial import cKDTree
    crowd = list(csv.DictReader(open(HERE / "sample.csv", encoding="utf-8")))
    out = {}
    rng = np.random.default_rng(1)

    def ranked(z):
        alone = cKDTree(z).query(z, K + 1, workers=-1)[0][:, 1:].mean(1)
        return alone, np.argsort(-alone)[:TOP]
    for model in sorted({r["model_name"] for r in crowd}):
        ref = [r for r in crowd if r["model_name"] == model]
        x, e = latent(ref, model), latent(ref, model, "latent_coordinates_error")
        mid, spread = np.median(x, 0), 1.4826 * np.median(np.abs(x - np.median(x, 0)), 0)
        spread[spread == 0] = 1
        _, top = ranked((x - mid) / spread)
        first = set(top.tolist())
        _, raw = ranked(x)
        raw = set(raw.tolist())
        kept, shares = [], []
        known = int(np.isfinite(e).all(1).sum())
        for _ in range(DRAWS if known else 0):           # the sample was read without its errors (empty in every row): no draw can be made
            alone, again = ranked((x + rng.normal(size=x.shape) * np.nan_to_num(e) - mid) / spread)
            kept.append(len(first & set(again.tolist())))
            order = np.sort(alone)
            shares.append(np.searchsorted(order, alone[top]) / len(order))
        shares = np.array(shares) if shares else np.full((1, TOP), np.nan)
        out[model] = {"sample": len(ref), "top": TOP, "kept in the top, unscaled": len(first & raw),
                      "sources with their errors": known, "kept in the top, each draw within the errors": kept or None,
                      "median error over the median spread": round(float(np.nanmedian(e / spread)), 3),
                      "stars": [{"source_id": ref[i]["source_id"], "least share less alone over the draws": None if np.isnan(shares[:, n]).all() else round(float(np.nanmin(shares[:, n])), 5),
                                 "in the top unscaled": bool(i in raw)} for n, i in enumerate(top)]}
        print(model, {k: v for k, v in out[model].items() if k != "stars"}, flush=True)
    (HERE / "steady.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def chart():
    from scipy.spatial import cKDTree
    crowd = list(csv.DictReader(open(HERE / "sample.csv", encoding="utf-8")))
    mine = list(csv.DictReader(open(HERE / "ours.csv", encoding="utf-8")))
    kinds = json.loads((HERE / "known.json").read_text(encoding="utf-8"))
    grade = {s: v["level"] for s, v in json.loads((FADES / "confidence.json").read_text(encoding="utf-8")).items()}

    def label(s):
        return grade.get(s) or kinds.get(s) or ("S6" if s in S6 else "Tabby's star" if s == TABBY else None)
    out, new = {"sample": {}, "stars": {}}, []
    for model in sorted({r["model_name"] for r in crowd}):
        ref = [r for r in crowd if r["model_name"] == model]
        x = latent(ref, model)
        mid, spread = np.median(x, 0), 1.4826 * np.median(np.abs(x - np.median(x, 0)), 0)
        spread[spread == 0] = 1
        z = (x - mid) / spread
        tree = cKDTree(z)
        alone = tree.query(z, K + 1, workers=-1)[0][:, 1:].mean(1)
        order = np.sort(alone)
        out["sample"][model] = len(ref)
        tabby = next((r for r in mine if r["source_id"] == TABBY and r["model_name"] == model), None)
        tz = (latent([tabby], model)[0] - mid) / spread if tabby else None
        from_tabby = np.sqrt(((z - tz) ** 2).sum(1)) if tabby else None
        for i in np.argsort(-alone)[:TOP]:
            new.append({"source_id": ref[i]["source_id"], "model": model, "why": "alone", "share less alone": round(float(np.searchsorted(order, alone[i]) / len(order)), 5), "from Tabby's star": ""})
        if tabby:
            for i in np.argsort(from_tabby)[:TOP // 2]:
                new.append({"source_id": ref[i]["source_id"], "model": model, "why": "near Tabby's star", "share less alone": round(float(np.searchsorted(order, alone[i]) / len(order)), 5), "from Tabby's star": round(float(from_tabby[i]), 3)})
        here = [r for r in mine if r["model_name"] == model]
        if not here:
            continue
        mz = (latent(here, model) - mid) / spread
        err = latent(here, model, "latent_coordinates_error") / spread
        near, at = tree.query(mz, K + 1, workers=-1)
        same = np.array([[ref[j]["source_id"] == r["source_id"] if j < len(ref) else False for j in row] for r, row in zip(here, at)])
        dist = np.array([d[~s][:K].mean() for d, s in zip(near, same)])        # a star of ours drawn into the sample is not its own neighbour
        for r, a, p, e in zip(here, dist, mz, err):
            row = {"model": model, "grade": label(r["source_id"]), "alone": round(float(a), 3),
                   "share of the sample less alone": round(float(np.searchsorted(order, a) / len(order)), 4),
                   "model resolution there": round(float(np.median(e)), 3), "view": [round(float(r["visualization_coordinate1"]), 3), round(float(r["visualization_coordinate2"]), 3)]}
            if tabby:
                d = float(np.sqrt(((p - tz) ** 2).sum()))
                row["from Tabby's star"] = round(d, 3)
                row["share of the sample nearer Tabby's star"] = round(float((from_tabby < d).mean()), 5)
            out["stars"][r["source_id"]] = row
    (HERE / "map.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    with open(HERE / "sample_alone.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["source_id", "model", "why", "share less alone", "from Tabby's star"])
        w.writeheader()
        w.writerows(new)
    stars = out["stars"]
    print(f"sample: {out['sample']}; {len(stars)} of ours placed")
    by = {}
    for v in stars.values():
        by.setdefault(v["grade"], []).append(v["share of the sample less alone"])
    for g, v in sorted(by.items(), key=lambda a: -len(a[1])):
        print(f"  {g}: {len(v)}, median share less alone {np.median(v):.3f}, over 0.99: {sum(x > 0.99 for x in v)}")
    print("the most alone of ours:")
    for s, v in sorted(stars.items(), key=lambda a: -a[1]["share of the sample less alone"])[:20]:
        print(f"  {s} {v['grade']} {v['model']} {v['share of the sample less alone']} (model resolution {v['model resolution there']}, alone {v['alone']})")
    far, nearer = "from Tabby's star", "share of the sample nearer Tabby's star"
    print("ours nearest Tabby's star (share of the sample nearer):")
    for s, v in sorted(((s, v) for s, v in stars.items() if far in v and s != TABBY), key=lambda a: a[1][far])[:15]:
        print(f"  {s} {v['grade']} {v[far]} {v[nearer]}")


if __name__ == "__main__":
    {"sample": sample, "ours": ours, "map": chart, "steady": steady, "checks": checks, "light": light, "near": near, "mismatch": mismatch, "whose": whose, "groups": groups, "lpv": lpv, "scan": scan}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
