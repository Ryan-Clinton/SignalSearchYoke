"""How sure is each explanation of a short fade? One test for all of them, whichever search gave the period.

    python tools/gaia_fades_confidence.py [WORKERS]              data/analysis/gaia_overlap/fades/confidence.json

The searches each have a bar of their own, some of them low. Here every period is put to each survey by itself, Gaia, ASAS-SN and ZTF: timed from the fade
in Gaia, is the survey fainter in the eclipse than it is for nearly all of OTHERS periods taken at random nearby? Gaia's fade itself is left out. The period
was chosen with these surveys in it, so one that speaks for it proves little; two that do, each alone, had to agree in period and phase.

repeating       two surveys or more see it, each alone, with ECLIPSES different eclipses or more between them, the fade in Gaia being one; or Gaia's orbit has the
                period, and one survey sees one eclipse or more besides
one survey      one survey sees it, on 3 eclipses or more, and few good measurements contradict it. It rests on the bar of the search that gave
                the period: `gaia_fades_control.py` says how often shuffled nights earn it
orbit           Gaia's orbit has the two stars in line at the fade, with a known tilt, and some period within its error is not ruled out by good measurements; or
                it has the period at which two or three fades repeat
possible        the rest

The good measurements in mid-eclipse of every survey count against it, also of those that do not see it. A survey too noisy to tell is not counted. The
evidence itself is kept beside the word.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from gaia_eclipse import measurements
from gaia_fades_period import HERE, OUT, gaia, visits
from gaia_rare import ztf

OTHERS = 2000
SEEN = 0.005                    # of the periods taken at random may do as well
EITHER_SIDE = 0.2               # the random periods are within this share of the one tested
DOWN = 0.4                      # of the depth, to be called faint
AGAINST = 0.3                   # of the good measurements in the middle of the eclipse may be normal
ECLIPSES = 3
WORKERS = 8
BY_HAND = {"469659419765261312": 904.63, "2005242100771710080": 1137.28}       # docs/gaia-fades.md
SHORT = 0.1                     # days either side of mid-eclipse: an eclipse on an orbit of months lasts longer
HALVES = (0.04, 0.1, 0.25, 0.7, 2.0)     # days


def asked(t, off, middle, depth, period, half, seed=1):
    """What one survey says of a period timed from `middle`: (share of random periods that do as well, eclipses seen, good measurements in mid-eclipse, normal ones)."""
    noise = max(1.4826 * float(np.median(np.abs(off - np.median(off)))), 0.003)
    off = np.clip(off - np.median(off), -depth, 1.5 * depth)

    def fall(periods):
        turn = (t - middle) / periods[:, None]
        inside = (np.abs(turn - np.round(turn)) * periods[:, None] < half).astype(float)
        many = inside.sum(1)
        return np.where(many > 0, inside @ off / np.sqrt(np.maximum(many, 1)), 0.0), many
    score, many = (x[0] for x in fall(np.array([period])))
    if many < 2:
        return None
    near = period * (1 + np.random.default_rng(seed).uniform(-EITHER_SIDE, EITHER_SIDE, OTHERS))
    as_good = float((fall(near)[0] >= score).mean())
    turn = np.round((t - middle) / period)
    away = np.abs(t - middle - turn * period)
    low = (away < half) & (off > max(DOWN * depth, 2 * noise))
    core = (away < half / 2) & (noise < depth / 5)
    return {"as good at random": as_good, "errors": round(float(score / noise), 1), "eclipses": sorted({int(x) for x in turn[low]}), "in the middle": int(core.sum()), "normal there": int((core & (off < DOWN * depth)).sum())}


def weighed(series, middle, depth, period):
    """{survey: what it says}, with the length of eclipse that suits them best together."""
    best = None
    for half in HALVES:
        if half > 0.15 * period:
            continue
        said = {n: got for n, (t, off) in series.items() if len(t) >= 20 and (got := asked(t, off, middle, depth, period, half))}
        rank = sum(max(x["errors"], 0) for x in said.values())
        if said and (best is None or rank > best[0]):
            best = rank, half, said
    return None if best is None else {"half width": best[1], "surveys": best[2]}


def level(got, orbit_agrees, lined_up, repeats):
    """The word for it, from what the surveys say alone and what Gaia's orbit says."""
    sees = [x for x in got["surveys"].values() if x["as good at random"] <= SEEN and x["eclipses"]] if got else []
    eclipses = {0} | {n for x in sees for n in x["eclipses"]}                  # Gaia's fade is one
    middle = sum(x["in the middle"] for x in got["surveys"].values()) if got else 0
    contradicted = middle > 0 and sum(x["normal there"] for x in got["surveys"].values()) > AGAINST * middle
    if sees and not contradicted and ((len(sees) >= 2 and len(eclipses) >= ECLIPSES) or (orbit_agrees and len(eclipses) >= 2)):
        return "repeating"
    if sees and not contradicted and len(eclipses) >= ECLIPSES:
        return "one survey"
    return "orbit" if lined_up or repeats else "possible"


