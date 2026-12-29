"""An order to look at stars in, learned from the grades already given (a triage for review, not a selector).

    python tools/gaia_triage.py check                the held-out check only, printed
    python tools/gaia_triage.py order IDFILE OUT     the stars of IDFILE in order, with the held-out check, written to OUT
    python tools/gaia_triage.py                      the 81 stars of S19 (.jobs/s19_81.txt), written to fades/triage_s19.json
    python tools/gaia_triage.py beside               the held-out order set beside Gaia DR4's map of behaviour: fades/triage_beside_map.json

benchmarks/outside/anomaly.md found that a PineForest (coniferest 0.2.5), fitted on light-curve measures and given the grades already made,
put not-explained stars first more often than a plain isolation forest did, and recommended it as an order to look at stars in, never as
a rule that chooses them. This is that order. A star's place in it says nothing of what it is; every star still goes through the checks.

The measures are those of gaia_second_way.py (about 47 from light-curve 0.14.0 on Gaia's G curve, and three of its colours), read the same
way from the same kept measurements. The stars graded in fades/confidence.json are the labels: "not explained" is an anomaly, a star
explained as repeating, eclipsing in TESS, on an orbit or with a companion is regular, and the rest ("possible", "one survey") are left
unlabelled. The forest (TREES kept of TREES + SPARE grown, the trees that best isolate the anomalies and worst the regular stars) is grown
on the 892 stars of fades/curves and on the stars to be ordered, and its score is the mean over SEEDS seeds.

Before the order is trusted it is checked on stars it was not told about: the graded stars are split into FOLDS, the forest is given the
labels of all folds but one, and the AUC of not explained against explained is read on the one left out, for the PineForest and for a
plain isolation forest of the same trees. A score from a forest finds first the stars hardest to measure, and the not explained are mostly
the shallowest (anomaly.md), so the AUC is also given within matched cells of median G, depth and number of measurements: only pairs of a
not-explained and an explained star in the same cell are compared. Near 0.5 there, the order is only an order by how hard a star is to
measure. Amplitude alone, smallest first, is given beside them as the plainest rule to beat.
"""
import glob
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
FADES = ROOT / "data" / "analysis" / "gaia_overlap" / "fades"
S19 = ROOT / ".jobs" / "s19_81.txt"
TARGET_FOLDERS = ("guard_lowered_shallower", "guard_shallower",                     # where S19's curves and lists are
                  "guard_lowered_shallowest", "guard_shallowest")
TREES, SPARE, SEEDS, FOLDS = 300, 1200, 5, 5
CELLS = 3                       # quantile cells of each of median G, depth and measurements in the matched AUC
ANOMALY = {"not explained"}
REGULAR = {"repeating", "eclipses in TESS", "eclipses in TESS, period fitted with the fade", "eclipses in TESS, timed by Gaia's own",
           "orbit", "a companion in Gaia's window"}


def labels_of(levels):
    """coniferest's labels from grades: -1 anomaly (not explained), 1 regular (explained), 0 unlabelled."""
    return np.array([-1 if v in ANOMALY else 1 if v in REGULAR else 0 for v in levels], int)


def features(curves):
    """(source_ids, measures with gaps filled later, names, [median G, measurements]) from gaia_second_way.measures."""
    from gaia_second_way import measures
    return measures(curves)


def fill(x, middle):
    return np.where(np.isfinite(x), x, middle)


def grow(x, known, labels, seeds=SEEDS, trees=TREES, spare=SPARE):
    """PineForests, one per seed, grown on x and filtered by the labelled rows `known` (indices into x)."""
    from coniferest.pineforest import PineForest
    return [PineForest(n_trees=trees, n_spare_trees=spare, random_seed=s, n_jobs=4).fit_known(x, x[known], labels)
            for s in range(seeds)]


def plain(x, seeds=SEEDS, trees=TREES):
    from coniferest.isoforest import IsolationForest
    return [IsolationForest(n_trees=trees, n_subsamples=256, random_seed=s, n_jobs=4).fit(x) for s in range(seeds)]


def odd(forests, x):
    """The forests' mean score, higher for odder (coniferest's is lower for odder)."""
    return -np.mean([f.score_samples(x) for f in forests], axis=0)


def auc(pos, neg):
    """The share of (pos, neg) pairs in which pos scores higher, ties counting half."""
    if not len(pos) or not len(neg):
        return None
    d = np.asarray(pos)[:, None] - np.asarray(neg)[None, :]
    return float((d > 0).mean() + 0.5 * (d == 0).mean())


def matched_auc(score, y, cell):
    """AUC over the pairs of an anomaly and a regular star in the same cell only; and how many pairs that was."""
    hits, pairs = 0.0, 0
    for c in np.unique(cell):
        a, r = score[(cell == c) & (y == -1)], score[(cell == c) & (y == 1)]
        if len(a) and len(r):
            d = a[:, None] - r[None, :]
            hits += float((d > 0).sum() + 0.5 * (d == 0).sum())
            pairs += d.size
    return (hits / pairs if pairs else None), pairs


