"""What periods do the dips TESS saw leave open, with the fade Gaia saw and every normal measurement of all the surveys?

    python tools/gaia_tess_period.py [SOURCE_ID ...]      data/analysis/gaia_overlap/fades/tess_periods.json, from tess.json
    python tools/gaia_tess_period.py chance           tess_chance.json: how often a fade at a made-up time would leave a period all the same

Every period from LEAST to MOST days is asked: does each dip in TESS, and Gaia's fade, fall in one eclipse, and did nothing see the star normal in the middle
of one? Eclipses of one kind first. Where that leaves no period settled, the dips are split by depth into two kinds (`kinds`) and each kind with Gaia's
fade in it is searched by itself; a period counts only if the other kind's dips all fall at one place round it, none of its eclipses there is absent, and
an eccentric orbit's unevenly spaced eclipses get a period so (`two_kinds`). The dips are real
eclipses or a neighbour's whatever the period; a single period left is a period found, many left are so many to choose from. Each eclipse a period foretells is
judged by itself: one well measured and absent rules the period out, however many others came. Where several are left, the one whose foretold eclipses the
ground surveys saw, far oftener than chance would have it, is the period.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from gaia_fades_confidence import measured
from gaia_fades_period import HERE, timed_by
from gaia_tess import BIN, curves, trusted

LEAST, MOST = 0.5, 2000.0       # days
ALIKE = 0.5                     # a dip counts if it is this share of the deepest one or more
OWN = 0.5                       # of the light in TESS's pixel, or the dips may well be a neighbour's
CORE, AGAINST = 0.25, 0.3       # of the eclipse's length from its middle; of the measurements there that may be normal
HOUR = 2                        # an hour of TESS is several measurements, and counts as this many
FLOOR = 0.05                    # of the depth: no measurement is trusted to better than this
WRONG = 100                     # made-up times for the fade
SURE, MORE = 1e-3, 2            # one period of several: so unlikely by chance, and so many more of its eclipses seen than of any other's
IMAGES = 0.04                   # magnitudes: in the light curves made from the images, dips less deep than this can be false
SAME = 0.004                    # two periods nearer than this share of each other are one
APART = 1.3                     # two kinds: the deeper's shallowest dip at least this many times the shallower's deepest
QUARTER = 0.25                  # of the deepest: shallower dips are left out of the two kinds (the one-kind search already passes over them)
CHUNK = 200_000                 # periods asked at once when two kinds alike in depth are parted by their place round the orbit
SHARE = 0.25                    # of the dips and the fade: each of two kinds alike in depth has at least this many. TESS sees both kinds of an eccentric
                                # pair about as often, and a kind of two among 25 lines up at some period anyway (529655096366538112: 19,134 ways)
MANY_WAYS = "too many ways to part the dips by place"
WAYS = 200                      # more ways than this to part the dips by place are too many to tell apart, and are reported so, not searched


def eclipses(watched, alike=ALIKE):
    """[(middle, depth, length in days)] of the dips that are in both light curves (or steady around in the light as measured, `gaia_tess.trusted`), the pieces of one joined, `alike` the share of the deepest one kept."""
    some = sorted((d["mjd"], d["depth"], d["hours"] * BIN, d["beside a gap"]) for w in watched for d in w["dips"] if trusted(d))
    out = []
    for at, depth, long, gap in some:
        if out and at - out[-1][0] < 0.5 * (long + out[-1][2]) + 0.15:
            a, deep, was, g = out[-1]
            start, end = min(a - was / 2, at - long / 2), max(a + was / 2, at + long / 2)
            out[-1] = ((start + end) / 2, max(deep, depth), end - start, g or gap)
        else:
            out.append((at, depth, long, gap))
    most = max((x[1] for x in out if not x[3]), default=0)
    return [x for x in out if x[1] >= alike * most and not x[3]]


def kinds(dips):
    """(deeper, shallower): the dips at least QUARTER as deep as the deepest, split at the widest step in depth if it is APART or more; None if
    there is none. A kind's depth changes from sector to sector with the light from neighbours, so the step, not a fixed spread, parts them."""
    d = sorted((x for x in dips if x[1] >= QUARTER * max(y[1] for y in dips)), key=lambda x: -x[1]) if dips else []
    if len(d) < 2:
        return None
    steps = [d[i][1] / d[i + 1][1] for i in range(len(d) - 1)]
    k = int(np.argmax(steps))
    return (sorted(d[:k + 1]), sorted(d[k + 1:])) if steps[k] >= APART else None


