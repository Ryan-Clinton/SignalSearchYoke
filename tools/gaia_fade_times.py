"""Do the listed stars' faint visits fall on the same moments across the sky? A fault of Gaia's that is not local, seen as Tzanidakis and others saw theirs.

    python tools/gaia_fade_times.py [LIST ...]     data/analysis/gaia_overlap/fades/fade_times.json, one entry a list

LIST is main (fades/list.json, the 892) or the name of a guard folder under fades/ (guard_shallower, guard_lowered_shallower, ...); main
when none is given. Each run replaces its own list's entry and keeps the others.

Tzanidakis et al. (2025, their Fig. 3 and section III.4) took a histogram of every star's deepest-dip time and set aside the nights on which
about 10^4 stars dipped at once (benchmarks/outside/dippers.md, recommendation 4). gaia_fades.neighbours and gaia_guard.together ask only
whether stars near a star on the sky, within 0.5 or TOGETHER_DEG degrees, were faint with it; a fault that spans one of Gaia's scans would dim
stars far apart on the same great circle within the same six hours, and those checks cannot see it. Here:

- Each star's faint visits are gaia_guard.sound_visits' (its sound G visits faint by gaia_fades.told's bar, the days of Gaia's known fault,
  gaia_curves.BAD_DAYS, already left out); for a guard folder, the visits at which BP and RP both bore the fade out (colours.json's both
  colours on, at most 20 a star) are judged as well.
- The control: DRAWS sets, each giving every star as many of its own sound visits that were not faint as it has faint ones, drawn at random
  (seed SEED; with replacement only where a star has too few), so that Gaia's scanning law, which crowds every star's visits into a few
  days at a time, is in both.
- Visits are counted in bins of Gaia time, of a day and of Gaia's six-hour spin (WIDTHS), by **places**: the distinct cells of about
  SEPARATION degrees (dec bands that wide, cut in ra to the same width on the sky) holding a star faint in the bin, so that neighbours count
  once. A bin's expectation is the control's mean count of places in it (no less than FLOOR_HITS / DRAWS); it is **flagged** where its
  places reach MIN_PLACES, their Poisson chance at that expectation is under ALPHA divided by the number of bins any visit fell in (each
  width on its own), and the stars faint in it fall into MIN_PLACES groups or more when linked at SEPARATION degrees (so the cells' edges do
  not make unrelated stars of neighbours).
- CALIBRATION further control sets, drawn the same way and judged the same way against the expectation, say how many bins chance alone
  flags.

Per star: its faint visits, how many fall in a flagged bin of either width, and **rests on flagged bins** where all of them do (where the
colour-backed visits are known, all of those), which makes its fade suspect. A flagged bin is consistent with a fault of Gaia's; it is not
shown to be one, and a star with a visit in one is not thereby explained.

Needs the packages of docs/environments/gaia-windows.txt.
"""
import json
import sys
from pathlib import Path

import numpy as np

GAIA_MJD = 55197.0              # gaia_overlap.GAIA_MJD, MJD of Gaia's time zero (kept here so the tests need no Gaia packages)
WIDTHS = {"day": 1.0, "spin": 0.25}     # days: a day, and Gaia's six-hour spin, in which a scan's great circle is swept once
SEPARATION = 10.0               # degrees: stars this far apart share no local fault
MIN_PLACES = 3                  # unrelated places faint in one bin, the least that can be flagged
ALPHA = 0.01                    # chance of one false flag in each width, before the bins' number divides it
DRAWS, CALIBRATION, SEED = 300, 20, 1
NEAREST = 5                     # the bins nearest to a flag, said whether flagged or not
FLOOR_HITS = 3.0                # a bin no control draw reached is given an expectation of this many hits in DRAWS
OUT = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap" / "fades"


def cell(ra, dec, size=SEPARATION):
    """Each place's cell: dec bands `size` degrees wide, cut in ra so each cell is about `size` degrees across on the sky."""
    ra, dec = np.asarray(ra, float) % 360, np.asarray(dec, float)
    band = np.floor((dec + 90) / size).astype(int)
    middle = np.radians(np.minimum(-90 + (band + 0.5) * size, 89.9))
    across = np.maximum(1, np.floor(360 * np.cos(middle) / size)).astype(int)
    return band * 1000 + np.floor(ra / 360 * across).astype(int)


def apart(ra, dec):
    """Degrees between every two places."""
    ra, dec = np.radians(np.asarray(ra, float)), np.radians(np.asarray(dec, float))
    c = np.sin(dec)[:, None] * np.sin(dec)[None] + np.cos(dec)[:, None] * np.cos(dec)[None] * np.cos(ra[:, None] - ra[None])
    return np.degrees(np.arccos(np.clip(c, -1, 1)))


