"""The Parkes validation draw (tools/parkes_selection.py): its list leaves out the development star and Proxima
Centauri, is sorted and hashed the same way each time, and the draw keeps its conditions."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import parkes_selection as ps  # noqa: E402


def _rows(star, mjd, url):
    return (star, [{"mjd": mjd, "center_freq": 3094.0, "url": url}])


class Selection(unittest.TestCase):
    def test_list_leaves_out_development_and_proxima(self):
        found = [_rows("HIP2", 5.0, "b"), _rows("DEV", 1.0, "a"), _rows("GJ551", 2.0, "c"), _rows("HIP1", 3.0, "d")]
        runs = ps.eligible(found, "DEV")
        self.assertEqual([r["star"] for r in runs], ["HIP1", "HIP2"])
        self.assertEqual(ps.list_sha256(runs), ps.list_sha256(ps.eligible(list(reversed(found)), "DEV")))

    def test_draw_conditions(self):
        runs = [{"star": "A", "mjd": 0.0, "looks": ["a"]}, {"star": "A", "mjd": 100.0, "looks": ["b"]},
                {"star": "B", "mjd": 10.0, "looks": ["c"]}, {"star": "C", "mjd": 200.0, "looks": ["d"]},
                {"star": "D", "mjd": 300.0, "looks": ["e"]}]
        for seed in range(20):
            chosen, passed = ps.draw(runs, seed=seed, blocks=lambda u: (60 if u == "e" else 239, None),
                                     say=lambda *a, **k: None)
            self.assertEqual(len(chosen), 2)
            self.assertNotEqual(chosen[0]["star"], chosen[1]["star"])
            self.assertGreater(abs(chosen[0]["mjd"] - chosen[1]["mjd"]), ps.MIN_DAYS)
            self.assertNotIn("D", [c["star"] for c in chosen])
            again = ps.draw(runs, seed=seed, blocks=lambda u: (60 if u == "e" else 239, None),
                            say=lambda *a, **k: None)
            self.assertEqual((chosen, passed), again)

    def test_unreadable_header_passed_over(self):
        runs = [{"star": "A", "mjd": 0.0, "looks": ["a"]}, {"star": "B", "mjd": 100.0, "looks": ["b"]},
                {"star": "C", "mjd": 200.0, "looks": ["c"]}]
        chosen, passed = ps.draw(runs, seed=1, blocks=lambda u: (None, "refused") if u == "a" else (239, None),
                                 say=lambda *a, **k: None)
        self.assertEqual(sorted(c["star"] for c in chosen), ["B", "C"])
        self.assertIn({"index": 0, "star": "A", "why": "refused"}, passed)


if __name__ == "__main__":
    unittest.main()
