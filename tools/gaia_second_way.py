"""A second way to find odd stars, beside the search's own rules (S24, looked at after, not a test fixed first).

    python tools/gaia_second_way.py crowd     a larger random crowd: DRAWN more random stars, read as gaia_inject.py reads its own (second_way/crowd/)
    python tools/gaia_second_way.py           data/analysis/gaia_overlap/second_way/second_way.json, features.parquet, and a summary
    python tools/gaia_second_way.py plant     made-up dips, fades and eclipses (gaia_inject.py's) put into HOSTS of the crowd's curves: the share
                                              the second way would put among its oddest, by kind and depth (plant.json)
    python tools/gaia_second_way.py bar       held's planted part with plant.json's bar (held_bar.json), added after held failed on it
    python tools/gaia_second_way.py held      held-out tests: the forest fitted on half the crowd, the other half scored by it and by its own forest,
                                              and plant's made-up events in hosts of the half not fitted (held.json)
    python tools/gaia_second_way.py compare   the share each pathway finds that the other does not: the search's own rule and the second way on
                                              the same made-up events in the same stars, and on the crowd's real stars (compare.json)
    python tools/gaia_second_way.py look      the oddest of no known kind in ASAS-SN and ZTF: each survey's period and swing, and Gaia's signs of a double (look.json)

The search's rules choose its stars; every outside ranking tried so far was run only on those (docs/outside-tools.md). Here the crowd is
gaia_inject.py's random draw of 4,799 northern stars (240 random stars and up to 19 neighbours each from the same block of DR4's bulk
files) and a second draw made the same way (`crowd`, DRAWN random stars), chosen without regard to any rule. For each, about 47 measures of its Gaia G curve (light-curve 0.14.0: spread, shape, variability
against its errors, time structure, a periodogram) and three of its colours; an isolation forest (coniferest 0.2.5, 1,000 trees, five
seeds) is fitted on the crowd alone, so it learns nothing of what the rules prefer.

Only stars the search itself would take are in the crowd: single in Gaia's images and not blended. The first runs kept every star, and
the crowd's oddest of no known kind were then stars swinging by half a magnitude or more in Gaia that ZTF saw steady to 0.05 mag, most of
them with two peaks in Gaia's images (look.json, 24 December 2026).

A score from a forest finds first the stars hardest to measure. So each star's score is put as its rank among the crowd's stars of like
brightness and number of measurements (MATCH cells of G and of visits): near 1, odder than nearly all stars measured as well as it. Then:

- **the crowd's own oddest**, by that rank, as stars no rule chose, to be put through the usual checks: only among those whose faint visits
  BP and RP bear out (gaia_guard.py's test), since the oddest by G alone were Gaia's noise at G 13 to 14, steady in ZTF and ASAS-SN;
- **the 892 stars of fades/curves** (the 529 graded among them) scored by the same forest, never fitted on them: whether the not explained
  rank above the eclipsing pairs when brightness and measurements are matched, and above the crowd at all.
"""
import glob
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent.parent / "data" / "analysis" / "gaia_overlap"
OUT = HERE / "second_way"
TREES, SEEDS, LEAST, TOP = 1000, 5, 20, 100
DRAWN, SEED = 6000, 20261224          # the larger crowd: random stars drawn (each with up to 19 neighbours from its block), and its seed
G_CELLS, VISIT_CELLS = 5, 3          # MATCH: quantile cells of the crowd's median G and of its number of measurements


def read(paths):
    """{source_id: (times, G, G's error, BP, RP)} of each star in the parquet files, the measurements the search itself keeps: off BAD_DAYS,
    on MIN_CCDS detectors or more, and sound (gaia_curves.py). Without this the crowd's oddest were Gaia's bad single visits (24 Dec 2026)."""
    import pyarrow.parquet as pq

    from gaia_curves import BAD_DAYS, sound
    out = {}
    for f in paths:
        t = pq.read_table(f)
        ids = t["source_id"].to_numpy()
        cols = {c: t[c].to_numpy(zero_copy_only=False).astype(float) for c in ("g_obs_time", "g_mag", "g_n_obs", "g_flux_over_error", "bp_mag", "rp_mag")}
        day = cols["g_obs_time"]
        for i in np.unique(ids):
            k = (ids == i) & np.isfinite(day + cols["g_mag"] + cols["g_flux_over_error"]) & (cols["g_flux_over_error"] > 0) & ~((day >= BAD_DAYS[0]) & (day <= BAD_DAYS[1]))
            k = np.flatnonzero(k)
            k = k[sound(cols["g_mag"][k], cols["g_n_obs"][k], cols["g_flux_over_error"][k])] if len(k) else k
            k = k[np.argsort(cols["g_obs_time"][k])]
            k = k[np.r_[True, np.diff(cols["g_obs_time"][k]) > 0]] if len(k) else k
            if len(k) >= LEAST:
                out[int(i)] = (cols["g_obs_time"][k], cols["g_mag"][k], 1.0857 / cols["g_flux_over_error"][k], cols["bp_mag"][k], cols["rp_mag"][k])
    return out


