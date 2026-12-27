"""Each explained star's other fades, graded one by one (S17): an eclipse explained must not retire an extra dip of the same star.

    python tools/gaia_behaviours.py          data/analysis/gaia_overlap/fades/behaviours.json
    python tools/gaia_behaviours.py ground   behaviours_ground.json: the fades outside their eclipses that all bands support, in ASAS-SN and ZTF
    python tools/gaia_behaviours.py fold     behaviours_fold.json: the same fades, each survey folded on the period at the fade's own phase
    python tools/gaia_behaviours.py slow     behaviours_slow.json: slow fades and colour changes of every graded star, against ordinary stars
    python tools/gaia_behaviours.py timing   behaviours_timing.json: eclipse times season by season in ASAS-SN and ZTF, curved or not
    python tools/gaia_behaviours.py timing long  behaviours_timing_long.json: the periods over 30 days, each eclipse timed by itself

A star is explained (fades/confidence.json) by a period timed from one of its fades (fades/periods.json, "fade"), and the grade speaks for that
fade only. Gaia often saw the same star faint at other times. Fixed before it was run:

- The stars: every graded star whose level rests on a period (repeating, one survey, orbit, and the three kinds of eclipses in TESS) with that
  period, the half width of its eclipse used in the grading and its curve kept (fades/curves).
- Its fades: its sound G visits faint by the search's own bar (`gaia_guard.sound_visits`, as `gaia_ztf_dips.py` reads them), those within
  JOIN days of each other taken as one fade at their mean time, its depth the faintest visit's. The fade within JOIN days of the grading's
  fade is the explained one.
- Each other fade: in an eclipse when it falls within the half width of a time the period foretells from the explained fade; at half
  phase when within it of halfway between two (a second eclipse, if the orbit is near round, or the period's double); otherwise outside.
- The control: a random time falls in an eclipse with chance 2 x half width / period (at half phase, the same). Summed over every other
  fade, the count expected by chance; more in eclipse than that says the periods hold beyond the fade they were timed from.
- A star with a fade outside both is one whose explanation does not cover all it did: it is listed, each such fade with its date and
  depth, as a behaviour still to explain, not as a discovery.
- Added after the first pass showed the fades outside shallower than those in eclipse (median 0.044 against 0.066 mag) and commoner at
  long periods, as noise just over the bar would be; fixed before this step ran: each other fade judged in blue and red light as the
  explained fades were (`gaia_fades_bands.share` and `verdict`, with only that fade's own visits counted as faint, its depth its own), and
  the fades outside counted by verdict. Only those supported by all bands are behaviours to explain. A period's error over years can move an eclipse: the cycles from the explained
  fade are given, and a fade outside only where the period is long against Gaia's span is read with that in mind.
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FADES = ROOT / "data" / "analysis" / "gaia_overlap" / "fades"
JOIN = 1.0              # days within which faint visits are one fade
EXPLAINED = ("repeating", "one survey", "orbit", "eclipses in TESS", "eclipses in TESS, period fitted with the fade",
             "eclipses in TESS, timed by Gaia's own")


def fades_of(day, faint, g):
    """[(mean day, depth)] of the faint visits, those within JOIN days of each other as one fade."""
    k = np.flatnonzero(faint)
    if not len(k):
        return []
    k = k[np.argsort(day[k])]
    groups = np.split(k, np.flatnonzero(np.diff(day[k]) > JOIN) + 1)
    return [(float(day[gr].mean()), float(g[gr].max())) for gr in groups]


def where(t, t0, period, half):
    """('in an eclipse' | 'at half phase' | 'outside', days from the nearest foretold eclipse, cycles from t0)."""
    cycles = (t - t0) / period
    off = abs(cycles - round(cycles)) * period
    mid = abs(cycles - 0.5 - round(cycles - 0.5)) * period
    word = "in an eclipse" if off <= half else "at half phase" if mid <= half else "outside"
    return word, round(off, 3), int(round(cycles))


def main():
    import pyarrow.parquet as pq
    from gaia_fades import COLUMNS, GAIA_MJD
    from gaia_fades_bands import SUPPORTED, share, verdict
    from gaia_guard import sound_visits
    grades = json.loads((FADES / "confidence.json").read_text(encoding="utf-8"))
    periods = json.loads((FADES / "periods.json").read_text(encoding="utf-8"))
    typical = {x["source_id"]: x["typical"] for x in json.loads((FADES / "list.json").read_text(encoding="utf-8"))["stars"]}
    stars, expected, counts = {}, {"in an eclipse": 0.0, "at half phase": 0.0}, {"in an eclipse": 0, "at half phase": 0, "outside": 0}
    skipped = {}
    bands = {"in an eclipse": {}, "at half phase": {}, "outside": {}}
    for s, v in grades.items():
        if v["level"] not in EXPLAINED or not v.get("period"):
            continue
        curve = FADES / "curves" / f"{s}.parquet"
        if s not in periods or not periods[s].get("fade") or not v.get("half width") or not curve.exists() or s not in typical:
            skipped[s] = v["level"]
            continue
        period, half = float(v["period"]), float(v["half width"])
        t0 = float(np.mean(periods[s]["fade"]["mjd"]))
        day, faint = sound_visits(curve, typical[s])
        if not len(day):
            skipped[s] = v["level"]
            continue
        t = pq.read_table(curve)
        days_all = t[COLUMNS[0]].to_numpy(zero_copy_only=False).astype(float) + GAIA_MJD
        g_all = t[COLUMNS[1]].to_numpy(zero_copy_only=False).astype(float)
        ok = np.isfinite(days_all + g_all)
        order = np.argsort(days_all[ok])
        days_all, g_all = days_all[ok][order], g_all[ok][order]
        near = np.clip(np.searchsorted(days_all, day), 1, len(days_all) - 1)
        near = np.where(np.abs(days_all[near - 1] - day) < np.abs(days_all[near] - day), near - 1, near)
        g = g_all[near] - np.median(g_all[near])         # each kept visit's G less the median of the kept visits
        blue, red = (t[c].to_numpy(zero_copy_only=False).astype(float)[ok][order][near] for c in COLUMNS[4:6])
        found = fades_of(day, faint, g)
        others = []
        for at, depth in found:
            if abs(at - t0) <= JOIN:
                continue
            word, off, cycles = where(at, t0, period, half)
            counts[word] += 1
            chance = min(1.0, 2 * half / period)
            expected["in an eclipse"] += chance
            expected["at half phase"] += chance
            got = share(g, (blue, red), depth, only=np.abs(day - at) <= JOIN)
            colour = verdict(got[0], got[1], got[3]) if got else "too few colours"
            bands[word][colour] = bands[word].get(colour, 0) + 1
            others.append({"day": round(at, 3), "depth": round(depth, 3), "where": word, "days from an eclipse": off, "cycles": cycles,
                           "bands": colour})
        stars[s] = {"level": v["level"], "period": period, "half width": half, "explained fade": round(t0, 3), "fades": len(found),
                    "other fades": others, "outside": sum(o["where"] == "outside" for o in others),
                    "outside, supported by all bands": sum(o["where"] == "outside" and o["bands"] == SUPPORTED for o in others)}
    left = {s: x for s, x in stars.items() if x["outside, supported by all bands"]}
    out = {"rule": "tools/gaia_behaviours.py", "stars": len(stars), "skipped (no period fade, half width, curve or visits)": len(skipped),
           "with other fades": sum(bool(x["other fades"]) for x in stars.values()),
           "other fades": counts, "expected by chance": {k: round(v, 1) for k, v in expected.items()},
           "other fades by bands": bands,
           "stars with a fade outside its eclipses": sum(bool(x["outside"]) for x in stars.values()),
           "stars with a fade outside its eclipses supported by all bands": len(left),
           "by level": {lv: {"stars": sum(x["level"] == lv for x in stars.values()), "with a supported fade outside": sum(x["level"] == lv for x in left.values())}
                        for lv in EXPLAINED},
           "outside, supported by all bands": dict(sorted(left.items(), key=lambda kv: -max(o["depth"] for o in kv[1]["other fades"]
                                                                                       if o["where"] == "outside" and o["bands"] == SUPPORTED))),
           "all": stars, "skipped": skipped}
    (FADES / "behaviours.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in list(out)[:11]}, indent=1))


def ground():
    """The fades outside their eclipses that all bands support, each looked for in ASAS-SN and ZTF at the same moment with the words of
    `gaia_fades_single.looked_for` (seen, not seen, faint within a day, no measurement), the light kept under gaia_overlap/ground read
    first. Fixed before it was run. A fade seen on the ground is the star's own, not Gaia's fault; one not seen within two hours by a
    survey that could see its depth is doubtful. Writes fades/behaviours_ground.json."""
    from concurrent.futures import ThreadPoolExecutor
    from collections import Counter
    from gaia_eclipse import measurements
    from gaia_fades_single import looked_for
    from gaia_rare import ztf
    d = json.loads((FADES / "behaviours.json").read_text(encoding="utf-8"))["outside, supported by all bands"]
    place = {x["source_id"]: (x["ra"], x["dec"]) for x in json.loads((FADES / "list.json").read_text(encoding="utf-8"))["stars"]}

    def one(item):
        star, x = item
        series = {}
        for name, call in (("ASAS-SN", lambda: measurements(int(star), errors=True)), ("ZTF", lambda: ztf(star, at=place[star]))):
            try:
                got = [np.asarray(c, float) for c in call()[:3]]
            except (Exception, SystemExit) as e:
                series.setdefault("not answered", []).append(f"{name}: {str(e)[:80]}")
                continue
            if len(got[0]):
                series[name] = got
        gone = series.pop("not answered", [])
        fades = [{**o, **looked_for({"mjd": [o["day"]], "depth": o["depth"]}, series)} for o in x["other fades"]
                 if o["where"] == "outside" and o["bands"] == "supported by all bands"]
        return star, {"level": x["level"], "period": x["period"], "fades": fades, **({"not answered": gone} if gone else {})}
    with ThreadPoolExecutor(4) as pool:
        out = dict(pool.map(one, d.items()))
    words = Counter(f.get(w, "no measurement") for v in out.values() for f in v["fades"] for w in ("ASAS-SN", "ZTF"))
    best = Counter("seen" if any(f.get(w) == "seen" for w in ("ASAS-SN", "ZTF")) else
                   "not seen" if any(f.get(w) == "not seen" for w in ("ASAS-SN", "ZTF")) else
                   "faint within a day" if any(f.get(w) == "faint within a day" for w in ("ASAS-SN", "ZTF")) else "no measurement"
                   for v in out.values() for f in v["fades"])
    summary = {"stars": len(out), "fades": sum(len(v["fades"]) for v in out.values()), "each survey's word": dict(words),
               "fade by its best word (seen, then not seen, then faint within a day)": dict(best),
               "stars with a fade seen on the ground": sum(any(f.get(w) == "seen" for f in v["fades"] for w in ("ASAS-SN", "ZTF")) for v in out.values())}
    (FADES / "behaviours_ground.json").write_text(json.dumps({"rule": "tools/gaia_behaviours.py ground", **summary, "stars": out}, indent=1) + "\n",
                                                  encoding="utf-8")
    print(json.dumps(summary, indent=1))


FAINT = 0.5             # of the fade's depth, and over 2 errors: a folded measurement faint at the fade's phase
SURE = 0.001            # binomial chance at most this, with the share at the phase over twice the share elsewhere


def fold():
    """Each supported fade outside its eclipses (behaviours.json), each survey's light (ASAS-SN, ZTF g and r together as `gaia_rare.ztf`
    gives them) folded on the star's period: within the half width of the fade's own phase, how many measurements are faint by FAINT of
    the fade's depth and over two errors, against the share faint elsewhere, its eclipses and half phase left out. A survey says "repeats"
    where the binomial chance of so many is at most SURE and the share at the phase is over twice that elsewhere, "not seen" where it has
    10 or more measurements there and is not so, "too few" under 10. A fade that repeats is a second eclipse of the same pair (an eccentric
    orbit, or the period's harmonic) and is explained by it; one with 10 or more measurements there in a survey and no repeat is a behaviour
    the pair does not make. Fixed before it was run. Writes fades/behaviours_fold.json."""
    from collections import Counter
    from concurrent.futures import ThreadPoolExecutor

    from scipy.stats import binom

    from gaia_eclipse import measurements
    from gaia_rare import ztf
    d = json.loads((FADES / "behaviours.json").read_text(encoding="utf-8"))["outside, supported by all bands"]
    place = {x["source_id"]: (x["ra"], x["dec"]) for x in json.loads((FADES / "list.json").read_text(encoding="utf-8"))["stars"]}

    def judge(t, off, error, phase, x, depth):
        p, t0, half = x["period"], x["explained fade"], x["half width"]
        cyc = (t - t0) / p
        away = lambda c: np.abs(((cyc - c + 0.5) % 1) - 0.5) * p          # noqa: E731
        error = np.maximum(error, 0.01)
        faint = (off >= FAINT * depth) & (off > 2 * error)
        there = away(phase) <= half
        rest = ~there & (away(0) > half) & (away(0.5) > half)
        n, k, m = int(there.sum()), int((faint & there).sum()), int(rest.sum())
        base = max((faint & rest).sum() / m, 1 / max(m, 1)) if m else 1.0
        if n < 10:
            return {"word": "too few", "there": n}
        chance = float(binom.sf(k - 1, n, base)) if k else 1.0
        word = "repeats" if chance <= SURE and k / n > 2 * base else "not seen"
        return {"word": word, "there": n, "faint there": k, "share elsewhere": round(float(base), 3), "chance": float(f"{chance:.2g}")}

    def one(item):
        star, x = item
        series, gone = {}, []
        for name, call in (("ASAS-SN", lambda: measurements(int(star), errors=True)), ("ZTF", lambda: ztf(star, at=place[star]))):
            try:
                got = [np.asarray(c, float) for c in call()[:3]]
            except (Exception, SystemExit) as e:
                gone.append(f"{name}: {str(e)[:80]}")
                continue
            if len(got[0]):
                series[name] = got
        fades = []
        for o in x["other fades"]:
            if o["where"] != "outside" or o["bands"] != "supported by all bands":
                continue
            phase = ((o["day"] - x["explained fade"]) / x["period"]) % 1
            fades.append({**o, "phase": round(phase, 3), **{n: judge(*v, phase, x, o["depth"]) for n, v in series.items()}})
        return star, {"level": x["level"], "period": x["period"], "fades": fades, **({"not answered": gone} if gone else {})}
    with ThreadPoolExecutor(4) as pool:
        out = dict(pool.map(one, d.items()))

    def best(f):
        w = [f[n]["word"] for n in ("ASAS-SN", "ZTF") if n in f]
        return "repeats" if "repeats" in w else "not seen" if "not seen" in w else "too few"
    summary = {"stars": len(out), "fades": sum(len(v["fades"]) for v in out.values()),
               "fade by its best word": dict(Counter(best(f) for v in out.values() for f in v["fades"])),
               "stars with a fade that repeats": sum(any(best(f) == "repeats" for f in v["fades"]) for v in out.values()),
               "stars whose every such fade repeats": sum(all(best(f) == "repeats" for f in v["fades"]) for v in out.values()),
               "stars not answered by a survey": sum("not answered" in v for v in out.values())}
    (FADES / "behaviours_fold.json").write_text(json.dumps({"rule": "tools/gaia_behaviours.py fold", **summary, "stars": out}, indent=1) + "\n",
                                                encoding="utf-8")
    print(json.dumps(summary, indent=1))


YEAR = 365.25
LEAST_IN_YEAR = 5       # sound visits a year must have to be counted
SLOW = 0.05             # mag: the yearly medians' range in G, or in BP - RP, that may be called a change
SIGMA = 5               # and over this many errors of the two years that make it
MATCHED = 5             # ordinary stars matched to each graded star


def yearly(day, value):
    """[(median, error)] of each year of visits (from the first) with LEAST_IN_YEAR or more."""
    out = []
    for y in np.unique(((day - day.min()) // YEAR).astype(int)):
        v = value[((day - day.min()) // YEAR).astype(int) == y]
        v = v[np.isfinite(v)]
        if len(v) >= LEAST_IN_YEAR:
            m = np.median(v)
            out.append((float(m), float(max(0.003, 1.4826 * np.median(np.abs(v - m))) * 1.25 / np.sqrt(len(v)))))
    return out


def change(years):
    """(range of the yearly medians, how many errors it is), or None under two years."""
    if len(years) < 2:
        return None
    hi, lo = max(years), min(years)
    return round(float(hi[0] - lo[0]), 3), round(float((hi[0] - lo[0]) / np.hypot(hi[1], lo[1])), 1)


def slow_of(path, typical, eclipses=None, star=None):
    """{"G": (range, errors), "BP-RP": ...} of a star's sound visits, its faint visits (by the search's bar) and, given (t0, period, half
    width), its eclipses and half phase left out."""
    import pyarrow.parquet as pq

    from gaia_fades import COLUMNS, GAIA_MJD
    from gaia_guard import sound_visits
    t = pq.read_table(path)
    if star is not None:                   # a file of gaia_inject.py's holds twenty stars: one at a time
        import io

        import pyarrow as pa
        t = t.filter(pa.compute.equal(t["source_id"], pa.scalar(int(star), t["source_id"].type)))
        path = io.BytesIO()
        pq.write_table(t, path)
        path.seek(0)
    day, faint = sound_visits(path, typical)
    if not len(day):
        return None
    days_all = t[COLUMNS[0]].to_numpy(zero_copy_only=False).astype(float) + GAIA_MJD
    ok = np.isfinite(days_all)
    order = np.argsort(days_all[ok])
    days_all = days_all[ok][order]
    near = np.clip(np.searchsorted(days_all, day), 1, len(days_all) - 1)
    near = np.where(np.abs(days_all[near - 1] - day) < np.abs(days_all[near] - day), near - 1, near)
    g, bp, rp = (t[c].to_numpy(zero_copy_only=False).astype(float)[ok][order][near] for c in (COLUMNS[1], COLUMNS[4], COLUMNS[5]))
    keep = ~faint
    if eclipses:
        t0, period, half = eclipses
        cyc = (day - t0) / period
        keep &= (np.abs(cyc - np.round(cyc)) * period > half) & (np.abs(cyc - 0.5 - np.round(cyc - 0.5)) * period > half)
    kept = g[keep][np.isfinite(g[keep])]
    scatter = float(1.4826 * np.median(np.abs(kept - np.median(kept)))) if len(kept) else None
    return {"G": change(yearly(day[keep], g[keep])), "BP-RP": change(yearly(day[keep], bp[keep] - rp[keep])), "scatter": scatter,
            "G mag": float(np.nanmedian(g))}


def slow():
    """Slow fades and colour changes (S17), fixed before it was run. Every graded star (confidence.json) and, as the control, the ordinary
    northern stars whose curves `gaia_inject.py sample` keeps: each star's sound visits by year, its faint visits left out and, for a star
    explained by a period, its eclipses and half phase too; the range of its yearly medians in G and in BP - RP. A change is a range of
    SLOW mag or more and SIGMA errors or more. Given: the share of stars with each change, by level and in the control, and every graded star
    with one. A slow change is no discovery: spots, a third star, a giant's pulsation and Gaia's own calibration from year to year all make
    them, the last in ordinary stars too, which is what the control says."""
    from collections import Counter
    grades = json.loads((FADES / "confidence.json").read_text(encoding="utf-8"))
    typical = {x["source_id"]: x["typical"] for x in json.loads((FADES / "list.json").read_text(encoding="utf-8"))["stars"]}
    periods = json.loads((FADES / "periods.json").read_text(encoding="utf-8"))
    out = {}
    for s, v in grades.items():
        curve = FADES / "curves" / f"{s}.parquet"
        if not curve.exists() or s not in typical:
            continue
        per = None
        if v["level"] in EXPLAINED and v.get("period") and v.get("half width"):
            if s in periods and periods[s].get("fade"):
                per = (float(np.mean(periods[s]["fade"]["mjd"])), float(v["period"]), float(v["half width"]))
        got = slow_of(curve, typical[s], per)
        if got:
            out[s] = {"level": v["level"], **got}
    control = {}
    import pyarrow.compute  # noqa: F401
    import pyarrow.parquet as pq
    for curve in sorted((FADES.parent / "inject" / "curves").glob("*.parquet")):
        for star in np.unique(pq.read_table(curve, columns=["source_id"])["source_id"].to_numpy()):
            if str(star) not in control and str(star) not in grades:
                got = slow_of(curve, 0.0, star=star)
                if got:
                    control[str(star)] = got

    def changed(x, k):
        return bool(x[k]) and x[k][0] >= SLOW and x[k][1] >= SIGMA
    groups = {"ordinary stars (control)": list(control.values()), "explained": [x for x in out.values() if x["level"] in EXPLAINED],
              "not explained": [x for x in out.values() if x["level"] == "not explained"],
              "other levels": [x for x in out.values() if x["level"] not in EXPLAINED and x["level"] != "not explained"]}
    shares = {g: {"stars": len(xs), **{f"{k} change": int(sum(changed(x, k) for x in xs)) for k in ("G", "BP-RP")},
                  "both": int(sum(changed(x, "G") and changed(x, "BP-RP") for x in xs))} for g, xs in groups.items()}
    # Added after the first result (control 2.7 per cent with a change in G, graded stars 0.3), fixed before this step ran: a fade is found
    # against a star's own scatter, so the graded stars are quiet ones. Each graded star is matched with the MATCHED ordinary stars nearest
    # in scatter (log) and G magnitude, and the shares compared with those of the matched set.
    pool = [(k, x) for k, x in control.items() if x["scatter"] and x["G mag"]]
    traits = np.array([(np.log10(max(x["scatter"], 1e-4)), x["G mag"]) for _, x in pool])
    spread = traits.std(axis=0)
    matched = {}
    for x in out.values():
        if not (x["scatter"] and x["G mag"]):
            continue
        here = np.array([np.log10(max(x["scatter"], 1e-4)), x["G mag"]])
        for i in np.argsort((((traits - here) / spread) ** 2).sum(axis=1))[:MATCHED]:
            matched.setdefault(pool[i][0], pool[i][1])
    matched_list = list(matched.values())
    shares["ordinary stars matched in scatter and brightness"] = {
        "stars": len(matched_list), **{f"{k} change": int(sum(changed(x, k) for x in matched_list)) for k in ("G", "BP-RP")},
        "both": int(sum(changed(x, "G") and changed(x, "BP-RP") for x in matched_list))}
    listed = {s: x for s, x in out.items() if changed(x, "G") or changed(x, "BP-RP")}
    result = {"rule": "tools/gaia_behaviours.py slow", "shares": shares,
              "by level": dict(Counter(x["level"] for x in listed.values())),
              "stars with a change": dict(sorted(listed.items(), key=lambda kv: -max((kv[1][k] or (0, 0))[0] for k in ("G", "BP-RP")))),
              "all": out, "control": control}
    (FADES / "behaviours_slow.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"shares": shares, "by level": result["by level"]}, indent=1))


SEASON_LEAST = 40       # measurements a season must have to be timed
SEASONS_LEAST = 5       # seasons timed, in one survey, for a verdict
LONGEST = 30.0          # days: a longer period puts too few eclipses in a season to time it
IN_ECLIPSE_LEAST = 3    # a season's measurements within the half width of a foretold eclipse, for it to be timed
TIMING_SURE = 0.001     # shuffle chance for a timing change in one survey
TIMING_BOTH = 0.01      # in each of both surveys, the curvature of one sign
TIMING_SHUFFLES = 5000
TIMING_SEED = 20261227


def timed_seasons(t, mag, err, period, t0, half):
    """Each season's eclipse time (O - C, days, against t0 + n x period), after the period is refined once on the survey's own light:
    [(median day, O - C, error, measurements)] and the period used."""
    from gaia_triple_timing import season_time, template

    def once(period, t0, wide):
        shape = template((t - t0) / period, mag)
        grid = np.linspace(-wide, wide, 401) * period
        got = []
        for year in np.unique(np.floor((t - 58119) / YEAR)):
            k = np.floor((t - 58119) / YEAR) == year
            cyc = (t[k] - t0) / period
            if k.sum() < SEASON_LEAST or np.sum(np.abs(cyc - np.round(cyc)) * period <= half) < IN_ECLIPSE_LEAST:
                continue
            s = season_time(t[k] - t0, mag[k], period, shape, grid)
            if s:
                got.append((float(np.median(t[k])), float(s[0]), float(s[1]), int(k.sum())))
        return got
    first = once(period, t0, 0.2)
    if len(first) >= 3:                                      # the period's error, a straight line in O - C, taken out and the light folded again
        ts, oc, er = (np.array(v) for v in zip(*[(s[0], s[1], s[2]) for s in first]))
        slope, shift = np.polyfit(ts - t0, oc, 1, w=1 / np.maximum(er, 1e-5))
        if abs(slope) * period < 0.05 and np.all(np.abs(oc - shift - slope * (ts - t0)) < 0.2 * period):
            period = period * (1 + slope)
            t0 = t0 + shift
    return once(period, t0, 0.1), period, t0


EACH_LEAST = 8          # measurements within 3 half widths of a foretold eclipse, for that one eclipse to be timed (long periods)


def timed_eclipses(t, mag, err, period, t0, half):
    """Each eclipse's time (O - C, days), for periods over LONGEST, as timed_seasons does with seasons: the light within reach of each
    foretold eclipse, EACH_LEAST measurements or more and IN_ECLIPSE_LEAST of them within its half width, laid on the whole folded curve.
    A first pass reaches a tenth of the period either side, for a period's error; a second, after the straight line is taken out, three
    half widths, the shift searched over two."""
    from gaia_triple_timing import season_time, template

    def once(period, t0, reach, wide, inside):
        shape = template((t - t0) / period, mag)
        grid = np.linspace(-wide, wide, 401)
        cyc = np.round((t - t0) / period)
        got = []
        for n in np.unique(cyc):
            k = (cyc == n) & (np.abs(t - t0 - n * period) <= reach)
            if k.sum() < EACH_LEAST or np.sum(np.abs(t[k] - t0 - n * period) <= inside) < IN_ECLIPSE_LEAST:
                continue
            s = season_time(t[k] - t0, mag[k], period, shape, grid)
            if s:
                got.append((float(t0 + n * period), float(s[0]), float(s[1]), int(k.sum())))
        return got
    first = once(period, t0, 0.1 * period + 2 * half, 0.1 * period, 0.1 * period + half)
    if len(first) >= 3:
        ts, oc, er = (np.array(v) for v in zip(*[(s[0], s[1], s[2]) for s in first]))
        slope, shift = np.polyfit(ts - t0, oc, 1, w=1 / np.maximum(er, 1e-5))
        if abs(slope) * period < 0.05 and np.all(np.abs(oc - shift - slope * (ts - t0)) < 0.2 * period):
            period = period * (1 + slope)
            t0 = t0 + shift
    return once(period, t0, 3 * half, 2 * half, half), period, t0


def curvature(ts, oc, err, rng):
    """Is O - C curved (a period that changes) or does it wander beyond a straight line? The gain in chi^2 from a parabola over a line,
    and the chance of so large a gain with the season times shuffled among the seasons, each keeping its error."""
    x = (ts - ts.mean()) / YEAR
    w = 1 / np.maximum(err, 1e-5)

    def gain(o):
        line = np.polyfit(x, o, 1, w=w)
        para = np.polyfit(x, o, 2, w=w)
        return float(np.sum(((o - np.polyval(line, x)) * w) ** 2) - np.sum(((o - np.polyval(para, x)) * w) ** 2)), float(para[0])
    got, curve = gain(oc)
    shuffled = np.array([gain(oc[p])[0] for p in (rng.permutation(len(oc)) for _ in range(TIMING_SHUFFLES))])
    line = np.polyfit(x, oc, 1, w=w)
    left = float(np.sum(((oc - np.polyval(line, x)) * w) ** 2) / max(len(oc) - 2, 1))
    span = x.max() - x.min()
    return {"gain (chi^2)": round(got, 2), "chance": float((np.sum(shuffled >= got) + 1) / (TIMING_SHUFFLES + 1)),
            "curvature (days per year^2)": float(f"{curve:.3g}"), "size over the span (minutes)": round(float(abs(curve) * span ** 2 / 4 * 1440), 1),
            "chi^2 per degree left by a line": round(left, 2), "median error (minutes)": round(float(np.median(err)) * 1440, 1)}


def timing(long=False):
    """Timing changes of the explained eclipsers (S17), fixed before it was run. Every star of behaviours.json "all" (explained by a period
    timed from one of its fades, with its eclipse's half width): ASAS-SN's g light (`gaia_triple_timing.asassn`) and ZTF's (`gaia_rare.ztf`,
    g and r each on its own usual), the light kept under gaia_overlap/ground read first. In each survey the light is folded on the graded
    period from the explained fade (periods over LONGEST days are not timed: a season holds too few eclipses); each season (a year from
    MJD 58119) of SEASON_LEAST measurements or more, IN_ECLIPSE_LEAST of them within the half width of a foretold eclipse, is timed by the shift that best
    lays it on the whole folded curve (`gaia_triple_timing.season_time`); a straight line in those times, the period's error, is taken out
    and the light folded and timed again. With SEASONS_LEAST seasons or more, the times are fitted by a line and by a parabola: a period that
    changes (mass moving between the stars, a third star on an orbit longer than the surveys) curves them. The control is each star's own:
    the same gain with the season times shuffled among the seasons, TIMING_SHUFFLES times. A timing change in one survey: shuffle chance at
    most TIMING_SURE; in both: each at most TIMING_BOTH with curvature of the same sign. With some 660 survey tests, about 0.7 are expected at
    TIMING_SURE by chance and about 0.07 star pairs at TIMING_BOTH; the counts are given against that. A curved O - C is no discovery: mass
    transfer, apsidal motion, a third star and spots moving on a spotted star's light all make one; it is a behaviour to grade, and a star
    with one in both surveys is to be timed in TESS sector by sector next (`gaia_triple_timing.by_sector`), a step of its own. Gaia's own
    fades time an eclipse only to its half width and enter as t0 alone. Writes fades/behaviours_timing.json.

    `timing long` (added after that run, fixed before this one): the stars it left with periods over LONGEST days, each eclipse timed by
    itself (`timed_eclipses`) where it timed seasons, SEASONS_LEAST eclipses or more for a verdict, the times shuffled among the eclipses;
    every rule else the same. Writes fades/behaviours_timing_long.json."""
    from collections import Counter
    from concurrent.futures import ThreadPoolExecutor

    from asassnV3 import Client

    from gaia_rare import ztf
    from gaia_triple_timing import asassn
    d = json.loads((FADES / "behaviours.json").read_text(encoding="utf-8"))["all"]
    place = {x["source_id"]: (x["ra"], x["dec"]) for x in json.loads((FADES / "list.json").read_text(encoding="utf-8"))["stars"]}
    client = Client()

    def one(item):
        star, x = item
        rng = np.random.default_rng(TIMING_SEED + int(star) % 100000)
        out = {"level": x["level"], "period": x["period"], "half width": x["half width"]}
        if (x["period"] > LONGEST) != long:
            return star, None
        for name, call in (("ASAS-SN", lambda: asassn(star, client)), ("ZTF", lambda: ztf(star, at=place[star]))):
            try:
                t, mag, err = (np.asarray(c, float) for c in call()[:3])
            except (Exception, SystemExit) as e:
                out[name] = {"word": "not answered", "why": str(e)[:80]}
                continue
            ok = np.isfinite(t + mag + err)
            t, mag, err = t[ok], mag[ok], err[ok]
            if len(t) < (EACH_LEAST if long else SEASON_LEAST) * SEASONS_LEAST:
                out[name] = {"word": "too few measurements", "measurements": int(len(t))}
                continue
            seasons, period, t0 = (timed_eclipses if long else timed_seasons)(t, mag, err, x["period"], x["explained fade"], x["half width"])
            got = {"measurements": int(len(t)), "period used": float(f"{period:.8g}"),
                   "seasons": [{"mjd": round(s[0], 1), "O-C minutes": round(s[1] * 1440, 1), "error minutes": round(s[2] * 1440, 1),
                                "measurements": s[3]} for s in seasons]}
            if len(seasons) < SEASONS_LEAST:
                out[name] = {**got, "word": "too few seasons timed"}
                continue
            ts, oc, er = (np.array(v) for v in zip(*[(s[0], s[1], s[2]) for s in seasons]))
            c = curvature(ts, oc, er, rng)
            out[name] = {**got, **c, "word": "timing change" if c["chance"] <= TIMING_SURE else "no change shown"}
        a, z = out.get("ASAS-SN", {}), out.get("ZTF", {})
        both = ("chance" in a and "chance" in z and a["chance"] <= TIMING_BOTH and z["chance"] <= TIMING_BOTH
                and np.sign(a["curvature (days per year^2)"]) == np.sign(z["curvature (days per year^2)"]))
        out["verdict"] = ("timing change in both surveys" if both else
                          "timing change in one survey" if "timing change" in (a.get("word"), z.get("word")) else
                          "no change shown" if "no change shown" in (a.get("word"), z.get("word")) else "not timed")
        return star, out
    with ThreadPoolExecutor(4) as pool:
        out = {k: v for k, v in pool.map(one, d.items()) if v is not None}
    if not long:                                             # the first run's record, as it was written
        out.update({s: {"level": x["level"], "period": x["period"], "half width": x["half width"], "verdict": "period too long to time by season"}
                    for s, x in d.items() if x["period"] > LONGEST})
    tests = sum(("chance" in v.get(n, {})) for v in out.values() for n in ("ASAS-SN", "ZTF"))
    pairs = sum(all("chance" in v.get(n, {}) for n in ("ASAS-SN", "ZTF")) for v in out.values())
    summary = {"stars": len(out), "verdict": dict(Counter(v["verdict"] for v in out.values())),
               "each survey's word": {n: dict(Counter(v.get(n, {}).get("word", "not asked") for v in out.values())) for n in ("ASAS-SN", "ZTF")},
               "survey tests": tests, "expected by chance in one survey": round(tests * TIMING_SURE, 2),
               "stars timed in both": pairs, "expected by chance in both": round(pairs * TIMING_BOTH ** 2 / 2, 3),
               "by level": {lv: dict(Counter(v["verdict"] for v in out.values() if v["level"] == lv)) for lv in EXPLAINED}}
    listed = {s: v for s, v in out.items() if v["verdict"].startswith("timing change")}
    name = "behaviours_timing_long.json" if long else "behaviours_timing.json"
    (FADES / name).write_text(json.dumps({"rule": "tools/gaia_behaviours.py timing" + (" long" if long else ""), **summary, "with a change": listed,
                                                              "all": out}, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["timing", "long"]:
        timing(long=True)
    else:
        {"ground": ground, "fold": fold, "slow": slow, "timing": timing}.get((sys.argv[1:] or [""])[0], main)()
