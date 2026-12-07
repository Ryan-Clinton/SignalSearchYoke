"""The comb measure (tools/comb_measure.py) on synthetic offsets: an exact comb is found with its spacing, random
hits give a small set. Offline, in seconds."""
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))

import comb_measure as cm  # noqa: E402


class CombMeasure(unittest.TestCase):
    def test_exact_comb_found_with_its_spacing(self):
        spacing = 100 / 2.7939677238464355      # 100 Hz in channels: not a whole number of channels
        comb = np.round(np.arange(-12, 21) * spacing)
        comb = comb[comb != 0]
        rng = np.random.default_rng(1)
        noise = np.round(rng.uniform(-5000, 5000, 40))
        size, got = cm.largest_set(np.concatenate([comb, noise]))
        self.assertGreaterEqual(size, 33)
        self.assertAlmostEqual(got, spacing, delta=0.2)

    def test_random_hits_give_a_small_set(self):
        rng = np.random.default_rng(2)
        sizes = cm.chance(300, 179000, rng, draws=20)
        self.assertLessEqual(int(np.max(sizes)), 4)

    def test_no_neighbours(self):
        self.assertEqual(cm.largest_set([]), (1, None))
        self.assertEqual(cm.largest_set([1.0, -2.0]), (1, None))   # closer than the least spacing

    def test_anchor_inside_the_comb_counts_both_sides(self):
        size, got = cm.largest_set([-20, -10, 10, 20, 30])
        self.assertEqual((size, got), (6, 10.0))


if __name__ == "__main__":
    unittest.main()