def by_place(dips, fade):
    """[(with the fade, the others, (least, most) turns a day it holds for)] of the ways to part dips alike in depth into two kinds by their place round some period: the dips at the fade's
    place (or the first dip's, without the fade) and two or more others together at one other place. An eccentric pair whose two eclipses are equally
    deep, or nearly, spaces them unevenly (1918111370531708544: two in a row 11.56 days apart, normal 11.4 days either side; its period is 34.108
    days, and the 11.369 a survey gave is a third of it). Each kind has SHARE of the dips and the fade, the one with the fade two of them.""" 
    d = sorted(x for x in dips if x[1] >= QUARTER * max(y[1] for y in dips)) if dips else []
    if len(d) < 3 - (fade is not None):
        return []
    at, own = np.array([x[0] for x in d]), np.maximum(0.25 * np.array([x[2] for x in d]), 0.05)
    long = max(np.median([x[2] for x in d]), 2 * BIN)
    anchor, near = (np.mean(fade["mjd"]), 0.5 * long + 0.05) if fade is not None else (at[0], own[0])
    span = max(np.ptp(np.r_[at, anchor]), 1)
    spins = np.arange(1 / MOST, min(1 / LEAST, 1 / (2 * long)), 0.02 * long / max(span, 4000))
    found = {}
    for k in range(0, len(spins), CHUNK):
        spin = spins[k:k + CHUNK, None]
        turn = (at - anchor) * spin
        mine = np.abs(turn - np.round(turn)) / spin < own + near
        theirs = ~mine
        least = max(1, int(np.ceil(SHARE * (len(d) + (fade is not None)))))
        ok = (theirs.sum(1) >= least) & (mine.sum(1) + (fade is not None) >= max(2, least))
        if not ok.any():
            continue
        spin, turn, theirs = spin[ok], turn[ok], theirs[ok]
        z = np.where(theirs, np.exp(2j * np.pi * turn), 0).sum(1)
        middle = (np.angle(z) / (2 * np.pi)) % 1
        off = np.abs((turn - middle[:, None] + 0.5) % 1 - 0.5) / spin
        ok = np.all(~theirs | (off < 2 * own), 1) & (np.minimum(middle, 1 - middle) / spin[:, 0] >= long)
        for r, f in zip(map(tuple, theirs[ok]), spin[ok, 0]):
            lo, hi = found.get(r, (f, f))
            found[r] = (min(lo, f), max(hi, f))
    return [([x for x, o in zip(d, r) if not o], [x for x, o in zip(d, r) if o], found[r]) for r in sorted(found)]


def two_kinds(dips, fade, series_for):
    """[{period, ..., "other kind": [share of the way round, length], "fade in": "deeper", "shallower" or "alike", "kind depth"}] of the periods left
    with two kinds of eclipse: the kind with the fade (or the deeper, without it) searched by `left`, the other kind's dips at one place round it, and
    none of its eclipses there absent. Kinds are parted by depth (`kinds`), or where that leaves nothing, by place (`by_place`). `series_for(depth)`
    gives the series judged against that depth."""
    split = kinds(dips)
    ways = [("deeper", *split), ("shallower", *split[::-1])] if split else []
    out = _two(ways, fade, series_for)
    if not out:
        alike = by_place(dips, fade)
        if len(alike) > WAYS:
            return [{MANY_WAYS: len(alike)}]
        out = _two([("alike", a, b) for a, b, _ in alike], fade, series_for, [w[2] for w in alike])
    return out


def _two(ways, fade, series_for, bands=None):
    out = []
    for i, (name, main, other) in enumerate(ways):
        if fade is None and (name == "shallower" or len(main) < 2):
            continue
        series = series_for(float(np.median([d[1] for d in main])))
        theirs = series_for(float(np.median([d[1] for d in other])))
        at, long = np.array([d[0] for d in other]), max(np.median([d[2] for d in other]), 2 * BIN)
        each = np.maximum(0.25 * np.array([d[2] for d in other]), 0.05)        # a long dip, two run together, has a middle less sure
        mine = max(np.median([d[2] for d in main]), 2 * BIN)
        for p in left(main, fade, series, bands[i] if bands else None):
            round_ = ((at - p["start"]) / p["period"]) % 1
            middle = float(np.angle(np.mean(np.exp(2j * np.pi * round_))) / (2 * np.pi) % 1)
            off = np.abs((round_ - middle + 0.5) % 1 - 0.5) * p["period"]
            if np.any(off > 2 * each) or min(middle, 1 - middle) * p["period"] < long:
                continue
            word = [verdict(*v) for v in turns(p["period"], p["start"] + middle * p["period"], long, theirs).values()]
            if "absent" in word or "disputed" in word:
                continue
            out.append({**p, "length": round(float(mine), 3), "other kind": [round(middle, 4), round(float(long), 3)], "fade in": name if fade is not None else None,
                        "other kind seen": word.count("seen"), "other kind foretold": len(word), "kind depth": round(float(np.median([d[1] for d in main])), 4)})
        if fade is None and name != "alike":
            break
    return out