def cells(extra, cuts=CELLS):
    """Each star's cell: quantile thirds (by default) of each column of extra, combined."""
    out = np.zeros(len(extra), int)
    for k in range(extra.shape[1]):
        edges = np.quantile(extra[:, k], np.linspace(0, 1, cuts + 1)[1:-1])
        out = out * cuts + np.searchsorted(edges, extra[:, k])
    return out


def heldout(x, y, cell, amplitude, folds=FOLDS, seeds=SEEDS, trees=TREES, spare=SPARE, split_seed=0, keep=False):
    """The held-out check. x holds every star the trees grow on; y their labels (0 unlabelled); cell the matched cell of each; amplitude
    each star's amplitude. Each labelled star is scored once, by forests told the labels of the other folds only."""
    labelled = np.flatnonzero(y != 0)
    rng = np.random.default_rng(split_seed)
    fold = np.empty(len(labelled), int)
    for lab in (-1, 1):                                     # stratified: each fold has its share of anomalies
        k = np.flatnonzero(y[labelled] == lab)
        fold[rng.permutation(k)] = np.arange(len(k)) % folds
    pine = np.empty(len(labelled))
    per_fold = []
    for f in range(folds):
        train, test = labelled[fold != f], labelled[fold == f]
        s = odd(grow(x, train, y[train], seeds, trees, spare), x[test])
        pine[fold == f] = s
        per_fold.append(auc(s[y[test] == -1], s[y[test] == 1]))
    iso = odd(plain(x, seeds, trees), x[labelled])
    small = -amplitude[labelled]
    yl, cl = y[labelled], cell[labelled]

    def both(s):
        m, pairs = matched_auc(s, yl, cl)
        return {"AUC": round(auc(s[yl == -1], s[yl == 1]), 3), "matched AUC": None if m is None else round(m, 3), "matched pairs": pairs}
    return {"labelled": int(len(labelled)), "not explained": int((yl == -1).sum()), "explained": int((yl == 1).sum()),
            "folds": folds, "seeds": seeds,
            "PineForest, held out": {**both(pine), "AUC by fold": [round(a, 3) for a in per_fold if a is not None]},
            "isolation forest (labels unused)": both(iso),
            "amplitude, smallest first": both(small), **({"_scores": (labelled, pine)} if keep else {})}


def read_list(path):
    return {int(s["source_id"]): s for s in json.loads(Path(path).read_text(encoding="utf-8"))["stars"]}


def training():
    """The 892 stars of fades/curves: (curves, labels by source_id, depth by source_id)."""
    from gaia_second_way import read
    curves = read(sorted(glob.glob(str(FADES / "curves" / "*.parquet"))))
    grade = {int(s): v["level"] for s, v in json.loads((FADES / "confidence.json").read_text(encoding="utf-8")).items()}
    depth = {i: float(s["depth"]) for i, s in read_list(FADES / "list.json").items()}
    return curves, grade, depth


def targets(ids):
    """The curves of the stars asked for, from the guard folders' curves (the first folder that has a star wins), and where each was."""
    from gaia_second_way import read
    curves, where, depth = {}, {}, {}
    for name in TARGET_FOLDERS:
        folder = FADES / name
        want = [folder / "curves" / f"{i}.parquet" for i in ids if i not in curves]
        got = read([str(p) for p in want if p.exists()])
        listed = read_list(folder / "list.json")
        for i, c in got.items():
            curves[i], where[i] = c, name
            depth[i] = float(listed[i]["depth"]) if i in listed else float("nan")
    return curves, where, depth


def versions():
    import coniferest
    import light_curve
    return {"light-curve": light_curve.__version__, "coniferest": coniferest.__version__, "numpy": np.__version__}


def check():
    curves, grade, depth = training()
    ids, x, names, extra = features(curves)
    x = fill(x, np.nanmedian(x, axis=0))
    y = labels_of([grade.get(int(i)) for i in ids])
    cell = cells(np.c_[extra[:, 0], [depth.get(int(i), np.nan) for i in ids], extra[:, 1]])
    out = {"versions": versions(), "settings": {"trees": TREES, "spare trees": SPARE, "seeds": SEEDS, "cells per measure": CELLS},
           "held out": heldout(x, y, cell, x[:, names.index("amplitude")])}
    print(json.dumps(out, indent=1))
    return out


