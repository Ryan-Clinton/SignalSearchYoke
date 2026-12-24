import glob, sys, time, os
import numpy as np, pandas as pd
os.environ.setdefault("HF_HOME", sys.argv[2] + "/hf")
from light_curve.embed import Astromer2
from coniferest.isoforest import IsolationForest
from sklearn.neighbors import NearestNeighbors
REPO, OUT = sys.argv[1], sys.argv[2]
F = f"{REPO}/data/analysis/gaia_overlap/fades"
t0 = time.time()
model = Astromer2.from_hf("mean", ort_session_kwargs={"providers": ["CPUExecutionProvider"]})
print("loaded", round(time.time() - t0, 1), "s")
s = pd.read_csv(f"{OUT}/scores.csv", index_col=0)
emb = {}
t0 = time.time()
for f in sorted(glob.glob(f"{F}/curves/*.parquet")):
    d = pd.read_parquet(f, columns=["source_id", "g_obs_time", "g_mag"]).dropna().sort_values("g_obs_time").drop_duplicates("g_obs_time")
    i = int(d.source_id.iloc[0])
    if i not in s.index:
        continue
    emb[i] = np.asarray(model(d.g_obs_time.to_numpy(np.float64), d.g_mag.to_numpy(np.float64))).squeeze()
dt = time.time() - t0
ids = np.array(sorted(emb)); E = np.stack([emb[i] for i in ids])
print("embedded", E.shape, "in", round(dt, 1), "s")
pd.DataFrame(E, index=ids).to_parquet(f"{OUT}/astromer2.parquet")
lab = s.loc[ids, "level"].to_numpy(dtype=object)
ne = lab == "not explained"; rp = lab == "repeating"; graded = pd.notna(s.loc[ids, "level"]).to_numpy()
def auc(sc):
    a, b = sc[ne], sc[rp]
    r = pd.Series(np.concatenate([a, b])).rank().to_numpy()
    return round((r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b)), 3)
s_if = np.mean([-IsolationForest(n_trees=1000, random_seed=k, n_jobs=4).fit(E).score_samples(E) for k in range(5)], axis=0)
nn = NearestNeighbors(n_neighbors=11).fit(E); dist, _ = nn.kneighbors(E); s_knn = dist[:, 1:].mean(axis=1)
for name, sc in [("astromer2+iforest", s_if), ("astromer2 kNN distance", s_knn)]:
    o = np.argsort(-np.where(graded, sc, -np.inf))[:50]
    print(name, "AUC NE vs repeating", auc(sc), "NE share top20", np.mean(ne[o[:20]]), "top50", np.mean(ne[o]))
    print(" top10", list(ids[o[:10]]), list(lab[o[:10]]))
top_feat = set(s.loc[ids][graded].sort_values("iforest", ascending=False).head(50).index)
top_emb = set(ids[np.argsort(-np.where(graded, s_if, -np.inf))[:50]])
print("top50 overlap features-IF vs astromer2-IF:", len(top_feat & top_emb))
# label-aware: 5-fold logistic regression NE vs repeating on embeddings, vs on features
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
feat = pd.read_parquet(f"{OUT}/features.parquet").loc[ids]
m = ne | rp; y = ne[m]
for name, X in [("astromer2 embedding", E), ("light-curve features", feat.to_numpy()), ("amplitude only", feat[["amplitude"]].to_numpy())]:
    cv = cross_val_score(make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, C=0.3)), X[m], y, cv=5, scoring="roc_auc")
    print("supervised 5-fold AUC NE vs repeating,", name, round(cv.mean(), 3), "+-", round(cv.std(), 3))
