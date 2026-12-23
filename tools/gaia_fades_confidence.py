"""How sure is each explanation of a short fade? One test for all of them, whichever search gave the period.

    python tools/gaia_fades_confidence.py [WORKERS]              data/analysis/gaia_overlap/fades/confidence.json
    python tools/gaia_fades_confidence.py tess                   TESS's word and the stars left only, the searches' grades kept
    python tools/gaia_fades_confidence.py single [WORKERS]       confidence_single.json: the periods of fades Gaia measured once that another survey
                                                                 saw at the same moment (periods_single.json), put to the same test. The other survey's
                                                                 measurement then is left out with Gaia's, as every measurement within 0.3 days of the fade is
    python tools/gaia_fades_confidence.py alone [moved] [WORKERS] confidence_alone.json: the stars whose fades Gaia measured once, no other survey measured
                                                                 then and all bands support, by the periods of dips_alone.json, each timed from its deepest fade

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

Every star has one record here, whatever explains it or does not, so that one file answers which are left:
eclipses in TESS            timed in TESS (gaia_tess_times.py), its pixels say the star itself (gaia_tess_pixels.py), and Gaia's fade falls in one of
                            the eclipses foretold. Found to eclipse is not enough: a fade at another time is something more, and stays open
not explained               the rest, with why: an eclipsing pair whose eclipses miss Gaia's fade, eclipses whose pixels do not say the star, or nothing,
                            with what colours in Gaia say of the fade (gaia_fades_bands.py)
"""
import json
import os
import sys
from collections import Counter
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
LEAST_MIDDLE = 3                # good measurements in mid-eclipse that let one survey contradict by itself (23 Dec 2026: before, only the surveys pooled could)
LOOSE = 1.0                     # TESS's timing at Gaia's dates is too loose when its three errors either side widen the eclipse by more than this times its length (23 Dec 2026)
ECLIPSES = 3
WORKERS = 8
BY_HAND = {"469659419765261312": 904.63, "2005242100771710080": 1137.28, "2056352761339940608": 169.1206}       # docs/gaia-fades.md
# Every pass of every fade with a near-equal companion at the edge of Gaia's window along the scan (gaia_fades_scan.py, scan.json), which the
# test fixed before it ran (gaia_scan_companions.py deep, 22 December 2026) found makes deep faint passes: put down to the companion
COMPANION = {"2135687885400255872", "2581313351062249344"}
SHORT = 0.1                     # days either side of mid-eclipse: an eclipse on an orbit of months lasts longer
HALVES = (0.04, 0.1, 0.25, 0.7, 2.0)     # days
WEAKER = ("one survey", "orbit", "possible")    # levels TESS's eclipses, the star's own with the fade in one, may lift
DEPTHS = 2                      # Gaia's G against TESS's red light: a fade up to this many times what the eclipse can take off may be it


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
    # a survey that measured the middle of the eclipses well and finds the star normal there contradicts it by itself: the others' many
    # measurements of other eclipses do not outvote it (a missing or changed eclipse is something more, not noise)
    contradicted = contradicted or any(x["in the middle"] >= LEAST_MIDDLE and x["normal there"] > AGAINST * x["in the middle"]
                                       for x in (got["surveys"].values() if got else ()))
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


