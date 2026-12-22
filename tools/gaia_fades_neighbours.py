"""Neighbours in the colour windows: Gaia's catalogued stars beside each star of the short fades, and its own measure of extra light in blue and red.

    python tools/gaia_fades_neighbours.py      data/analysis/gaia_overlap/fades/neighbours.json

Gaia measures blue and red light (BP and RP) in a window 3.5 by 2.1 arcseconds, far wider than the G window, so a neighbour's light falls in
them on some passes and not others. That can make a fade seen in one band and not the others: the inconclusive ones. For each star in bands.json,
Gaia DR3's catalogue (VizieR I/355/gaiadr3, through Harvard's copy, Gaia's own archive often answering 503) is read within RADIUS arcseconds:
the neighbours within WINDOW, and the share of the star's G light they add; and the star's BP/RP excess factor corrected for its colour, C*,
over its expected scatter (Riello and others 2021, equations 6 and 18), which is large when the colour windows hold more light than the star's.
DR3's catalogue is used for places and brightness only; its stars and DR4's are the same at this depth.

The test, fixed before the answer was read (22 December 2026): a star "has light beside it" when its neighbours within WINDOW add SHARE or more of
its G light, or C* is over LOUD of its scatters. If the inconclusive fades Gaia kept like any pass are such stars more often than the fades all
bands support (one-sided Fisher exact test, p under 0.05), their fades are put down to a neighbour's light as a group; if not, that is not their cause
as a group. Each star's own neighbours are said whatever the test gives.
"""
import collections
import json
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests
from scipy.stats import fisher_exact

from gaia_fades_period import HERE

VIZIER = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
RADIUS = 6.0                    # arcseconds read
WINDOW = 3.5                    # arcseconds: the long side of the BP and RP windows
SHARE = 0.10                    # of the star's G light
LOUD = 3.0                      # C* over its expected scatter


def cone(ra, dec):
    """[(arcseconds, source, G, BP-RP, excess factor)] within RADIUS, nearest first, or None when the server gave no answer."""
    params = {"-source": "I/355/gaiadr3", "-c": f"{ra} {dec:+}", "-c.rs": RADIUS, "-out": "Source,Gmag,BP-RP,E(BP/RP)", "-out.add": "_r",
              "-sort": "_r", "-out.max": 200}
    for wait in (5, 20, 60, None):
        try:
            got = requests.get(VIZIER, params=params, timeout=120)
            if got.ok:
                rows = []
                for line in got.text.splitlines():
                    p = line.split("\t")
                    if line.startswith("#") or len(p) < 5 or not p[0].strip() or not p[0].strip()[0].isdigit():
                        continue
                    rows.append((float(p[0]), int(p[1]), *(float(x) if x.strip() else None for x in p[2:5])))
                return rows
        except requests.RequestException:
            pass
        if wait is None:
            return None
        time.sleep(wait)


def corrected(c, x, g):
    """C* over its expected scatter, from the excess factor c, colour x (BP-RP) and G (Riello and others 2021)."""
    if None in (c, x, g):
        return None
    if x < 0.5:
        f = 1.154360 + 0.033772 * x + 0.032277 * x ** 2
    elif x < 4:
        f = 1.162004 + 0.011464 * x + 0.049255 * x ** 2 - 0.005879 * x ** 3
    else:
        f = 1.057572 + 0.140537 * x
    return (c - f) / (0.0059898 + 8.817481e-12 * g ** 7.618399)


def look(star):
    rows = cone(float(star["ra"]), float(star["dec"]))
    if rows is None:
        return {"VizieR": "no answer"}
    me = min((r for r in rows if str(r[1]) == star["source_id"]), default=None, key=lambda r: r[0])
    if me is None:
        return {"VizieR": "the star itself not found", "within": len(rows)}
    others = [r for r in rows if r is not me and r[0] <= WINDOW]
    added = sum(10 ** (-0.4 * (r[2] - me[2])) for r in others if r[2] is not None)
    loud = corrected(me[4], me[3], me[2])
    return {"G": me[2], "neighbours within WINDOW": [[round(r[0], 2), int(r[1]), r[2]] for r in others],
            "their share of G light": round(added, 4), "C* over scatter": None if loud is None else round(loud, 2),
            "light beside it": added >= SHARE or (loud is not None and loud > LOUD)}


def main():
    bands = json.loads((HERE / "bands.json").read_text(encoding="utf-8"))
    env = json.loads((HERE / "environment.json").read_text(encoding="utf-8"))
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    names = [s for s in bands if s in stars]
    with ThreadPoolExecutor(4) as pool:
        got = dict(zip(names, pool.map(lambda s: look(stars[s]), names)))
    out = {}
    for s in names:
        group = bands[s]["verdict"] + (f", detectors {env[s]['detectors']}" if bands[s]["verdict"] == "inconclusive" and env.get(s, {}).get("detectors") else "")
        out[s] = {"group": group, **got[s]}
    groups = collections.defaultdict(list)
    for v in out.values():
        if "light beside it" in v:
            groups[v["group"]].append(v["light beside it"])
    said = {g: {"stars": len(x), "light beside it": int(sum(x))} for g, x in sorted(groups.items())}
    a, b = groups.get("inconclusive, detectors kept", []), groups.get("supported by all bands", [])
    if a and b:
        p = fisher_exact([[sum(a), len(a) - sum(a)], [sum(b), len(b) - sum(b)]], alternative="greater")[1]
        said["test"] = {"kept inconclusive against supported, one-sided p": round(float(p), 4), "passes": bool(p < 0.05)}
    (HERE / "neighbours.json").write_text(json.dumps({"groups": said, "stars": out}, indent=1), encoding="utf-8")
    for g, v in said.items():
        print(g, v)
    for s, v in out.items():
        if v["group"] == "inconclusive, detectors kept":
            print(f"  {s}: G {v.get('G')}, C*/scatter {v.get('C* over scatter')}, neighbours' share {v.get('their share of G light')}, "
                  f"{v.get('neighbours within WINDOW') or v.get('VizieR')}")
    print(f"{np.sum([('VizieR' in v) for v in out.values()])} with no answer")


if __name__ == "__main__":
    main()
