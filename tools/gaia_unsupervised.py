"""Where do our stars sit in Gaia DR4's own map of behaviour? (S20, looked at after, not a test fixed first)

    .venv-gaia\\Scripts\\python tools/gaia_unsupervised.py sample     data/analysis/gaia_overlap/unsupervised/sample.csv
    .venv-gaia\\Scripts\\python tools/gaia_unsupervised.py ours       data/analysis/gaia_overlap/unsupervised/ours.csv
    .venv-gaia\\Scripts\\python tools/gaia_unsupervised.py map        data/analysis/gaia_overlap/unsupervised/map.json

`gaiadr4.vari_unsupervised` gives each variable source the place of its light curve and spectra in an 18-dimensional space learnt without
classes, by one of two models (VADE_BRIGHT, VADE_FAINT; places from different models are not comparable), and a two-dimensional view.

- **sample:** every source of the table in 120 HEALPix level-5 pixels chosen at random (seed 20261223), read by source_id ranges (a source_id
  holds its level-12 pixel), as the crowd to measure against. A join with gaia_source's random_index timed out at the archive.
- **ours:** the 529 short-fade stars (fades/confidence.json, with their grade), the stars of S6, and Tabby's star (KIC 8462852, Gaia DR3
  2081900940499099136).
- **map:** within each model, the 18 coordinates put on the sample's own scale (median and spread of each); for each star the mean distance
  to its K nearest in the sample, and the share of the sample that is less alone than that (its own K nearest, itself left out): near 1, a
  star few others behave like. The coordinates the models leave unused are dropped (DEAD). And, in the bright model, how near each star is to Tabby's star, as the share of the sample nearer.
"""
import csv
import io
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import requests

HERE = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap" / "unsupervised"
FADES = HERE.parent / "fades"
TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
COLUMNS = "source_id, model_name, visualization_coordinate1, visualization_coordinate2, latent_coordinates"
PIXELS, LEVEL, SEED, K = 120, 5, 20261223, 10
DEAD = {"VADE_BRIGHT": (1, 5, 14), "VADE_FAINT": (4, 12, 14, 17)}     # coordinates the models leave unused (Huijse et al., arXiv:2612.03624)
TABBY = "2081900940499099136"
S6 = ["6109325588241559296", "458026719880692096", "1861222084858776576", "4474736351929729024", "2228172687493835392", "1972169512563266560",
      "5828427167959562752", "2056352761339940608", "370895959591587712", "469659419765261312", "1983808186729549696"]


def ask(query, tries=4):
    for k in range(tries):
        try:
            r = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": query}, timeout=600)
            if r.ok:
                return list(csv.DictReader(io.StringIO(r.text)))
            why = f"{r.status_code}"
        except requests.RequestException as e:
            why = type(e).__name__
        print(f"  the archive did not answer ({why}); asked again", flush=True)
    raise SystemExit("the archive did not answer")


def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["source_id", "model_name", "visualization_coordinate1", "visualization_coordinate2", "latent_coordinates"])
        w.writeheader()
        w.writerows(rows)


def sample():
    HERE.mkdir(parents=True, exist_ok=True)
    pixels = np.random.default_rng(SEED).choice(12 * 4 ** LEVEL, PIXELS, replace=False)
    step = 4 ** (12 - LEVEL) * 2 ** 35
    parts = HERE / "sample_parts"
    parts.mkdir(exist_ok=True)

    def one(p):
        path = parts / f"{p}.csv"
        if not path.exists():                      # read once, kept: a run stopped part way goes on from where it was
            write(path, ask(f"SELECT {COLUMNS} FROM gaiadr4.vari_unsupervised WHERE source_id BETWEEN {int(p) * step} AND {(int(p) + 1) * step - 1}"))
        return path
    with ThreadPoolExecutor(4) as pool:
        for n, _ in enumerate(pool.map(one, pixels), 1):
            if n % 10 == 0:
                print(f"{n} of {PIXELS} pixels", flush=True)
    rows = [r for p in pixels for r in csv.DictReader(open(parts / f"{p}.csv", encoding="utf-8"))]
    write(HERE / "sample.csv", rows)
    print(f"{len(rows)} sources in the sample", flush=True)