def alone():
    """The source_ids of the northern stars the search itself would take: single in Gaia's images and not blended (gaia_fades.py's rule).
    A star Gaia sees two peaks in swings in its G as the scans cross the pair; with it in the crowd, the oddest were those (24 Dec 2026)."""
    import gaia_everyone as every
    every.northern()
    t = every.table("source")
    k = every.single(t) & np.array([x is not True for x in t["blended"].tolist()])
    return {int(i) for i in t["source_id"][k]}


def measures(curves):
    import light_curve as lc
    every = [lc.Amplitude(), lc.AndersonDarlingNormal(), lc.BeyondNStd(1.0), lc.BeyondNStd(2.0), lc.Cusum(), lc.Eta(), lc.EtaE(), lc.ExcessVariance(),
             lc.InterPercentileRange(0.02), lc.InterPercentileRange(0.1), lc.InterPercentileRange(0.25), lc.Kurtosis(), lc.LinearTrend(), lc.LinearFit(),
             lc.MagnitudePercentageRatio(0.4, 0.05), lc.MagnitudePercentageRatio(0.2, 0.1), lc.MaximumSlope(), lc.MedianAbsoluteDeviation(),
             lc.MedianBufferRangePercentage(0.1), lc.MedianBufferRangePercentage(0.2), lc.OtsuSplit(), lc.PercentAmplitude(),
             lc.PercentDifferenceMagnitudePercentile(0.05), lc.PercentDifferenceMagnitudePercentile(0.1), lc.ReducedChi2(), lc.Skew(),
             lc.StandardDeviation(), lc.StetsonK(),
             lc.Periodogram(peaks=2, resolution=10.0, max_freq_factor=2.0, nyquist="average", fast=True,
                            features=[lc.Amplitude(), lc.BeyondNStd(2.0), lc.StetsonK(), lc.Skew()])]
    ext = lc.Extractor(*every)
    ids = np.array(sorted(curves))
    x = ext.many([curves[i][:3] for i in ids], sorted=True, check=False, fill_value=np.nan, n_jobs=4)

    def colours(c):
        bp, rp = c[3][np.isfinite(c[3] + c[4])], c[4][np.isfinite(c[3] + c[4])]
        if len(bp) < 10:
            return [np.nan] * 3
        return [np.ptp(np.percentile(bp, [2, 98])), np.ptp(np.percentile(rp, [2, 98])), np.corrcoef(bp, rp)[0, 1]]
    x = np.hstack([x, np.array([colours(curves[i]) for i in ids])])
    extra = np.array([[np.median(curves[i][1]), len(curves[i][0])] for i in ids])
    return ids, x, list(ext.names) + ["bp_ipr02", "rp_ipr02", "bp_rp_corr"], extra


def odd(forests, x):
    """The forests' mean score, higher for odder (coniferest's is lower for odder)."""
    return -np.mean([f.score_samples(x) for f in forests], axis=0)


def the_crowd():
    """The crowd's curves, single unblended stars only, and the fades' (which are left out of the crowd)."""
    crowd = read(sorted(glob.glob(str(HERE / "inject" / "curves" / "*.parquet"))) + sorted(glob.glob(str(OUT / "crowd" / "curves" / "*.parquet"))))
    fades = read(sorted(glob.glob(str(HERE / "fades" / "curves" / "*.parquet"))))
    sound = alone()
    return {i: c for i, c in crowd.items() if i not in fades and i in sound}, fades


HOSTS, DEPTHS = 1000, (0.1, 0.3, 1.0)        # crowd stars given a made-up event, and its depths in G (mag)


