"""A spent ASAS-SN allowance must stop the asking, never pass for a star ASAS-SN lacks."""
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


class Says:
    def __init__(self, text):
        self.text = text

    def star_lc(self, _):
        raise RuntimeError(self.text)


@unittest.skipUnless(READY, "needs astropy, scipy and pandas")
class Allowance(unittest.TestCase):
    def test_used_up_is_not_missing(self):
        import gaia_ground as ground
        with tempfile.TemporaryDirectory() as d, mock.patch.object(ground, "OUT", Path(d)):
            with self.assertRaises(ground.UsedUp):
                ground.nights(1, Says("429 daily_quota: Daily request or download allowance reached."))
            self.assertIsNone(ground.nights(1, Says("404 not_found: not matched to any V3 star")))


if __name__ == "__main__":
    unittest.main()
