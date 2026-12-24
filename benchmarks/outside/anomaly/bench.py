"""Benchmark light-curve features + coniferest forests on SignalSearchYoke's Gaia DR4 short-fade curves.
Usage: python -I bench.py REPO OUT"""
import glob, json, os, sys, time
import numpy as np, pandas as pd
import light_curve as lc
from coniferest.isoforest import IsolationForest
from coniferest.pineforest import PineForest
from coniferest.aadforest import AADForest
from coniferest.label import Label

REPO, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
F = os.path.join(REPO, "data/analysis/gaia_overlap/fades")
conf = json.load(open(f"{F}/confidence.json"))
bands = json.load(open(f"{F}/bands.json"))

t0 = time.time()
curves = {}
for f in sorted(glob.glob(f"{F}/curves/*.parquet")):
    d = pd.read_parquet(f).dropna(subset=["g_obs_time", "g_mag", "g_flux_over_error"])
    d = d[d.g_flux_over_error > 0].sort_values("g_obs_time").drop_duplicates("g_obs_time")
    if len(d) < 20:
        continue
    t = d.g_obs_time.to_numpy(np.float64); m = d.g_mag.to_numpy(np.float64)
    s = (1.0857 / d.g_flux_over_error.to_numpy(np.float64))
    b = d[["g_obs_time", "bp_mag", "rp_mag"]].dropna()
    curves[int(d.source_id.iloc[0])] = (t, m, s, b)
print("curves", len(curves), "read in", round(time.time() - t0, 1), "s")

feats = [
    lc.Amplitude(), lc.AndersonDarlingNormal(), lc.BeyondNStd(1.0), lc.BeyondNStd(2.0), lc.Cusum(), lc.Eta(), lc.EtaE(),
    lc.ExcessVariance(), lc.InterPercentileRange(0.02), lc.InterPercentileRange(0.1), lc.InterPercentileRange(0.25),
    lc.Kurtosis(), lc.LinearTrend(), lc.LinearFit(), lc.MagnitudePercentageRatio(0.4, 0.05), lc.MagnitudePercentageRatio(0.2, 0.1),
    lc.MaximumSlope(), lc.MedianAbsoluteDeviation(), lc.MedianBufferRangePercentage(0.1), lc.MedianBufferRangePercentage(0.2),
    lc.OtsuSplit(), lc.PercentAmplitude(), lc.PercentDifferenceMagnitudePercentile(0.05), lc.PercentDifferenceMagnitudePercentile(0.1),
    lc.ReducedChi2(), lc.Skew(), lc.StandardDeviation(), lc.StetsonK(), lc.Chi2Pvar() if hasattr(lc, "Chi2Pvar") else lc.Eta(),
    lc.Periodogram(peaks=2, resolution=10.0, max_freq_factor=2.0, nyquist="average", fast=True,
                   features=[lc.Amplitude(), lc.BeyondNStd(2.0), lc.StetsonK(), lc.Skew()]),
]
ext = lc.Extractor(*feats)
ids = np.array(sorted(curves))
t0 = time.time()
X = ext.many([curves[i][:3] for i in ids], sorted=True, check=False, fill_value=np.nan, n_jobs=4)
tf = time.time() - t0
names = list(ext.names)
print(names); print("features", X.shape, "in", round(tf, 2), "s")
# a few colour features (BP and RP amplitude ratios) by hand
extra = []
for i in ids:
    b = curves[i][3]
    if len(b) >= 10:
        bp = b.bp_mag.to_numpy(); rp = b.rp_mag.to_numpy()
        extra.append([np.ptp(np.percentile(bp, [2, 98])), np.ptp(np.percentile(rp, [2, 98])), np.corrcoef(bp, rp)[0, 1]])
    else:
        extra.append([np.nan] * 3)
X = np.hstack([X, np.array(extra)]); names += ["bp_ipr02", "rp_ipr02", "bp_rp_corr"]
# fill NaN with column median (isolation forest cannot take NaN)
med = np.nanmedian(X, axis=0); bad = ~np.isfinite(X); X[bad] = np.take(med, np.where(bad)[1])
feat = pd.DataFrame(X, index=ids, columns=names); feat.index.name = "source_id"
feat.to_parquet(f"{OUT}/features.parquet")

ORD = {"repeating", "eclipses in TESS", "orbit", "eclipses in TESS, period fitted with the fade", "eclipses in TESS, timed by Gaia's own",
       "a companion in Gaia's window"}
level = pd.Series({int(k): v.get("level") for k, v in conf.items()})
graded = np.array([i in level.index for i in ids])
lab = np.array([level.get(i) for i in ids], dtype=object)
ne = lab == "not explained"; rep = lab == "repeating"; ordin = np.array([l in ORD for l in lab])
print("graded", graded.sum(), "NE", ne.sum(), "repeating", rep.sum(), "ordinary", ordin.sum())

def auc(score, pos, neg):  # P(score_pos > score_neg); higher score = more anomalous
    a, b = score[pos], score[neg]
    r = pd.Series(np.concatenate([a, b])).rank().to_numpy()
    return (r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b))

def report(name, score, res):
    g = graded
    o = np.argsort(-score[g]); gl = lab[g][o]; gid = ids[g][o]
    base = ne[g].mean()
    res[name] = {"AUC NE vs repeating": round(auc(score, ne, rep), 3), "AUC NE vs ordinary": round(auc(score, ne, ordin), 3),
                 "NE share top20": float(np.mean(gl[:20] == "not explained")), "NE share top50": float(np.mean(gl[:50] == "not explained")),
                 "base NE share": round(float(base), 3),
                 "top20": [(int(i), l) for i, l in zip(gid[:20], gl[:20])]}
    print(name, {k: v for k, v in res[name].items() if k != "top20"})