def turns(period, start, long, series):
    """{turn: [its light in mid-eclipse as a share of the depth, the error of that, measurements, of them from the ground, whether the surveys disagree]}.
    Each survey is judged by itself first: one that sees the eclipse and one that saw it absent are not averaged into either."""
    got = {}
    for t, off, deep, noise, ground in series:
        turn = (t - start) / period
        n = np.round(turn)
        core = np.abs(turn - n) * period < CORE * long / 2
        ks, which = np.unique(n[core], return_inverse=True)
        count = np.bincount(which, minlength=len(ks))
        mean = np.bincount(which, off[core] / deep, minlength=len(ks)) / np.maximum(count, 1)
        for k, m, c in zip(ks, mean, count):
            got.setdefault(int(k), []).append((float(m), float(np.hypot(noise / deep / np.sqrt(c), FLOOR)), int(c) * (1 if ground else HOUR), int(c) * ground))
    out = {}
    for k, v in got.items():
        share, error, many, ground = np.array(v).T
        w = error ** -2
        words = {verdict(*x[:3]) for x in v}
        out[k] = [float(np.sum(w * share) / w.sum()), float(w.sum() ** -0.5), int(many.sum()), int(ground.sum()), int({"seen", "absent"} <= words)]
    return out


def verdict(share, error, many, _=0, disagree=0):
    """Whether one eclipse came: "seen", "absent" (two measurements or more, and surely not half as deep), "disputed" (one survey saw it and another
    saw it absent), or "unsure"."""
    if disagree:
        return "disputed"
    return "seen" if share - 3 * error > 0.25 and share > 0.5 else "absent" if many >= 2 and share + 3 * error < 0.5 else "unsure"


def left(dips, fade, series, band=None):
    """[{period, ...}] of the periods that nothing rules out, the least contradicted of each few that are alike. `series` is
    [(times, magnitudes from the usual, depth there, noise, whether from the ground or Gaia)]. `band`, (least, most) turns a day, asks only those."""
    at, long = np.array([x[0] for x in dips]), max(np.median([x[2] for x in dips]), 2 * BIN)
    # each dip by its own length: two run together have a middle less sure (2004179800744477568's four of 0.4 to 1.5 days among 50 of 4 hours ruled out
    # its 3.153 days)
    own = np.maximum(0.25 * np.array([x[2] for x in dips]), 0.05)
    if fade is None:                                    # TESS's dips alone
        if len(at) < 2:
            return []
        events, close = at, own
    else:
        events, close = np.r_[at, np.mean(fade["mjd"])], np.r_[own, 0.5 * long + 0.05]
    first, span = events[0], max(np.ptp(events), 1)
    # no period shorter than twice the dip: an eclipse fills less than half its orbit, and below that every dip fits any period, so a star with long
    # dips left tens of thousands of arrangements to test (2250767823240757760: 20,190, against 8 with it)
    step = 0.02 * long / max(span, 4000)
    lo, hi = (1 / MOST, 1 / LEAST) if band is None else (band[0] - step, band[1] + step)
    spins = np.arange(max(lo, 1 / MOST), min(hi, 1 / LEAST, 1 / (2 * long)), step)
    good = np.ones(len(spins), bool)
    for e, c in zip(events[1:], close[1:]):
        turn = (e - first) * spins
        good &= np.abs(turn - np.round(turn)) / spins < c + close[0]
    spins = spins[good]
    whole = np.round((events - first) * spins[:, None])
    edge = np.r_[0, np.flatnonzero((np.diff(whole, axis=0) != 0).any(1)) + 1, len(spins)] if len(spins) else [0]
    out = []
    for k in edge[:-1]:                                        # one arrangement of the dips in turns, at the period that fits it best
        if len(np.unique(whole[k])) < 2:                      # all in one turn (461846461935073024: two dips 0.03 days apart): no period to fit
            continue
        period, start = (float(y) for y in np.polyfit(whole[k], events, 1, w=1 / close))
        if np.any(np.abs(events - start - whole[k] * period) > close + close[0]):
            continue
        each = turns(period, start, long, series)
        word = {n: verdict(*v) for n, v in each.items()}
        apart = {n for n, v in each.items() if v[3] and n not in whole[k]}
        best = {"period": period, "start": start, "absent": sum(w == "absent" for w in word.values()), "disputed": sum(w == "disputed" for w in word.values()),
                "normal": sum(v[0] < 0.4 for v in each.values()),
                "foretold and measured": len(each), "measured from the ground": len(apart), "seen from the ground": sum(word[n] == "seen" for n in apart)}
        if not best["absent"] and (best["normal"] < 2 or best["normal"] <= AGAINST * best["foretold and measured"]):
            out.append(best)
    kept = []
    for p in sorted(out, key=lambda x: (x["normal"] / max(x["foretold and measured"], 1), -x["seen from the ground"], -x["foretold and measured"])):
        if all(abs(p["period"] / q["period"] - 1) > SAME for q in kept):
            kept.append(p)
    return sorted(kept, key=lambda x: -x["period"])