def order(idfile, out_path):
    want = [int(w.split(":")[0]) for w in Path(idfile).read_text(encoding="utf-8").split()]
    curves, grade, depth = training()
    tc, where, tdepth = targets(want)
    missing = [i for i in want if i not in tc]
    both = {**{i: c for i, c in curves.items() if i not in tc}, **tc}
    ids, x, names, extra = features(both)
    x = fill(x, np.nanmedian(x, axis=0))
    y = labels_of([grade.get(int(i)) if int(i) not in tc else None for i in ids])
    is_target = np.array([int(i) in tc for i in ids])
    known = np.flatnonzero(y != 0)
    forests = grow(x, known, y[known])
    score = odd(forests, x)
    sig = np.mean([f.feature_signature(x[is_target]) for f in forests], axis=0)    # lower: the measure shortens the star's paths most
    rows = []
    for k, s in zip(np.flatnonzero(is_target), sig):
        i = int(ids[k])
        rows.append({"source_id": str(i), "score": round(float(score[k]), 4), "from": where[i],
                     "median G": round(float(extra[k, 0]), 2), "measurements": int(extra[k, 1]), "depth": round(tdepth[i], 4),
                     "amplitude": round(float(x[k, names.index("amplitude")]), 4),
                     "most telling measures": [names[j] for j in np.argsort(s)[:3]]})
    rows.sort(key=lambda r: -r["score"])
    for n, r in enumerate(rows, 1):
        r["rank"] = n
    # the held-out check, on the training stars alone, so the figures are the same whatever is ordered
    tr = ~is_target
    cell = cells(np.c_[extra[tr, 0], [depth.get(int(i), np.nan) for i in ids[tr]], extra[tr, 1]])
    check_out = heldout(x[tr], y[tr], cell, x[tr, names.index("amplitude")])
    out = {"what": "an order to look at stars in, from a PineForest told the grades of fades/confidence.json; not a selection",
           "versions": versions(), "settings": {"trees": TREES, "spare trees": SPARE, "seeds": SEEDS, "cells per measure": CELLS,
                                                "trees grown on": f"{int(tr.sum())} stars of fades/curves and the {len(rows)} ordered",
                                                "labelled": {"anomaly": int((y == -1).sum()), "regular": int((y == 1).sum())}},
           "held out": check_out, "asked": len(want), "ordered": len(rows), "no curve": [str(i) for i in missing], "stars": rows}
    Path(out_path).write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "stars"}, indent=1))
    for r in rows[:15]:
        print(r["rank"], r["source_id"], r["score"], r["median G"], r["depth"], r["most telling measures"])
    return out


def beside():
    """PineForest's held-out order set beside Gaia DR4's map of behaviour (S26). Fixed before it was run: the graded stars that are also in
    the map (unsupervised/map.json, each with the share of the map's random sample less alone than it, within its model), split by model.
    For each: the AUC of not explained against explained, plain and within the same matched cells of median G, depth and measurements, for
    the map's share and for PineForest's held-out score of the same stars; and Spearman's rank correlation between the two scores. The map
    is not told the grades and sees light folded at its period, with spectra; PineForest sees Gaia's G curve, told the grades of the other
    folds. Two orders that agree are no independent check of each other; an order that ranks not explained first within matched cells only
    as often as chance (0.5) is an order by something else."""
    from scipy.stats import spearmanr
    curves, grade, depth = training()
    ids, x, names, extra = features(curves)
    x = fill(x, np.nanmedian(x, axis=0))
    y = labels_of([grade.get(int(i)) for i in ids])
    cell = cells(np.c_[extra[:, 0], [depth.get(int(i), np.nan) for i in ids], extra[:, 1]])
    got = heldout(x, y, cell, x[:, names.index("amplitude")], keep=True)
    labelled, pine = got.pop("_scores")
    stars = json.loads((ROOT / "data" / "analysis" / "gaia_overlap" / "unsupervised" / "map.json").read_text(encoding="utf-8"))["stars"]
    out = {"held out, all graded": got, "models": {}}
    for model in ("VADE_BRIGHT", "VADE_FAINT"):
        k = np.array([n for n, j in enumerate(labelled) if stars.get(str(int(ids[j])), {}).get("model") == model], int)
        if not len(k):
            continue
        j = labelled[k]
        mapped = np.array([stars[str(int(ids[i]))]["share of the sample less alone"] for i in j], float)
        p, yl, cl = pine[k], y[j], cell[j]

        def both(sc):
            m, pairs = matched_auc(sc, yl, cl)
            a = auc(sc[yl == -1], sc[yl == 1])
            return {"AUC": None if a is None else round(a, 3), "matched AUC": None if m is None else round(m, 3), "matched pairs": pairs}
        rho, pv = spearmanr(p, mapped)
        out["models"][model] = {"graded stars in the map": int(len(k)), "not explained": int((yl == -1).sum()), "explained": int((yl == 1).sum()),
                                "map, share less alone": both(mapped), "PineForest, held out": both(p),
                                "Spearman between them": {"rho": round(float(rho), 3), "p": float(pv)}}
    print(json.dumps(out["models"], indent=1))
    (FADES / "triage_beside_map.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["check"]:
        check()
    elif a[:1] == ["beside"]:
        beside()
    elif a[:1] == ["order"] and len(a) == 3:
        order(a[1], a[2])
    elif not a:
        order(S19, FADES / "triage_s19.json")
    else:
        sys.exit(__doc__)