def tess_says(star, fade, timed, pixels, own=1.0):
    """(level, what it rests on) from TESS, or None where TESS timed no eclipses. TESS explains Gaia's fade only if every faint time of it falls in an
    eclipse of the star's own (its pixels say so, for each kind used), and the fade is no deeper than DEPTHS times what such an eclipse can take off
    the star (TESS's depth, which its neighbours' light makes shallower, put back by the star's own share of it). A period found with the fade among
    its eclipses, and not without it, is a joint fit, not a test, and is said so."""
    got = timed.get(star)
    if not got:
        return None
    from gaia_fades_period import tdb
    from gaia_tess_times import due
    where = pixels.get(star) or {}
    kinds = [(k, its) for k, its in ((got, where), (got.get("other kind"), where.get("other kind") or {})) if k]
    each = []
    for at in tdb(np.asarray(fade["mjd"], float)):           # every faint time by itself: one in an eclipse does not explain another
        best = None
        for kind, its in kinds:
            when, error = due(kind, round((at - kind["middle"]) / kind["period"]))
            miss = abs(at - when) - kind["length"] / 2 - 3 * error
            if best is None or miss < best[0]:
                best = (miss, its.get("could be it"), kind, min(1.0, (kind["length"] + 6 * error) / kind["period"]), 6 * error / kind["length"])
        each.append(best)
    near = max(e[0] for e in each)
    # how often a time at random would fall in the eclipse allowed at Gaia's dates: the eclipse's length and three errors either side, over the period.
    # The faint times of one fade share one draw of the timing, so the chance is that of the loosest, not a product
    chance, widened = max(e[3] for e in each), max(e[4] for e in each)
    used = {id(e[2]): e[2] for e in each}.values()
    can = min(-2.5 * np.log10(1 - min((1 - 10 ** (-0.4 * float(np.median([x["depth"] for x in k["eclipses"]])))) / max(own, 0.05), 0.99)) for k in used)
    whose = [e[1] for e in each]
    rests = {"period": got["period"], "middle": got["middle"], "eclipses timed": len(got["eclipses"]), "pixels say": whose[0], "hours from the fade to an eclipse": max(round(near * 24, 1), 0),
             "depth an eclipse can give": round(float(can), 3), "Gaia's depth": fade["depth"], **({"in the other kind": True} if any(e[2] is not got for e in each) else {}),
             "period found without the fade": bool(got.get("period found without the fade", True)), "chance of an eclipse then": round(float(chance), 4),
             "eclipse's own share of the orbit": round(float(min(e[2]["length"] / e[2]["period"] for e in each)), 4), "timing widens the eclipse": round(float(widened), 2)}
    if any(w != [star] for w in whose):
        return "not explained", {**rests, "why": "eclipses in TESS, but its pixels do not say they are the star's"}
    if near > 0:
        return "not explained", {**rests, "why": "an eclipsing pair, but Gaia's fade is not in one of its eclipses"}
    if widened > LOOSE:
        return "not explained", {**rests, "why": "an eclipsing pair, but its timing at Gaia's dates is too loose to say an eclipse fell on the fade"}
    if fade["depth"] > DEPTHS * can + 0.02:
        return "not explained", {**rests, "why": "an eclipsing pair, but Gaia's fade is deeper than its eclipses can make it"}
    return ("eclipses in TESS" if rests["period found without the fade"] else "eclipses in TESS, period fitted with the fade"), rests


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
    print(f"{len(out)} of {len(kept['periods'])} stars have an explanation from the searches")
    for way in (*dict.fromkeys(by.values()), None):
        some = [v["level"] for v in out.values() if way in (None, v["by"])]
        print(f"  {way or 'all'}: {len(some)}; " + ", ".join(f"{w} {some.count(w)}" for w in ("repeating", "one survey", "orbit", "possible")))
    whole(out, kept["periods"])


