import json, sys
import numpy as np, pandas as pd
REPO, OUT = sys.argv[1], sys.argv[2]
F = f"{REPO}/data/analysis/gaia_overlap/fades"
bands = json.load(open(f"{F}/bands.json"))
s = pd.read_csv(f"{OUT}/scores.csv", index_col=0)
feat = pd.read_parquet(f"{OUT}/features.parquet")
s["amp"] = feat["amplitude"]; s["band"] = [bands.get(str(i), {}).get("verdict") for i in s.index]
g = s[s.level.notna()].copy()
g["ampbin"] = pd.qcut(g.amp, 4, labels=False)
def auc(a, b):
    r = pd.Series(np.concatenate([a, b])).rank().to_numpy()
    return (r[:len(a)].sum() - len(a) * (len(a) + 1) / 2) / (len(a) * len(b))
print("AUC NE vs repeating within amplitude quartiles (iforest, pine40):")
for q, d in g.groupby("ampbin"):
    ne = d[d.level == "not explained"]; rp = d[d.level == "repeating"]
    print(q, round(d.amp.min(), 3), round(d.amp.max(), 3), "NE", len(ne), "rep", len(rp),
          round(auc(ne.iforest.values, rp.iforest.values), 3), round(auc(ne.pine40.values, rp.pine40.values), 3))
# amplitude-residual IF score: rank of IF within amplitude quartile
g["if_resid"] = g.groupby("ampbin").iforest.rank(pct=True)
ne = g.level == "not explained"; rp = g.level == "repeating"
print("pooled within-quartile AUC (iforest):", round(auc(g.if_resid[ne].values, g.if_resid[rp].values), 3))
for col in ["iforest", "pine40", "aad40"]:
    t = g.sort_values(col, ascending=False).head(20)
    print(f"\nTop 20 graded by {col}: levels", t.level.value_counts().to_dict(), "bands", t.band.value_counts().to_dict())
    print(" ordinary-graded in top 20:", [(i, l, round(a, 3)) for i, l, a in zip(t.index, t.level, t.amp) if l != "not explained"])
    print(" NE in top 20:", [i for i, l in zip(t.index, t.level) if l == "not explained"])
u = s[s.level.isna()].sort_values("iforest", ascending=False).head(10)
print("\nUngraded (not among 529) top 10 by iforest:", list(u.index))
print("likely-artefact bands among all graded: rate", round((g.band == "likely artefact").mean(), 3),
      "; among iforest top 50:", round((g.sort_values('iforest', ascending=False).head(50).band == 'likely artefact').mean(), 3))
