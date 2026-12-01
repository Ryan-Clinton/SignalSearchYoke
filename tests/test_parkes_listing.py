"""tools/parkes_listing.py: what counts as a whole run in the listing."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import parkes_listing as pl  # noqa: E402


def look(i, kind, star="HIP1", freq=3009.0):
    return {"target": f"{star}_{kind}", "mjd": 57800 + i * 0.004, "center_freq": freq, "size": 1000,
            "url": f"http://h/dl/{star}_{i}_{kind}_fine.h5"}


class Runs(unittest.TestCase):
    def six(self, order="SRSRSR", **kw):
        return [look(i, k, **kw) for i, k in enumerate(order)]

    def test_a_whole_run(self):
        self.assertEqual([s for s, _ in pl.runs(self.six())], ["HIP1"])

    def test_twelve_looks_are_two_runs_not_four(self):
        self.assertEqual(len(pl.runs(self.six("SRSRSRSRSRSR"))), 2)

    def test_not_whole(self):
        for order in ("SRSRS", "RSRSRS", "SRRSSR"):
            self.assertEqual(pl.runs(self.six(order)), [], order)

    def test_not_one_setup_or_one_time(self):
        for change in ({"center_freq": 3094.0}, {"size": 900}, {"mjd": 57801.0}):
            looks = self.six()
            looks[5] = dict(looks[5], **change)
            self.assertEqual(pl.runs(looks), [], change)

    def test_two_stars_are_not_mixed(self):
        self.assertEqual(pl.runs(self.six("SRS") + [look(i + 3, k, "HIP2") for i, k in enumerate("RSR")]), [])


if __name__ == "__main__":
    unittest.main()