def singles(workers):
    """confidence_single.json: the periods found from one fade another survey saw at the same moment, graded as main grades the rest."""
    found = json.loads((HERE / "periods_single.json").read_text(encoding="utf-8"))
    orbits = json.loads((HERE / "orbits.json").read_text(encoding="utf-8"))
    dips = json.loads((HERE / "dips_single.json").read_text(encoding="utf-8")) if (HERE / "dips_single.json").exists() else {}   # gaia_fades_dips.py single
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    jobs, by = [], {}
    for star, x in found.items():
        way, periods, *more = explained(x, dips.get(star, {}), {}, orbits.get(star, {}).get("orbits", []), [])
        if way:
            by[star] = way
            jobs.append((stars[star], x["fade"], periods, *more))
    with ProcessPoolExecutor(workers) as work:
        out = {star: {"by": by[star], **got} for star, got in work.map(one, jobs, chunksize=2)}
    out.update({star: {"level": "no period"} for star in found if star not in out})
    # periods_single.json keeps stars timed under an earlier rule for "seen", now faint within a day only: their period is still timed from Gaia's own
    # fade, so the grade still says whether that is an eclipse, and what another survey saw then is kept beside it
    standing = json.loads((HERE / "single.json").read_text(encoding="utf-8"))
    out = {star: {"another survey then": standing.get(star, {}).get("standing"), **v} for star, v in out.items()}
    (HERE / "confidence_single.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for then in dict.fromkeys(v["another survey then"] for v in out.values()):
        print(f"{then}: " + ", ".join(f"{w} {n}" for w, n in Counter(v["level"] for v in out.values() if v["another survey then"] == then).most_common()))
    for star, v in out.items():
        if v["level"] in ("repeating", "one survey"):
            print(f"  {star} ({v['another survey then']}): {v['level']}, {v['period']} days, {v.get('evidence')}")


def alone(workers, moved=False):
    """confidence_alone.json: of the stars whose fades no other survey measured at the time, those the dips search found a period for, timed
    from the deepest of Gaia's fades. Nothing else saw that fade, so a grade says the star eclipses then, not that another survey saw it.
    `moved`: the control, confidence_alone_moved.json, each fade put 3 to 50 days from where it was, at random: the grades it still earns are luck's."""
    rng = np.random.default_rng(20261221)
    dips = json.loads((HERE / "dips_alone.json").read_text(encoding="utf-8"))
    stars = {x["source_id"]: x for x in json.loads((HERE / "ranked.json").read_text(encoding="utf-8"))["stars"]}
    jobs = []
    for star, d in dips.items():
        _, periods, *more = explained({}, d, {}, [], [])
        if periods:
            fade = max(stars[star]["fades"], key=lambda f: f["depth"])
            if moved:
                shift = float(rng.uniform(3, 50) * rng.choice([-1, 1]))
                fade = {**fade, "mjd": [m + shift for m in fade["mjd"]]}
            jobs.append((stars[star], fade, periods, *more))
    with ProcessPoolExecutor(workers) as work:
        out = dict(work.map(one, jobs, chunksize=2))
    out.update({star: {"level": "no period"} for star in dips if star not in out})
    (HERE / f"confidence_alone{'_moved' if moved else ''}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"{len(jobs)} of {len(dips)} have a period: " + ", ".join(f"{w} {n}" for w, n in Counter(v["level"] for v in out.values()).most_common()))
    for star, v in out.items():
        if v["level"] in ("repeating", "one survey"):
            print(f"  {star}: {v['level']}, {v['period']} days, {v.get('evidence')}")


def searches_only(kept):
    """confidence.json as the searches left it, before TESS's word was added."""
    return {s: {k: w for k, w in v.items() if k not in ("TESS", "level from the searches")} | {"level": v.get("level from the searches", v["level"])}
            for s, v in kept.items() if v["by"] not in ("TESS", None, "the scan")}


def whole(out, periods):
    """Adds TESS's word and the stars left to the searches' record, writes confidence.json, and counts."""
    bands = json.loads((HERE / "bands.json").read_text(encoding="utf-8"))
    timed, pixels, tess, again = ({} if not (HERE / f"{n}.json").exists() else json.loads((HERE / f"{n}.json").read_text(encoding="utf-8"))
                                  for n in ("tess_times", "tess_pixels", "tess", "conflicts"))
    for star, x in periods.items():
        said = tess_says(star, x["fade"], timed, pixels, tess.get(star, {}).get("own light", 1.0))
        if star in out:
            # a search explained it. No TESS, or TESS unsure whose the eclipses are: the grade stands, and what TESS said is kept beside it. TESS's
            # own eclipses with the fade in one lift a weak grade; the star's own eclipses that leave the fade out contradict it: "conflicted"
            if said:
                out[star]["TESS"] = said[1]
                was = out[star]["level"]
                if said[0].startswith("eclipses in TESS") and was in WEAKER:
                    out[star] = {**out[star], "level from the searches": was, "level": said[0]}
                elif said[0] == "not explained" and said[1]["pixels say"] == [star]:
                    # looked at again by tools/gaia_tess_conflicts.py: Gaia's own eclipses, then Gaia's orbit
                    out[star] = {**out[star], "level from the searches": was, "level": again[star]["level"] if star in again else "conflicted",
                                 **({"looked at again": again[star]["level"]} if star in again else {})}
                    if out[star]["level"] == "not explained":
                        out[star]["colours in Gaia"] = bands.get(star, {}).get("verdict")
            continue
        out[star] = {"by": "TESS" if said and said[0].startswith("eclipses in TESS") else None, "level": said[0] if said else "not explained",
                     **({"TESS": said[1]} if said else {}), "colours in Gaia": bands.get(star, {}).get("verdict")}
    for star in COMPANION:
        if star in out and out[star]["level"] == "not explained":
            out[star] = {**out[star], "by": "the scan", "level": "a companion in Gaia's window"}
    (HERE / "confidence.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    tess = [s for s, v in out.items() if v["by"] == "TESS"]
    rest = [v for v in out.values() if v["level"] == "not explained"]
    lifted, against = (sum(v["by"] not in ("TESS", None) and w(v) for v in out.values()) for w in (lambda v: "level from the searches" in v, lambda v: "why" in v.get("TESS", {})))
    print(f"Of those a search explained: TESS bears out and lifts {lifted}, and says otherwise of {against}, "
          f"{sum(v['level'] == 'conflicted' or 'looked at again' in v for v in out.values())} of them its own eclipses, of which looked at again (gaia_tess_conflicts.py): "
          + (", ".join(f"{w} {n}" for w, n in Counter(v["looked at again"] for v in out.values() if "looked at again" in v).items()) or "none"))
    print(f"{len(tess)} more eclipse in TESS, the star itself, with Gaia's fade in an eclipse; {len(rest)} of {len(out)} are not explained: "
          + ", ".join(f"{w} {[v.get('colours in Gaia') for v in rest].count(w)}" for w in dict.fromkeys(v.get("colours in Gaia") for v in rest)))
    for v in rest:
        if "TESS" in v:
            print(f"  open after TESS: {v['TESS']['why']}, {v['TESS']['period']:.4f} days, {v['TESS']['hours from the fade to an eclipse']} h")


if __name__ == "__main__":
    os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")          # for the workers, one thread each
    if "alone" in sys.argv[1:]:
        alone(next((int(a) for a in sys.argv[1:] if a.isdigit()), WORKERS), "moved" in sys.argv[1:])
    elif "single" in sys.argv[1:]:
        singles(next((int(a) for a in sys.argv[1:] if a.isdigit()), WORKERS))
    elif "tess" in sys.argv[1:]:
        kept = json.loads((HERE / "confidence.json").read_text(encoding="utf-8"))
        whole(searches_only(kept), json.loads((HERE / "periods.json").read_text(encoding="utf-8")))
    else:
        main(next((int(a) for a in sys.argv[1:] if a.isdigit()), WORKERS))