def settled(kept, series):
    """The one period of those left, if there is one: alone, or with far more of its eclipses seen from the ground than chance gives it and than any other has."""
    from scipy.stats import binom
    kept = [k for k in kept if not k.get("disputed")]           # surveys that disagree on an eclipse are looked into, never settled over
    if len(kept) < 2:
        return kept[0] if kept else None
    rate = max([float(np.mean(off > 0.5 * deep)) for _, off, deep, _, ground in series if ground], default=1)
    a, b = sorted(kept, key=lambda x: x["normal"] - x["seen from the ground"])[:2]          # half the period sees the same ones, and foretells others that did not come
    chance = len(kept) * binom.sf(a["seen from the ground"] - 1, a["measured from the ground"], max(rate, 0.01))
    return a if a["seen from the ground"] - a["normal"] >= b["seen from the ground"] - b["normal"] + MORE and chance < SURE else None


def hourly(light):
    """(middle of each hour, the deeper of the two light curves there, the noise): taking slow changes out can take an eclipse out, so both must be normal to say it did not come."""
    t, raw, flat = light
    hour = np.floor(t / BIN)
    at, start = np.unique(hour, return_index=True)
    a, b = (np.array([np.median(x) for x in np.split(y, start[1:])]) for y in (raw, flat))
    a = a - np.array([np.median(a[np.abs(at - h) * BIN < 3]) for h in at])
    step = np.diff(b)[np.diff(at) == 1]
    return (at + 0.5) * BIN, np.maximum(a, b), 1.4826 * float(np.median(np.abs(step))) / np.sqrt(2) if len(step) else 1.0


def everything(x, fade, v, deep):
    """Every survey's measurements of a star, as `left` takes them."""
    series = []
    for t, off in measured(x, float(np.mean(fade["mjd"]))).values():
        off = off - np.median(off) if len(t) else off
        noise = 1.4826 * float(np.median(np.abs(off))) if len(t) >= 20 else np.inf
        if noise < fade["depth"] / 4:
            series.append((t, off, fade["depth"], noise, True))
    for light in curves(x["source_id"], v):
        t, off, noise = hourly(light)
        series.append((t, off, deep, noise, False))
    return series


def one(job):
    x, fade, v = job
    star, dips = x["source_id"], [d for d in eclipses(v["watched"]) if d[1] > IMAGES or not v.get("from images")]
    if not dips or v["own light"] < OWN:
        return star, None
    series = everything(x, fade, v, float(np.median([d[1] for d in dips])))
    found = left(dips, fade, series)
    # the same without Gaia's fade or any measurement within a day of it: a period found so is a test of the fade, not fitted to it
    lo, hi = min(fade["mjd"]) - 1, max(fade["mjd"]) + 1
    held = lambda some: [(t[(t < lo) | (t > hi)], off[(t < lo) | (t > hi)], *rest) for t, off, *rest in some]
    apart = held(series)
    alone = settled(left(dips, None, apart), apart)
    got = {"dips": [[round(float(y), 3) for y in d[:3]] for d in dips], "fade": fade["depth"], "own light": v["own light"], "periods left": found,
           "settled": settled(found, series), "settled without the fade": alone}
    if got["settled"] is None:                         # two kinds of eclipse, unevenly spaced or unlike in depth
        every = [d for d in eclipses(v["watched"], 0) if d[1] > IMAGES or not v.get("from images")]
        # TESS's light judged against another depth: the ground's is the fade's whatever the kind, so the curves are read once
        deep_as = lambda deep, some=series: [(t, off, d if ground else deep, noise, ground) for t, off, d, noise, ground in some]
        both = two_kinds(every, fade, deep_as)
        if both and MANY_WAYS in both[0]:
            got[MANY_WAYS] = both[0][MANY_WAYS]
        elif both:
            ours = deep_as(both[0]["kind depth"])
            got |= {"two kinds left": both, "settled": settled([b for b in both if b["fade in"] == both[0]["fade in"]], ours) if len({b["fade in"] for b in both}) == 1 else None}
        # without the fade too, whether or not one was found with it: a period TESS and the ground settle that leaves the fade out is TESS saying otherwise
        without = None if alone else two_kinds(every, None, lambda deep: deep_as(deep, apart))
        if without and MANY_WAYS not in without[0]:
            got["settled without the fade"] = settled(without, deep_as(without[0]["kind depth"], apart))
    return star, got