def plant(seed=11):
    """The share of made-up events the second way would list: its matched rank at least that of the TOP-th colour-backed crowd star (the
    last on its list), and BP and RP bearing out two faint visits or more. The forest is fitted on the crowd as it is, as in main()."""
    import gaia_inject
    from coniferest.isoforest import IsolationForest
    crowd, _ = the_crowd()
    ci, cx, _, ce = measures(crowd)
    middle = np.nanmedian(cx, axis=0)
    cx = np.where(np.isfinite(cx), cx, middle)
    forests = [IsolationForest(n_trees=TREES, n_subsamples=256, random_seed=s, n_jobs=4).fit(cx) for s in range(SEEDS)]
    cs = odd(forests, cx)
    crank = matched(cs, ce, cs, ce)
    backed = np.array([backs(crowd[int(i)]) for i in ci])
    bar = float(np.sort(crank[backed])[::-1][TOP - 1])
    rng = np.random.default_rng(seed)
    hosts = rng.choice(ci, HOSTS, replace=False)
    out = {"hosts": HOSTS, "bar (matched rank)": round(bar, 4), "crowd stars over the bar and colour-backed": TOP, "found": {}}
    for name, (colour, shape) in gaia_inject.events(rng).items():
        for depth in DEPTHS:
            made = {}
            for h in hosts:
                tm, g, e, bp, rp = crowd[int(h)]
                f = shape(tm, tm.min(), tm.max()) * depth
                made[int(h)] = (tm, g + f * colour["g_fov"], e, bp + f * colour["bp"], rp + f * colour["rp"])
            mi, mx, _, me = measures(made)
            mrank = matched(odd(forests, np.where(np.isfinite(mx), mx, middle)), me, cs, ce)
            listed = [r >= bar and backs(made[int(i)]) for i, r in zip(mi, mrank)]
            out["found"].setdefault(name, {})[str(depth)] = {"listed": round(float(np.mean(listed)), 3), "over the bar": round(float(np.mean(mrank >= bar)), 3),
                                                             "median matched rank": round(float(np.median(mrank)), 3)}
            print(name, depth, out["found"][name][str(depth)], flush=True)
    (OUT / "plant.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def matched(score, extra, crowd_score, crowd_extra):
    """Each star's score as its rank among the crowd's stars in its cell of brightness and of measurements."""
    g_edges = np.quantile(crowd_extra[:, 0], np.linspace(0, 1, G_CELLS + 1)[1:-1])
    v_edges = np.quantile(crowd_extra[:, 1], np.linspace(0, 1, VISIT_CELLS + 1)[1:-1])

    def cell(e):
        return np.searchsorted(g_edges, e[:, 0]) * VISIT_CELLS + np.searchsorted(v_edges, e[:, 1])
    mine, theirs = cell(extra), cell(crowd_extra)
    out = np.empty(len(score))
    for c in np.unique(mine):
        ref = np.sort(crowd_score[theirs == c])
        out[mine == c] = np.searchsorted(ref, score[mine == c]) / max(len(ref), 1)
    return out


def known(rows):
    """Each row given its VSX entry and Gaia DR4's class of variable, if any: a star of a known kind is no new find."""
    from gaia_ground import ask
    from gaia_north import in_vsx
    ids = [r["source_id"] for r in rows]
    got = {r["source_id"]: r for r in ask("SELECT source_id, ra, dec, phot_variable_best_class FROM gaiadr4.gaia_source WHERE source_id IN (" + ",".join(ids) + ")")}
    listed = in_vsx([int(i) for i in ids], [float(got[i]["ra"]) for i in ids], [float(got[i]["dec"]) for i in ids])
    for r in rows:
        v = listed.get(int(r["source_id"]))
        r["VSX"] = f"{v[0]} ({v[1]})" if v else None
        r["Gaia's class"] = got[r["source_id"]]["phot_variable_best_class"] or None


def auc(pos, neg):
    if not len(pos) or not len(neg):
        return None
    allv = np.r_[pos, neg]
    rank = np.argsort(np.argsort(allv)) + 1
    return round(float((rank[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))), 3)


def main():
    from coniferest.isoforest import IsolationForest
    OUT.mkdir(parents=True, exist_ok=True)
    crowd = read(sorted(glob.glob(str(HERE / "inject" / "curves" / "*.parquet"))) + sorted(glob.glob(str(OUT / "crowd" / "curves" / "*.parquet"))))
    fades = read(sorted(glob.glob(str(HERE / "fades" / "curves" / "*.parquet"))))
    crowd = {i: c for i, c in crowd.items() if i not in fades}
    drawn = len(crowd)
    sound = alone()
    crowd = {i: c for i, c in crowd.items() if i in sound}
    ci, cx, names, ce = measures(crowd)
    fi, fx, _, fe = measures(fades)
    middle = np.nanmedian(cx, axis=0)
    cx, fx = (np.where(np.isfinite(x), x, middle) for x in (cx, fx))
    forests = [IsolationForest(n_trees=TREES, n_subsamples=256, random_seed=seed, n_jobs=4).fit(cx) for seed in range(SEEDS)]
    cs, fs = odd(forests, cx), odd(forests, fx)
    crank, frank = matched(cs, ce, cs, ce), matched(fs, fe, cs, ce)
    import pyarrow as pa
    import pyarrow.parquet as pq
    pq.write_table(pa.table({"source_id": np.r_[ci, fi], "from": ["crowd"] * len(ci) + ["fades"] * len(fi), "score": np.r_[cs, fs],
                             "matched rank": np.r_[crank, frank], "median G": np.r_[ce[:, 0], fe[:, 0]], "measurements": np.r_[ce[:, 1], fe[:, 1]],
                             **{n: np.r_[cx[:, k], fx[:, k]] for k, n in enumerate(names)}}), OUT / "features.parquet")
    grade = {int(s): v["level"] for s, v in json.loads((HERE / "fades" / "confidence.json").read_text(encoding="utf-8")).items()}
    by = {}
    for i, r in zip(fi, frank):
        by.setdefault(grade.get(int(i), "listed, not graded"), []).append(float(r))
    ne, rep = np.array(by.get("not explained", [])), np.array(by.get("repeating", []))
    backed = np.array([backs(crowd[int(i)]) for i in ci])     # BP and RP bear out at least two of its faint visits (backs)
    top = [k for k in np.argsort(-crank) if backed[k]][:TOP]
    out = {"crowd drawn": drawn, "crowd": len(ci), "crowd with faint visits both colours bear out (against its median or its first visits)": int(backed.sum()), "fades scored": len(fi), "measures": names,
           "fades by grade, median matched rank": {g: [len(v), round(float(np.median(v)), 3)] for g, v in sorted(by.items(), key=lambda a: -len(a[1]))},
           "not explained above repeating, matched (AUC)": auc(ne, rep),
           "not explained above the crowd, matched (share over 0.5)": round(float((ne > 0.5).mean()), 3) if len(ne) else None,
           "the crowd's oddest": [{"source_id": str(ci[k]), "matched rank": round(float(crank[k]), 4), "score": round(float(cs[k]), 4),
                                   "median G": round(float(ce[k, 0]), 2), "measurements": int(ce[k, 1]), "amplitude": round(float(cx[k, names.index("amplitude")]), 3)} for k in top]}
    known(out["the crowd's oddest"])
    oddest = out["the crowd's oddest"]
    out["the crowd's oddest, of no known kind"] = sum(not r["VSX"] and not r["Gaia's class"] for r in oddest)
    (OUT / "second_way.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k not in ("the crowd's oddest", "measures")}, indent=1))
    new = out["the crowd's oddest, of no known kind"]
    print(f"of the crowd's oddest {TOP}, {new} are of no known kind")
    for r in out["the crowd's oddest"][:25]:
        print(r)


PERIODS = 0.1, 1000.0                # days: the range a survey's curve is searched over
FEW = 30                             # a survey's measurements needed for a period


def survey(t, m):
    """(best period in days, its power, the swing from the 5th to the 95th percentile) of one survey's curve, or None if it has too few."""
    from astropy.timeseries import LombScargle
    k = np.isfinite(t + m)
    t, m = t[k], m[k]
    if len(t) < FEW:
        return None
    f = np.geomspace(1 / PERIODS[1], 1 / PERIODS[0], 200000)
    p = LombScargle(t, m).power(f)
    b = int(np.argmax(p))
    return {"period": round(float(1 / f[b]), 4), "power": round(float(p[b]), 3), "swing": round(float(np.percentile(m, 95) - np.percentile(m, 5)), 3), "measurements": len(t)}


EARLY = 0.25          # the share of a curve's first visits that stand for the star before a steady fade, at least 10 of them


def colours(curve, early=False):
    """gaia_guard.py's colour test on one curve: of the visits faint in G by 5 of its usual errors (0.02 mag at least), how many BP and RP
    both bear out (each by SIGNIFICANT of its own robust spread), and how many a colour goes against. Each band is judged against its
    median; with early, against the median and spread of the first EARLY of the visits, so that a steady fade, whose median lies halfway
    down it, is judged against the star before it."""
    from gaia_everyone import FLOOR
    from gaia_guard import SIGNIFICANT
    t, g, e, bp, rp = curve
    base = np.argsort(t)[:max(10, int(EARLY * len(t)))] if early else np.arange(len(t))
    faint = np.flatnonzero(g - np.nanmedian(g[base]) >= max(5 * max(float(np.median(e)), FLOOR), 0.02))
    verdict = {}
    for name, band in (("bp", bp), ("rp", rp)):
        off = band - np.nanmedian(band[base])
        least = max(SIGNIFICANT * max(1.4826 * np.nanmedian(np.abs(off[base] - np.nanmedian(off[base]))), FLOOR), 0.02)
        verdict[name] = np.where(~np.isfinite(off), "missing", np.where(off >= least, "support", np.where(off <= -least, "against", "consistent")))
    both = sum(verdict["bp"][i] == verdict["rp"][i] == "support" for i in faint)
    against = sum("against" in (verdict["bp"][i], verdict["rp"][i]) for i in faint)
    return {"faint visits": len(faint), "both colours support": int(both), "a colour against": int(against),
            "colours": "no faint visit" if not len(faint) else "supported" if both >= 2 else "against" if against > len(faint) / 2 else "inconclusive"}


def backs(curve):
    """BP and RP bear out at least two faint visits, judged against the star's median or against its first visits."""
    return colours(curve)["colours"] == "supported" or colours(curve, early=True)["colours"] == "supported"


def look():
    """The crowd's oddest of no known kind, each in ASAS-SN and ZTF and with Gaia's signs of a close double."""
    from gaia_eclipse import measurements
    from gaia_ground import ask
    from gaia_rare import ztf
    d = json.loads((OUT / "second_way.json").read_text(encoding="utf-8"))
    stars = [r for r in d["the crowd's oddest"] if not r["VSX"] and not r["Gaia's class"]]
    if not stars:
        (OUT / "look.json").write_text("{}\n", encoding="utf-8")
        print("the crowd's oddest are all of a known kind; nothing to look at")
        return
    src = {r["source_id"]: r for r in ask("SELECT source_id, ra, dec, ipd_frac_multi_peak, bp_rp FROM gaiadr4.gaia_source "
                                          "WHERE source_id IN (" + ",".join(r["source_id"] for r in stars) + ")")}
    curves = read(sorted(glob.glob(str(HERE / "inject" / "curves" / "*.parquet"))) + sorted(glob.glob(str(OUT / "crowd" / "curves" / "*.parquet"))))
    out = {}
    for r in stars:
        s = src[r["source_id"]]
        got = {"Gaia": {k: r[k] for k in ("median G", "measurements", "amplitude", "matched rank")},
               "colours": colours(curves[int(r["source_id"])]), "colours against its first visits": colours(curves[int(r["source_id"])], early=True),
               "double": {k: (round(float(s[k]), 3) if s[k] not in (None, "") else None) for k in ("ipd_frac_multi_peak", "bp_rp")}}
        for name, call in (("ASAS-SN", lambda: measurements(int(r["source_id"]))), ("ZTF", lambda: ztf(r["source_id"], at=(float(s["ra"]), float(s["dec"]))))):
            try:
                got[name] = survey(*call()[:2])
            except (Exception, SystemExit) as e:
                got[name] = {"not answered": f"{type(e).__name__} {e}"[:120]}
        out[r["source_id"]] = got
        print(r["source_id"], json.dumps(got), flush=True)
    (OUT / "look.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


HELD_SEED = 20261227
STEADY = 0.9           # Spearman of the held half's matched ranks, its own forest against the other half's, for the ranking to hold
SAME = 0.05            # a kind's listed share, held out, within this of plant.json's at 0.3 and 1.0 mag


def held(same_bar=False):
    """Held-out tests (S24), fixed before they were run. The crowd (as the_crowd gives it) split at random in two halves (HELD_SEED). Forests
    fitted on each half as in main(). (1) Stability: the second half's stars scored by the first half's forests and by their own, each as a
    matched rank against the half that fitted the forest; the Spearman of the two, and how many of the TOP colour-backed oddest each puts
    first are shared. (2) Planted, held out: plant()'s made-up events, the same kinds and DEPTHS and HOSTS hosts, put into stars of the second
    half and scored by the first half's forests only, listed by plant()'s rule with the bar from the first half; set against plant.json,
    where the hosts were in the crowd the forest was fitted on. The ranking holds out when the Spearman is at least STEADY and, at 0.3 and
    1.0 mag, each kind's listed share is within SAME of plant.json's.

    `held bar` (added after the first run, which failed on the planted shares, all higher held out; fixed before this run): the first run's
    bar was the TOP-th colour-backed star of a half crowd, so further down its list than plant.json's of the whole (matched rank 0.991
    against 0.9953), and more passed it. Here the bar is plant.json's own matched rank, so the two are set at the same depth of the list;
    the rest unchanged. That run's verdict is the planted part's, read beside the first's, which stands as fixed. Writes held_bar.json; the
    first run's record is kept as held_top100.json."""
    import gaia_inject
    from coniferest.isoforest import IsolationForest
    from scipy.stats import spearmanr
    crowd, _ = the_crowd()
    ci, cx, _, ce = measures(crowd)
    middle = np.nanmedian(cx, axis=0)
    cx = np.where(np.isfinite(cx), cx, middle)
    rng = np.random.default_rng(HELD_SEED)
    first = rng.random(len(ci)) < 0.5
    a, b = np.flatnonzero(first), np.flatnonzero(~first)

    def fit(k):
        return [IsolationForest(n_trees=TREES, n_subsamples=256, random_seed=s, n_jobs=4).fit(cx[k]) for s in range(SEEDS)]
    fa, fb = fit(a), fit(b)
    sa = odd(fa, cx[a])
    b_by_a = matched(odd(fa, cx[b]), ce[b], sa, ce[a])
    sb = odd(fb, cx[b])
    b_by_b = matched(sb, ce[b], sb, ce[b])
    rho = float(spearmanr(b_by_a, b_by_b)[0])
    backed_b = np.array([backs(crowd[int(i)]) for i in ci[b]])

    ta = [int(ci[b][k]) for k in np.argsort(-b_by_a) if backed_b[k]][:TOP]
    tb = [int(ci[b][k]) for k in np.argsort(-b_by_b) if backed_b[k]][:TOP]
    backed_a = np.array([backs(crowd[int(i)]) for i in ci[a]])
    ra = matched(sa, ce[a], sa, ce[a])
    bar = float(np.sort(ra[backed_a])[::-1][TOP - 1])
    before_all = json.loads((OUT / "plant.json").read_text(encoding="utf-8"))
    if same_bar:
        bar = float(before_all["bar (matched rank)"])
    out = {"crowd": len(ci), "halves": [len(a), len(b)], "Spearman, the held half by the other's forest and by its own": round(rho, 4),
           f"of the {TOP} colour-backed oddest of the held half, shared by both forests": len(set(ta) & set(tb)),
           "bar (matched rank, from the fitted half)": round(bar, 4), "found": {}}
    before = before_all["found"]
    hosts = rng.choice(ci[b], HOSTS, replace=False)
    worst = 0.0
    for name, (colour, shape) in gaia_inject.events(rng).items():
        for depth in DEPTHS:
            made = {}
            for h in hosts:
                tm, g, e, bp, rp = crowd[int(h)]
                f = shape(tm, tm.min(), tm.max()) * depth
                made[int(h)] = (tm, g + f * colour["g_fov"], e, bp + f * colour["bp"], rp + f * colour["rp"])
            mi, mx, _, me = measures(made)
            mrank = matched(odd(fa, np.where(np.isfinite(mx), mx, middle)), me, sa, ce[a])
            listed = float(np.mean([r >= bar and backs(made[int(i)]) for i, r in zip(mi, mrank)]))
            was = before.get(name, {}).get(str(depth), {}).get("listed")
            if was is not None and depth in (0.3, 1.0):
                worst = max(worst, abs(listed - was))
            out["found"].setdefault(name, {})[str(depth)] = {"listed, held out": round(listed, 3), "listed in plant.json": was}
            print(name, depth, out["found"][name][str(depth)], flush=True)
    out["largest difference at 0.3 and 1.0 mag"] = round(worst, 3)
    out["verdict"] = ("the ranking holds out" if rho >= STEADY and worst <= SAME else
                      "the ranking does not hold out: " + "; ".join(x for x in (f"Spearman {rho:.3f} under {STEADY}" if rho < STEADY else "",
                                                                                 f"a listed share {worst:.3f} from plant.json's" if worst > SAME else "") if x))
    (OUT / ("held_bar.json" if same_bar else "held.json")).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "found"}, indent=1))