def measured(x, middle):
    """{survey: (times, magnitudes from the usual)}, one a visit, without the fade at `middle`: the period is timed from it, so it is no evidence."""
    star, series = x["source_id"], {}
    for name, call in (("Gaia", lambda: gaia(star)), ("ASAS-SN", lambda: measurements(int(star))[:2]), ("ZTF", lambda: ztf(star, at=(x["ra"], x["dec"]))[:2])):
        if name == "ASAS-SN" and not (OUT / "ground" / f"{star}.csv").exists():
            continue
        try:
            t, off = visits(*call())
        except (Exception, SystemExit):                        # a survey that does not have the star
            continue
        k = np.abs(t - middle) > 0.3
        series[name] = t[k], off[k]
    return series


def evidence(got, orbit_agrees):
    """What the word rests on. Eclipses are counted by turn, and Gaia's fade is turn 0."""
    sees = [set(x["eclipses"]) - {0} for x in got["surveys"].values() if x["as good at random"] <= SEEN and x["eclipses"]]
    seen = [n for x in sees for n in x]
    return {"surveys that see it": len(sees), "eclipses besides Gaia's fade": len(set(seen)), "of them in two surveys": sum(seen.count(n) > 1 for n in set(seen)),
            "good measurements in mid-eclipse": sum(x["in the middle"] for x in got["surveys"].values()), "of them normal": sum(x["normal there"] for x in got["surveys"].values()),
            "Gaia's orbit has the period": bool(orbit_agrees)}


def left_open(series, middle, depth, period, error, seed=1):
    """The share of the periods within 3 errors of Gaia's that the good measurements of all surveys do not rule out. Over many turns the error moves the
    eclipse by days, so a normal measurement at the date of the middle value alone says little."""
    some = period + 3 * error * np.random.default_rng(seed).uniform(-1, 1, OTHERS)
    some = some[some > 10 * SHORT]
    inside, normal = np.zeros(len(some)), np.zeros(len(some))
    for t, off in series.values():
        if len(t) < 20 or max(1.4826 * float(np.median(np.abs(off - np.median(off)))), 0.003) >= depth / 5:
            continue
        turn = (t - middle) / some[:, None]
        core = np.abs(turn - np.round(turn)) * some[:, None] < SHORT
        inside, normal = inside + core.sum(1), normal + (core & (off - np.median(off) < DOWN * depth)).sum(1)
    return float(1 - ((normal >= 2) & (normal > AGAINST * inside)).mean())