def ours():
    HERE.mkdir(parents=True, exist_ok=True)
    names = sorted(set(json.loads((FADES / "confidence.json").read_text(encoding="utf-8"))) | set(S6) | {TABBY})
    rows = []
    for i in range(0, len(names), 300):
        rows += ask(f"SELECT {COLUMNS} FROM gaiadr4.vari_unsupervised WHERE source_id IN ({','.join(names[i:i + 300])})")
    write(HERE / "ours.csv", rows)
    print(f"{len(rows)} of {len(names)} of ours are in the map", flush=True)


def latent(rows, model):
    x = np.array([[float(v) for v in r["latent_coordinates"].strip("()").split(",")] for r in rows])
    return np.delete(x, DEAD.get(model, ()), axis=1)


def knn(points, ref, k, skip_self=False):
    """Mean distance to the k nearest of `ref` for each point, in chunks."""
    out = np.empty(len(points))
    for i in range(0, len(points), 500):
        d = np.sqrt(((points[i:i + 500, None, :] - ref[None, :, :]) ** 2).sum(-1))
        d.sort(1)
        out[i:i + 500] = d[:, 1:k + 1].mean(1) if skip_self else d[:, :k].mean(1)
    return out


def chart():
    crowd = list(csv.DictReader(open(HERE / "sample.csv", encoding="utf-8")))
    mine = list(csv.DictReader(open(HERE / "ours.csv", encoding="utf-8")))
    grade = {s: v["level"] for s, v in json.loads((FADES / "confidence.json").read_text(encoding="utf-8")).items()}
    out = {"sample": {}, "stars": {}}
    for model in sorted({r["model_name"] for r in crowd}):
        ref = [r for r in crowd if r["model_name"] == model]
        x = latent(ref, model)
        mid, spread = np.median(x, 0), 1.4826 * np.median(np.abs(x - np.median(x, 0)), 0)
        spread[spread == 0] = 1
        z = (x - mid) / spread
        alone = knn(z, z, K, skip_self=True)
        out["sample"][model] = len(ref)
        tabby = next((r for r in mine if r["source_id"] == TABBY and r["model_name"] == model), None)
        tz = (latent([tabby], model)[0] - mid) / spread if tabby else None
        from_tabby = np.sqrt(((z - tz) ** 2).sum(1)) if tabby else None
        here = [r for r in mine if r["model_name"] == model]
        if not here:
            continue
        mz = (latent(here, model) - mid) / spread
        for r, a, p in zip(here, knn(mz, z, K), mz):
            row = {"model": model, "grade": grade.get(r["source_id"], "S6" if r["source_id"] in S6 else "Tabby's star" if r["source_id"] == TABBY else None),
                   "alone": round(float(a), 3), "share of the sample less alone": round(float((alone < a).mean()), 4),
                   "view": [round(float(r["visualization_coordinate1"]), 3), round(float(r["visualization_coordinate2"]), 3)]}
            if tabby:
                d = float(np.sqrt(((p - tz) ** 2).sum()))
                row["from Tabby's star"] = round(d, 3)
                row["share of the sample nearer Tabby's star"] = round(float((from_tabby < d).mean()), 5)
            out["stars"][r["source_id"]] = row
    (HERE / "map.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    stars = out["stars"]
    print(f"sample: {out['sample']}; {len(stars)} of ours placed")
    by = {}
    for v in stars.values():
        by.setdefault(v["grade"], []).append(v["share of the sample less alone"])
    for g, v in sorted(by.items(), key=lambda a: -len(a[1])):
        print(f"  {g}: {len(v)}, median share less alone {np.median(v):.3f}, over 0.99: {sum(x > 0.99 for x in v)}")
    print("the most alone of ours:")
    for s, v in sorted(stars.items(), key=lambda a: -a[1]["share of the sample less alone"])[:15]:
        print(f"  {s} {v['grade']} {v['model']} {v['share of the sample less alone']}")
    far, nearer = "from Tabby's star", "share of the sample nearer Tabby's star"
    near = sorted(((s, v) for s, v in stars.items() if far in v and s != TABBY), key=lambda a: a[1][far])[:10]
    print("ours nearest Tabby's star (share of the sample nearer):")
    for s, v in near:
        print(f"  {s} {v['grade']} {v[far]} {v[nearer]}")


if __name__ == "__main__":
    {"sample": sample, "ours": ours, "map": chart}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: print(__doc__))()