COMPARE_SEED, COMPARE_DEPTHS = 20261228, (0.1, 0.3, 1.0)


def compare(seed=COMPARE_SEED):
    """S24's last part, fixed before it was run (27 December 2026): the share each pathway finds that the other does not. A measurement,
    with no criterion to pass. **The second way** lists a star as plant() does: its matched rank at least the bar (the TOP-th colour-backed
    crowd star's), and BP and RP bearing out two faint visits (backs). **The search's own rule** takes a star as gaia_inject.py judges a
    made-up event: gaia_fades.py's rule on the star's summary against its group, then a second measurement confirming the fade, not set
    aside as two levels, and both colours supporting it (gaia_inject.after, all three stages), on the measurements Gaia's summaries kept
    (gaia_inject.trusted); taken also, as a second column, where any of gaia_everyone.py's measures makes it odd. VSX, close doubles and
    Gaia's classes, which the search also sets aside, are not asked here: this compares the rules, not the lists.

    **Made-up events**: HOSTS stars drawn with COMPARE_SEED from the crowd's stars of both draws that neither pathway takes as they are and
    that have MEASURED measurements kept; gaia_inject.events (same seed), each at COMPARE_DEPTHS, the event's shape worked out once on
    both pathways' times together so both get the same event. For each kind and depth: the shares taken by both, by the search only, by the
    second way only, by neither, of all hosts and of those the event reached at half its depth or more.
    **Real stars**: the crowd and the stars of both draws that are in the search's list (fades/curves, single and unblended), scored by the
    same forest (fitted on the crowd only, as in main); the counts each pathway takes, both and each alone, and how many of each are in the
    search's list. Writes second_way/compare.json."""
    import gaia_everyone as every
    import gaia_inject
    from coniferest.isoforest import IsolationForest
    raw = read(sorted(glob.glob(str(HERE / "inject" / "curves" / "*.parquet"))) + sorted(glob.glob(str(OUT / "crowd" / "curves" / "*.parquet"))))
    listed_by_search = set(read(sorted(glob.glob(str(HERE / "fades" / "curves" / "*.parquet")))))
    sound = alone()
    crowd = {i: c for i, c in raw.items() if i not in listed_by_search and i in sound}
    theirs = {i: c for i, c in raw.items() if i in listed_by_search and i in sound}
    ci, cx, _, ce = measures(crowd)
    middle = np.nanmedian(cx, axis=0)
    cx = np.where(np.isfinite(cx), cx, middle)
    forests = [IsolationForest(n_trees=TREES, n_subsamples=256, random_seed=s, n_jobs=4).fit(cx) for s in range(SEEDS)]
    cs = odd(forests, cx)
    bar = float(np.sort(matched(cs, ce, cs, ce)[np.array([backs(crowd[int(i)]) for i in ci])])[::-1][TOP - 1])

    def second(curves):
        ids, x, _, e = measures(curves)
        rank = matched(odd(forests, np.where(np.isfinite(x), x, middle)), e, cs, ce)
        return {int(i): bool(r >= bar and backs(curves[int(i)])) for i, r in zip(ids, rank)}

    s, cell = gaia_inject.population()
    judge, mine = gaia_inject.Judge(s, cell), {}
    for folder in (HERE / "inject", OUT / "crowd"):
        gaia_inject.HERE = folder
        mine.update(gaia_inject.trusted(s))
    mine = {i: c for i, c in mine.items() if len(c["t"]) >= every.MEASURED}

    def search(curves):
        ids = sorted(curves)
        at = np.searchsorted(s["source_id"], ids)
        rows = [gaia_inject.summary(curves[i]) for i in ids]
        _, found, faded = judge.odd(rows, cell[at], judge.mad[at])
        held = [gaia_inject.after(curves[i], r["light_mad_mag_g_fov"])[2] for i, r in zip(ids, rows)]
        return {i: bool(f and h) for i, f, h in zip(ids, faded, held)}, {i: bool(f) for i, f in zip(ids, found)}

    def table(a, b, among):
        n = len(among)
        cells = {"both": sum(a[i] and b[i] for i in among), "the search only": sum(a[i] and not b[i] for i in among),
                 "the second way only": sum(b[i] and not a[i] for i in among), "neither": sum(not a[i] and not b[i] for i in among)}
        return {"stars": n, **{k: round(v / n, 4) for k, v in cells.items()}} if n else {"stars": 0}

    out = {"rule": "tools/gaia_second_way.py compare", "seed": seed, "bar (matched rank)": round(bar, 4)}
    # the real stars
    real = {**crowd, **theirs}
    sw = second(real)
    both_ways = sorted(i for i in sw if i in mine)
    taken, anyodd = search({i: mine[i] for i in both_ways})
    out["real stars"] = {"crowd and the search's listed stars of both draws, read both ways": len(both_ways),
                         "of them in the search's list": sum(i in listed_by_search for i in both_ways)}
    for name, a in (("the search's rule", taken), ("any of gaia_everyone's measures", anyodd)):
        out["real stars"][name] = {
            "taken": sum(a[i] for i in both_ways), "listed by the second way": sum(sw[i] for i in both_ways),
            "both": sum(a[i] and sw[i] for i in both_ways), "the search only": sum(a[i] and not sw[i] for i in both_ways),
            "the second way only": sum(sw[i] and not a[i] for i in both_ways),
            "taken, in the search's list": sum(a[i] and i in listed_by_search for i in both_ways),
            "listed by the second way, in the search's list": sum(sw[i] and i in listed_by_search for i in both_ways)}
    print(json.dumps(out["real stars"], indent=1), flush=True)
    # the made-up events
    ordinary = [i for i in both_ways if i in crowd and not taken[i] and not anyodd[i] and not sw[i]]
    rng = np.random.default_rng(seed)
    hosts = sorted(int(h) for h in rng.choice(ordinary, min(HOSTS, len(ordinary)), replace=False))
    out["hosts"], out["ordinary to choose from"], out["made up"] = len(hosts), len(ordinary), {}
    for name, (colour, shape) in gaia_inject.events(rng).items():
        for depth in COMPARE_DEPTHS:
            mine_made, theirs_made, reached = {}, {}, {}
            for h in hosts:
                tm, g, e, bp, rp = crowd[h]
                c = mine[h]
                both_t = np.r_[tm, c["t"]]
                part = shape(both_t, both_t.min(), both_t.max())
                p2, p1 = part[:len(tm)] * depth, part[len(tm):] * depth
                reached[h] = bool(part.max() >= 0.5)
                theirs_made[h] = (tm, g + p2 * colour["g_fov"], e, bp + p2 * colour["bp"], rp + p2 * colour["rp"])
                mine_made[h] = {"t": c["t"], **{b: c[b] + p1 * colour[b] for b in ("g_fov", "bp", "rp")}}
            b = second(theirs_made)
            a, a_any = search(mine_made)
            at_half = [h for h in hosts if reached[h]]
            out["made up"].setdefault(name, {})[str(depth)] = {
                "the search's rule": table(a, b, hosts), "the search's rule, reached at half depth": table(a, b, at_half),
                "any of gaia_everyone's measures": table(a_any, b, hosts)}
            print(name, depth, out["made up"][name][str(depth)]["the search's rule"], flush=True)
            (OUT / "compare.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    (OUT / "compare.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


def crowd():
    """gaia_inject.py's random draw, DRAWN stars with its seed, into second_way/crowd/curves."""
    import gaia_inject
    gaia_inject.HERE, gaia_inject.DRAWN = OUT / "crowd", DRAWN
    gaia_inject.sample(SEED)


if __name__ == "__main__":
    import sys
    {"crowd": crowd, "compare": compare, "look": look, "plant": plant, "held": held, "bar": lambda: held(same_bar=True)}.get(sys.argv[1] if sys.argv[1:] else "", main)()