def graded(series, middle, depth, periods, orbits=(), lined_up=False, repeats=False):
    """The surest level any of the periods earns, with what the surveys say. Where none earns more than "possible", twice, three times and half of each is
    tried: a search can give half the true period, where every other eclipse is missing."""
    order, best = ["repeating", "one survey", "orbit", "possible"], None
    for times in ((1,), (2, 3, 0.5)):
        for period in [p * n for p in periods for n in times]:
            got = weighed(series, middle, depth, period)
            agrees = any(abs(period * n / p - 1) < max(0.006, 3 * e / p) for p, e in orbits for n in (1, 2, 0.5))
            word = level(got, agrees, lined_up, repeats)
            if best is None or order.index(word) < order.index(best["level"]):
                best = {"level": word, "period": round(period, 6), "Gaia's orbit agrees": agrees, **({**got, "evidence": evidence(got, agrees)} if got else {})}
        if best and best["level"] != "possible":
            break
    return best or {"level": level(None, False, lined_up, repeats)}


def one(job):
    x, fade, periods, orbits, lined_up, repeats = job
    star, middle = x["source_id"], float(np.mean(fade["mjd"]))
    series = measured(x, middle)
    still = max((left_open(series, middle, fade["depth"], p, e) for p, e in lined_up), default=None)
    got = graded(series, middle, fade["depth"], periods, orbits, bool(still), repeats)
    return star, {**got, **({} if still is None else {"share of Gaia's periods left open": round(still, 3)})}


def explained(found, dips, every, orbits, repeats, by_hand=None):
    """(how a star is explained or None, the periods to ask about, Gaia's orbits as (period, error), those of known tilt that line up, whether fades repeat at one)."""
    ways = {"one fade": [y["period"] for y in (found, found.get("days") or {}) if y.get("found")],
            "dips": [dips[n]["period"] for n in ("ASAS-SN", "ZTF") if n in dips and (dips[n]["found"] or dips["both"])] if dips.get("found") else [],
            "every fade": [y["period"] for y in every.values() if isinstance(y, dict) and y.get("found")],
            "by hand": [by_hand] if by_hand else [], "repeats": [y["period"] for y in repeats if y["found"]]}
    lined_up = [o for o in orbits if o["lined up"]]
    way = next((w for w, p in ways.items() if p), "lined up" if lined_up else None)
    return (way, sum(ways.values(), []) or [o["period"] for o in lined_up], [(o["period"], o["its error"]) for o in orbits], [(o["period"], o["its error"]) for o in lined_up if o["tilt"] is not None], bool(ways["repeats"]))


def main(workers):
    kept = {n: json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("periods", "dips", "events", "orbits", "repeats")}
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    jobs, by = [], {}
    for star, x in kept["periods"].items():
        way, periods, *more = explained(x, *(kept[n].get(star, {}) for n in ("dips", "events")), kept["orbits"].get(star, {}).get("orbits", []), kept["repeats"].get(star, []), BY_HAND.get(star))
        if way:
            by[star] = way
            jobs.append((stars[star], x["fade"], periods, *more))
    with ProcessPoolExecutor(workers) as work:
        out = {star: {"by": by[star], **got} for star, got in work.map(one, jobs, chunksize=4)}
    (HERE / "confidence.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"{len(out)} of {len(kept['periods'])} stars have an explanation")
    bands = json.loads((HERE / "bands.json").read_text(encoding="utf-8"))
    timed = HERE / "tess_times.json"
    tess = [x for x in (json.loads(timed.read_text(encoding="utf-8")) if timed.exists() else {}) if x in kept["periods"] and x not in out]
    print(f"{len(tess)} more eclipse in TESS (tools/gaia_tess_times.py), and are not graded here")
    rest = [bands[x]["verdict"] for x in kept["periods"] if x not in out and x not in tess]
    print(f"{len(rest)} have none: " + ", ".join(f"{w} {rest.count(w)}" for w in dict.fromkeys(rest)))
    for way in (*dict.fromkeys(by.values()), None):
        some = [v["level"] for v in out.values() if way in (None, v["by"])]
        print(f"  {way or 'all'}: {len(some)}; " + ", ".join(f"{w} {some.count(w)}" for w in ("repeating", "one survey", "orbit", "possible")))


if __name__ == "__main__":
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")          # for the workers, one thread each
    count = next((int(a) for a in sys.argv[1:] if a.isdigit()), WORKERS)
    main(count)