def groups(ra, dec, link=SEPARATION):
    """How many groups the places fall into, linked where two are within `link` degrees."""
    n = len(ra)
    if n < 2:
        return n
    near = apart(ra, dec) <= link
    seen, count = np.zeros(n, bool), 0
    for i in range(n):
        if seen[i]:
            continue
        count += 1
        todo = [i]
        seen[i] = True
        while todo:
            j = todo.pop()
            new = np.flatnonzero(near[j] & ~seen)
            seen[new] = True
            todo.extend(new.tolist())
    return count


def places(times, cells, width):
    """{bin: distinct cells faint in it} for visits at `times` (days) of stars in `cells`."""
    if not len(times):
        return {}
    b = np.floor(np.asarray(times, float) / width).astype(np.int64)
    pairs = np.unique(np.stack([b, np.asarray(cells, np.int64)], axis=1), axis=0)
    got, n = np.unique(pairs[:, 0], return_counts=True)
    return dict(zip(got.tolist(), n.tolist()))


def draw(faint, ordinary, rng):
    """One control set: (times, star index) with as many of each star's ordinary visits as it has faint ones."""
    times, who = [], []
    for i, (f, o) in enumerate(zip(faint, ordinary)):
        if not len(f) or not len(o):
            continue
        times.append(rng.choice(o, len(f), replace=len(o) < len(f)))
        who.append(np.full(len(f), i))
    return (np.concatenate(times), np.concatenate(who)) if times else (np.empty(0), np.empty(0, int))


def poisson_beyond(n, mu):
    """The chance of n or more at a Poisson mean mu."""
    from scipy.stats import poisson
    return float(poisson.sf(n - 1, mu))


def judge(faint, ordinary, ra, dec, draws=DRAWS, calibration=CALIBRATION, seed=SEED, widths=WIDTHS):
    """Flag the bins where unrelated stars were faint together far beyond the control. faint, ordinary: per star, arrays of days; ra, dec:
    per star, degrees. Returns {width: {"bins": [...], "flagged": [...], "tests": n, "calibration": [...]}}."""
    ra, dec = np.asarray(ra, float), np.asarray(dec, float)
    cells = cell(ra, dec)
    rng = np.random.default_rng(seed)
    t = np.concatenate([np.asarray(f, float) for f in faint]) if faint else np.empty(0)
    who = np.concatenate([np.full(len(f), i) for i, f in enumerate(faint)]) if faint else np.empty(0, int)
    controls = [draw(faint, ordinary, rng) for _ in range(draws + calibration)]
    out = {}
    for name, width in widths.items():
        seen = places(t, cells[who], width)
        expected = {}
        for ct, cw in controls[:draws]:
            for b, n in places(ct, cells[cw], width).items():
                expected[b] = expected.get(b, 0) + n
        floor = FLOOR_HITS / draws
        tested = set(seen) | set(expected)
        tests = max(len(tested), 1)

        def flags(counts, times, whom):
            hits = []
            for b, n in counts.items():
                if n < MIN_PLACES:
                    continue
                mu = max(expected.get(b, 0) / draws, floor)
                p = poisson_beyond(n, mu)
                if p * tests >= ALPHA:
                    continue
                stars = np.unique(whom[np.floor(times / width).astype(np.int64) == b])
                g = groups(ra[stars], dec[stars])
                if g >= MIN_PLACES:
                    hits.append({"bin": int(b), "places": int(n), "groups": int(g), "expected": round(mu, 4), "p": p, "stars": stars.tolist()})
            return hits
        flagged = flags(seen, t, who)
        nearest = sorted(({"bin": int(b), "places": int(n), "expected": round(max(expected.get(b, 0) / draws, floor), 4),
                           "p times bins": min(1.0, poisson_beyond(n, max(expected.get(b, 0) / draws, floor)) * tests)}
                          for b, n in seen.items() if n >= 2), key=lambda r: r["p times bins"])[:NEAREST]
        chance = [len(flags(places(ct, cells[cw], width), ct, cw)) for ct, cw in controls[draws:]]
        out[name] = {"width": width, "tests": tests, "flagged": flagged, "calibration": chance, "nearest": nearest}
    return out