res = {}
t0 = time.time()
scores = {}
for seed in range(5):
    f = IsolationForest(n_trees=1000, n_subsamples=256, random_seed=seed, n_jobs=4).fit(X)
    scores.setdefault("iforest", []).append(-f.score_samples(X))  # coniferest: lower = more anomalous
s_if = np.mean(scores["iforest"], axis=0)
print("iforest x5 in", round(time.time() - t0, 2), "s")
report("IsolationForest (coniferest, 1000 trees, mean of 5 seeds)", s_if, res)

# our own simple baselines from the same features
for col in ["amplitude", "skew", "magnitude_percentage_ratio_40_5", "beyond_2_std", "stetson_K", "otsu_lower_to_all_ratio", "period_0", "period_s_to_n_0"]:
    if col in feat:
        report(f"single feature: {col}", feat[col].to_numpy(), res)
        report(f"single feature: -{col}", -feat[col].to_numpy(), res)

# importance of features to the top-20 IF stars
f = IsolationForest(n_trees=1000, n_subsamples=256, random_seed=0, n_jobs=4).fit(X)
try:
    imp = f.feature_importance(X[np.argsort(-s_if)[:20]])
    res["IF feature importance top20"] = sorted(zip(names, np.round(np.asarray(imp).mean(axis=0) if np.ndim(imp) == 2 else np.round(imp, 4))), key=lambda x: -float(x[1]))[:12]
except Exception as e:
    res["IF feature importance top20"] = repr(e)

# active learning simulation: oracle = our grades. NE -> anomaly, ordinary -> regular, others -> unknown (still counts as shown)
def simulate(kind, budget=60, seed=0):
    known = {}
    found = []
    for step in range(budget):
        idx = np.array(sorted(known)); labs = np.array([known[i] for i in idx], dtype=int)
        if kind == "pine":
            m = PineForest(n_trees=300, n_spare_trees=1200, n_subsamples=256, random_seed=seed, n_jobs=4)
        else:
            m = AADForest(n_trees=300, n_subsamples=256, random_seed=seed, n_jobs=4, budget="auto", prior_influence=1.0)
        if len(idx) and np.any(labs != Label.UNKNOWN):
            k = labs != Label.UNKNOWN
            m.fit_known(X, X[idx[k]], labs[k])
        else:
            m.fit(X)
        sc = -m.score_samples(X)
        if len(idx): sc[idx] = -np.inf
        sc[~graded] = -np.inf  # only graded stars can be revealed
        j = int(np.argmax(sc))
        l = lab[j]
        known[j] = Label.ANOMALY if l == "not explained" else (Label.REGULAR if l in ORD else Label.UNKNOWN)
        found.append(l == "not explained")
    return np.cumsum(found)

t0 = time.time()
al = {}
for kind in ["pine", "aad"]:
    runs = [simulate(kind, 60, s) for s in range(3)]
    al[kind] = np.mean(runs, axis=0)
    print(kind, "NE found after 10/20/40/60 shown:", [round(float(al[kind][k - 1]), 1) for k in (10, 20, 40, 60)], round(time.time() - t0, 1), "s")
# static IF order over graded
o = np.argsort(-np.where(graded, s_if, -np.inf))[:60]
al["iforest static"] = np.cumsum(ne[o])
al["random expectation"] = np.arange(1, 61) * ne[graded].mean()
res["active learning, NE found after n shown"] = {k: {n: round(float(v[n - 1]), 1) for n in (10, 20, 40, 60)} for k, v in al.items()}
print(res["active learning, NE found after n shown"])

# final PineForest after 60 labels: which ordinary stars stay on top
known_ne = ids[ne][:0]
rng = np.random.default_rng(1)
lab_idx = rng.choice(np.flatnonzero(graded & (ne | ordin)), 40, replace=False)
labs = np.where(ne[lab_idx], Label.ANOMALY, Label.REGULAR).astype(int)
heldout = np.ones(len(ids), bool); heldout[lab_idx] = False
pf = PineForest(n_trees=300, n_spare_trees=1200, n_subsamples=256, random_seed=0, n_jobs=4).fit_known(X, X[lab_idx], labs)
s_pf = -pf.score_samples(X)
aad = AADForest(n_trees=300, n_subsamples=256, random_seed=0, n_jobs=4, prior_influence=1.0).fit_known(X, X[lab_idx], labs)
s_aad = -aad.score_samples(X)
g2 = graded & heldout
def heldauc(s):
    return round(auc(s, ne & heldout, rep & heldout), 3)
res["40 random labels, held-out AUC NE vs repeating"] = {"iforest": heldauc(s_if), "pineforest": heldauc(s_pf), "aadforest": heldauc(s_aad)}
print(res["40 random labels, held-out AUC NE vs repeating"])
report("PineForest after 40 random labels", s_pf, res)
report("AADForest after 40 random labels", s_aad, res)

def top(s, n=50):
    return set(ids[g2][np.argsort(-s[g2])[:n]])
res["top50 overlap (held-out graded)"] = {"IF&Pine": len(top(s_if) & top(s_pf)), "IF&AAD": len(top(s_if) & top(s_aad)), "Pine&AAD": len(top(s_pf) & top(s_aad))}
print(res["top50 overlap (held-out graded)"])
pd.DataFrame({"iforest": s_if, "pine40": s_pf, "aad40": s_aad, "level": lab}, index=ids).to_csv(f"{OUT}/scores.csv")
json.dump(res, open(f"{OUT}/results.json", "w"), indent=1, default=str)
print("done")