def made_up(job):
    """(star, of WRONG made-up times for Gaia's fade: how many leave a period, and how many one that is settled)."""
    x, fade, v = job
    dips = eclipses(v["watched"])
    series = everything(x, fade, v, float(np.median([d[1] for d in dips])))
    r, some, one_left = np.random.default_rng(5), 0, 0
    for _ in range(WRONG):
        kept = left(dips, {"mjd": [np.mean(fade["mjd"]) + r.choice([-1, 1]) * r.uniform(1, 400)], "depth": fade["depth"]}, series)
        some, one_left = some + bool(kept), one_left + bool(settled(kept, series))
    return x["source_id"], some, one_left


def main(names):
    chance = names == ["chance"]
    kept = {n: json.loads((HERE / f"{n}.json").read_text(encoding="utf-8")) for n in ("tess", "periods")}
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    def fade_of(s):
        """Gaia's fade the star is timed from: step 4's; for a star named here that step 4 does not hold (one measured once, step 14), the fade
        its own period search times it from, or its deepest where none is confirmed."""
        if s in kept["periods"]:
            return kept["periods"][s]["fade"]
        if names and s in names and s in stars:
            if any(f["confirmed"] or f.get("seen by another survey") for f in stars[s]["fades"]):
                return timed_by(stars[s])
            return max(stars[s]["fades"], key=lambda f: f["depth"])
        return None
    jobs = [(stars[s], fade_of(s), v) for s, v in kept["tess"].items() if fade_of(s) is not None and (chance or not names or s in names)
            and any(trusted(d) for w in v["watched"] for d in w["dips"])]
    if chance:
        found = json.loads((HERE / "tess_periods.json").read_text(encoding="utf-8"))
        with ProcessPoolExecutor(8) as pool:
            got = {s: {"tried": WRONG, "leave a period": a, "leave a settled one": b} for s, a, b in pool.map(made_up, [j for j in jobs if found.get(j[0]["source_id"], {}).get("settled")])}
        (HERE / "tess_chance.json").write_text(json.dumps(got, indent=1), encoding="utf-8")
        print(*(f"{s}: of {v['tried']} made-up times {v['leave a period']} leave a period, {v['leave a settled one']} a settled one" for s, v in got.items()), sep="\n")
        return
    with ProcessPoolExecutor(8) as pool:
        out = {}
        for n, (s, v) in enumerate(pool.map(one, jobs), 1):
            if v:
                out[s] = v
            print(f"{n} of {len(jobs)} stars", flush=True)
    path = HERE / "tess_periods.json"
    if names:                                    # stars named are added to what the record holds, the rest kept as they were
        out = {**{s: v for s, v in json.loads(path.read_text(encoding="utf-8")).items() if s not in names}, **out}
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    for s, v in sorted(out.items(), key=lambda x: (x[1]["settled"] is None, len(x[1]["periods left"]))):
        show = [v["settled"]] if v["settled"] else v["periods left"][:6]
        print(f"{s}: {len(v['dips'])} dips of {np.median([d[1] for d in v['dips']]):.3f} (Gaia {v['fade']:.3f}); {len(v['periods left'])} left{', settled' if v['settled'] else ''}: "
              + ", ".join(f"{p['period']:.4f} ({p['normal']} normal of {p['foretold and measured']}, {p['seen from the ground']} of {p['measured from the ground']} seen from the ground)" for p in show))


if __name__ == "__main__":
    main(sys.argv[1:])