def read(name):
    """(stars, faint days per star, ordinary days per star, colour-backed days per star or None) for a list."""
    import gaia_guard as guard
    folder = OUT if name == "main" else OUT / name
    stars = [x for x in json.loads((folder / "list.json").read_text(encoding="utf-8"))["stars"] if (folder / "curves" / f"{x['source_id']}.parquet").exists()]
    col = folder / "colours.json"
    backed = json.loads(col.read_text(encoding="utf-8"))["stars"] if col.exists() and name != "main" else None
    faint, ordinary, colour = [], [], []
    for x in stars:
        day, f = guard.sound_visits(folder / "curves" / f"{x['source_id']}.parquet", x["typical"])
        faint.append(day[f] - GAIA_MJD)
        ordinary.append(day[~f] - GAIA_MJD)
        colour.append(np.array(backed[x["source_id"]]["both colours on"], float) - GAIA_MJD if backed and x["source_id"] in backed else np.empty(0))
    return stars, faint, ordinary, colour if backed else None


def run(name):
    from gaia_curves import BAD_DAYS
    stars, faint, ordinary, colour = read(name)
    found = judge(faint, ordinary, [x["ra"] for x in stars], [x["dec"] for x in stars])
    marked = {w: {f["bin"] for f in v["flagged"]} for w, v in found.items()}

    def inside(days):
        return [bool(any(int(np.floor(d / WIDTHS[w])) in marked[w] for w in WIDTHS)) for d in days]
    per = {}
    for i, x in enumerate(stars):
        if not len(faint[i]):
            continue
        k = inside(faint[i])
        row = {"faint visits": len(faint[i]), "in flagged bins": int(sum(k))}
        if colour is not None and len(colour[i]):
            c = inside(colour[i])
            row.update({"colour-backed visits": len(colour[i]), "colour-backed in flagged bins": int(sum(c))})
            row["rests on flagged bins"] = bool(all(c))
        else:
            row["rests on flagged bins"] = bool(all(k))
        if row["in flagged bins"] or row.get("colour-backed in flagged bins"):
            per[x["source_id"]] = row
    bins = {}
    for w, v in found.items():
        bins[w] = {"width (days)": v["width"], "bins tested": v["tests"], "flagged": len(v["flagged"]),
                   "flagged by chance in each control set": v["calibration"],
                   "bins": [{"mjd": [round(f["bin"] * v["width"] + GAIA_MJD, 3), round((f["bin"] + 1) * v["width"] + GAIA_MJD, 3)],
                             "places": f["places"], "groups 10 degrees apart": f["groups"], "control expectation": f["expected"],
                             "poisson chance": float(f"{f['p']:.3g}"),
                             "stars": [{"source_id": stars[s]["source_id"], "ra": round(stars[s]["ra"], 4), "dec": round(stars[s]["dec"], 4),
                                        "faint mjd": [round(float(d + GAIA_MJD), 4) for d in faint[s] if int(np.floor(d / v["width"])) == f["bin"]]}
                                       for s in f["stars"]]} for f in sorted(v["flagged"], key=lambda f: f["bin"])],
                   "nearest to a flag": [{"mjd": round(r["bin"] * v["width"] + GAIA_MJD, 3), "places": r["places"], "control expectation": r["expected"],
                                          "chance times bins tested": float(f"{r['p times bins']:.3g}")} for r in v["nearest"]]}
    entry = {"stars": len(stars), "stars with a faint visit": sum(len(f) > 0 for f in faint), "faint visits": int(sum(len(f) for f in faint)),
             "colour-backed visits judged": colour is not None, "widths": bins,
             "stars with a faint visit in a flagged bin": len(per), "stars resting on flagged bins": sum(r["rests on flagged bins"] for r in per.values()),
             "by star": per}
    path = OUT / "fade_times.json"
    got = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    got.setdefault("lists", {})[name] = entry
    got["rule"] = {"tool": "tools/gaia_fade_times.py", "widths (days)": WIDTHS, "separation (degrees)": SEPARATION, "least places": MIN_PLACES,
                   "alpha per width": ALPHA, "control draws": DRAWS, "calibration draws": CALIBRATION, "seed": SEED, "floor hits": FLOOR_HITS,
                   "known fault days left out (Gaia days, gaia_curves.BAD_DAYS)": list(BAD_DAYS)}
    path.write_text(json.dumps(got, indent=1) + "\n", encoding="utf-8")
    print(name, {w: (b["flagged"], b["bins tested"], float(np.mean(b["flagged by chance in each control set"]))) for w, b in bins.items()},
          "stars in flagged bins", len(per), "resting on them", entry["stars resting on flagged bins"], flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:] or ["main"]:
        run(name)
