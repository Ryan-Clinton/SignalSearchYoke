"""The triage order on made-up stars: labels from grades, matched cells, and a held-out check that finds dipping stars told apart."""
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("light_curve", "coniferest", "pyarrow"))


def star(rng, dip, n=80):
    t = np.sort(rng.uniform(1700, 2700, n))
    g = 13 + rng.normal(0, 0.005, n)
    if dip:
        g[np.argsort(rng.random(n))[:3]] += 0.15
    e = np.full(n, 0.005)
    return t, g, e, g + 0.4 + rng.normal(0, 0.005, n), g - 0.5 + rng.normal(0, 0.005, n)


class Pieces(unittest.TestCase):
    def test_labels_and_matched_auc(self):
        import gaia_triage as t
        self.assertEqual(list(t.labels_of(["not explained", "repeating", "possible", None, "orbit"])), [-1, 1, 0, 0, 1])
        score, y, cell = np.array([3.0, 1.0, 2.0, 0.0]), np.array([-1, 1, -1, 1]), np.array([0, 0, 1, 2])
        self.assertEqual(t.matched_auc(score, y, cell), (1.0, 1))        # only the pair in cell 0 is compared
        self.assertEqual(t.auc([2, 3], [1, 2]), 0.875)
        self.assertEqual(len(np.unique(t.cells(np.c_[np.arange(9.0), np.arange(9.0)[::-1]]))), 3)


@unittest.skipUnless(READY, "needs requirements-stellar.txt")
class HeldOut(unittest.TestCase):
    def test_dipping_stars_rank_above_plain_ones_held_out(self):
        import gaia_triage as t
        rng = np.random.default_rng(3)
        kinds = [1] * 20 + [0] * 40 + [None] * 20
        curves = {i + 1: star(rng, k == 1 or (k is None and i % 2)) for i, k in enumerate(kinds)}
        ids, x, names, extra = t.features(curves)
        x = t.fill(x, np.nanmedian(x, axis=0))
        grade = {1: "not explained", 0: "repeating", None: "possible"}
        y = t.labels_of([grade[kinds[int(i) - 1]] for i in ids])
        h = t.heldout(x, y, np.zeros(len(y), int), x[:, names.index("amplitude")], folds=3, seeds=2, trees=50, spare=100)
        self.assertEqual((h["not explained"], h["explained"]), (20, 40))
        self.assertGreater(h["PineForest, held out"]["AUC"], 0.8)
        self.assertEqual(h["PineForest, held out"]["matched pairs"], 800)


if __name__ == "__main__":
    unittest.main()
