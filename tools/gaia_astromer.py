"""Astromer 2 on the graded stars' ZTF and ASAS-SN light, against plain light-curve measures of the same curves (S24, outside-tools.md).

    python tools/gaia_astromer.py      data/analysis/gaia_overlap/second_way/astromer.json

Astromer 2 (light-curve's `embed.Astromer2`, the "mean" weights from HuggingFace, run on the CPU) was tried before only on Gaia's sparse
visits, where it was weak (benchmarks/outside/anomaly/astromer.py). Here it reads the surveys' denser curves. Fixed before it was run:

- The stars: every graded star (fades/confidence.json) whose light is already held under gaia_overlap/ground (ZTF `ztf-ID.csv`, read by
  `gaia_rare.ztf`; ASAS-SN `ID.csv`, read by `gaia_triple_timing.asassn`); none is fetched. A survey's curve is used with LEAST measurements
  or more. Each survey is judged on its own.
- Two descriptions of each curve: Astromer 2's 256 numbers (200-measurement windows, each normalised, averaged), and FEATURES, light-curve's
  plain measures. For each: an isolation forest (coniferest, 1,000 trees, five seeds) fitted on the survey's curves, its score's AUC of
  not explained above repeating; and a supervised five-fold logistic fit of the same two classes (scikit-learn, standardised, C 0.3), its
  mean AUC. The unsupervised AUC asks whether the description sets the not explained apart unprompted; the supervised one whether it holds
  what tells them apart at all.
- Astromer 2 adds to the second way, on a survey, when both its AUCs exceed the plain measures' by GAIN or more. Otherwise it is set aside
  for this use, with its numbers. Half the not explained are the shallowest quarter of fades (outside-tools.md): a description can score
  well by finding the stars hardest to measure; the AUCs of the median-magnitude alone and the number of measurements alone are given
  beside them, as that yardstick.
"""
import json
import os
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FADES = ROOT / "data" / "analysis" / "gaia_overlap" / "fades"
GROUND = ROOT / "data" / "analysis" / "gaia_overlap" / "ground"
OUT = ROOT / "data" / "analysis" / "gaia_overlap" / "second_way" / "astromer.json"
LEAST = 100
GAIN = 0.05
TREES, SEEDS = 1000, 5


def auc(score, positive):
    from scipy.stats import rankdata
    pos, neg = score[positive], score[~positive]
    if not len(pos) or not len(neg):
        return None
    r = rankdata(np.r_[pos, neg])
    return round(float((r[:len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))), 3)


def features():
    import light_curve as lc
    return lc.Extractor(lc.Amplitude(), lc.StandardDeviation(), lc.Skew(), lc.Kurtosis(), lc.BeyondNStd(1), lc.BeyondNStd(2),
                        lc.StetsonK(), lc.InterPercentileRange(0.1), lc.InterPercentileRange(0.25), lc.LinearFit(), lc.EtaE(),
                        lc.ExcessVariance(), lc.MaximumSlope(), lc.MedianBufferRangePercentage(0.1), lc.ReducedChi2(),
                        lc.Periodogram(peaks=2, max_freq_factor=2.0))


def forest(x):
    from coniferest.isoforest import IsolationForest
    return np.mean([-IsolationForest(n_trees=TREES, random_seed=s, n_jobs=4).fit(x).score_samples(x) for s in range(SEEDS)], axis=0)


def supervised(x, y):
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold, cross_val_score
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    if min(y.sum(), (~y).sum()) < 5:
        return None
    cv = cross_val_score(make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, C=0.3)), x, y,
                         cv=StratifiedKFold(5, shuffle=True, random_state=20261227), scoring="roc_auc")
    return round(float(cv.mean()), 3)


def main():
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    from light_curve.embed import Astromer2

    from gaia_rare import ztf
    from gaia_triple_timing import asassn
    grades = json.loads((FADES / "confidence.json").read_text(encoding="utf-8"))
    place = {x["source_id"]: (x["ra"], x["dec"]) for x in json.loads((FADES / "list.json").read_text(encoding="utf-8"))["stars"]}
    model = Astromer2.from_hf("mean", ort_session_kwargs={"providers": ["CPUExecutionProvider"]})
    extract = features()
    surveys = {"ZTF": (lambda s: GROUND / f"ztf-{s}.csv", lambda s: ztf(s, at=place[s])),
               "ASAS-SN": (lambda s: GROUND / f"{s}.csv", lambda s: asassn(s, None))}
    out = {"rule": "tools/gaia_astromer.py", "least measurements": LEAST}
    for name, (path, read) in surveys.items():
        ids, emb, feat, level, mag, count = [], [], [], [], [], []
        for s, v in grades.items():
            if not path(s).exists() or s not in place:
                continue
            try:
                t, m, e = (np.asarray(c, float) for c in read(s)[:3])
            except (Exception, SystemExit):
                continue
            ok = np.isfinite(t + m + e) & (e > 0)
            t, m, e = t[ok], m[ok], e[ok]
            if len(t) < LEAST:
                continue
            order = np.argsort(t)
            t, m, e = t[order], m[order], e[order]
            keep = np.r_[True, np.diff(t) > 0]
            t, m, e = t[keep], m[keep], e[keep]
            if len(t) < LEAST:
                continue
            try:
                f = extract(t, m, e, sorted=True, check=False)
            except ValueError:
                continue
            ids.append(s)
            emb.append(np.asarray(model(t, m)).ravel())
            feat.append(f)
            level.append(v["level"])
            mag.append(float(np.median(m)))
            count.append(len(t))
        level = np.array(level, dtype=object)
        two = (level == "not explained") | (level == "repeating")
        y = level[two] == "not explained"
        E, F = np.array(emb), np.array(feat)
        F = np.where(np.isfinite(F), F, np.nanmedian(F, axis=0))
        got = {"stars": len(ids), "not explained": int((level == "not explained").sum()), "repeating": int((level == "repeating").sum())}
        if len(ids) >= 20 and y.sum() and (~y).sum():
            se, sf = forest(E), forest(F)
            got |= {"Astromer 2, forest AUC": auc(se[two], y), "plain measures, forest AUC": auc(sf[two], y),
                    "Astromer 2, supervised AUC": supervised(E[two], y), "plain measures, supervised AUC": supervised(F[two], y),
                    "yardstick: fewer measurements AUC": auc(-np.array(count, float)[two], y),
                    "yardstick: median offset AUC": auc(np.array(mag)[two], y)}
            a = [got["Astromer 2, forest AUC"], got["Astromer 2, supervised AUC"]]
            b = [got["plain measures, forest AUC"], got["plain measures, supervised AUC"]]
            adds = all(x is not None and z is not None and x - z >= GAIN for x, z in zip(a, b))
            got["verdict"] = "Astromer 2 adds to the plain measures" if adds else "Astromer 2 does not add to the plain measures here"
            order = np.argsort(-se)
            got["Astromer 2 forest's oddest 20, by level"] = {lv: int(sum(level[k] == lv for k in order[:20])) for lv in sorted(set(level[order[:20]]))}
        else:
            got["verdict"] = "too few stars to judge"
        out[name] = got
        print(name, json.dumps(got), flush=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
