"""Two surveys that each see a period are told from a period only one sees, and from one at the wrong phase."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
READY = all(importlib.util.find_spec(m) for m in ("astropy", "scipy", "pandas"))


@unittest.skipUnless(READY, "needs the ground-survey environment")
class Confidence(unittest.TestCase):
    def survey(self, seed, late=0.0, deep=0.2):
        r = np.random.default_rng(seed)
        t = np.sort(57000 + r.integers(0, 3000, 900) + r.uniform(0, 0.4, 900))
        away = np.abs((t - 57100.3 - late + 3.6175) % 7.235 - 3.6175)
        return t, deep * (away < 0.1) + r.normal(0, 0.015, 900)

    def test_levels(self):
        import gaia_fades_confidence as fc

        def said(**surveys):
            return fc.level(fc.weighed(surveys, 57100.3, 0.2, 7.235), False, False, False)
        self.assertEqual(said(a=self.survey(1), b=self.survey(2)), "repeating")
        self.assertEqual(said(a=self.survey(1)), "one survey")
        self.assertEqual(said(a=self.survey(1), b=self.survey(2, late=2.0)), "possible")       # the same period at another phase: the second survey sees it normal when it is due
        self.assertEqual(said(a=self.survey(1, deep=0), b=self.survey(2, deep=0)), "possible")
        self.assertEqual(fc.level(None, False, True, False), "orbit")

    def test_tess_explains_only_a_fade_in_an_eclipse_of_the_star_itself(self):
        import gaia_fades_confidence as fc
        timed = {"s": {"middle": 59000.0, "period": 10.0, "length": 0.4, "covariance": [[1e-8, 0], [0, 1e-10]], "eclipses": [{"depth": 0.1}, {"depth": 0.1}]}}
        mine = {"s": {"could be it": ["s"]}}
        fade = lambda *at, depth=0.1: {"mjd": list(at), "depth": depth}
        self.assertEqual(fc.tess_says("s", fade(58000.05, 58000.1), timed, mine)[0], "eclipses in TESS")
        self.assertEqual(fc.tess_says("s", fade(58003.0), timed, mine)[1]["why"], "an eclipsing pair, but Gaia's fade is not in one of its eclipses")
        self.assertEqual(fc.tess_says("s", fade(58000.0), timed, {"s": {"could be it": ["s", "t"]}})[0], "not explained")
        self.assertEqual(fc.tess_says("s", fade(58000.0), timed, {})[0], "not explained")
        self.assertIsNone(fc.tess_says("u", fade(58000.0), timed, {}))
        # an eclipse of 0.005 mag does not explain a fade of 0.6; a shallow one in a blend may explain a deeper fade, by the star's share
        shallow = {"s": {**timed["s"], "eclipses": [{"depth": 0.005}] * 2}}
        self.assertEqual(fc.tess_says("s", fade(58000.05, depth=0.6), shallow, mine)[1]["why"], "an eclipsing pair, but Gaia's fade is deeper than its eclipses can make it")
        self.assertEqual(fc.tess_says("s", fade(58000.05, depth=0.12), {"s": {**timed["s"], "eclipses": [{"depth": 0.03}] * 2}}, mine, own=0.3)[0], "eclipses in TESS")
        # a second faint time a day after the eclipse is not explained by it
        self.assertEqual(fc.tess_says("s", fade(58000.05, 58001.05), timed, mine)[0], "not explained")
        # a period found only with the fade among its eclipses is a joint fit
        self.assertEqual(fc.tess_says("s", fade(58000.05), {"s": {**timed["s"], "period found without the fade": False}}, mine)[0], "eclipses in TESS, period fitted with the fade")
        timed["s"]["other kind"] = {**timed["s"], "middle": 59004.8}
        self.assertEqual(fc.tess_says("s", fade(58004.85), timed, {"s": {"could be it": ["s"], "other kind": {"could be it": ["s"]}}})[0], "eclipses in TESS")
        self.assertEqual(fc.tess_says("s", fade(58004.85), timed, mine)[0], "not explained")      # its own pixels are needed

    def test_tess_lifts_a_weak_explanation_and_is_kept_beside_every_one(self):
        import gaia_fades_confidence as fc
        timed = {s: {"middle": 59000.0, "period": 10.0, "length": 0.4, "covariance": [[1e-8, 0], [0, 1e-10]], "eclipses": [{"depth": 0.1}] * 2} for s in "abd"}
        pixels = {"a": {"could be it": ["a"]}, "b": {"could be it": ["x"]}, "d": {"could be it": ["d"]}}
        periods = {s: {"fade": {"mjd": [58000.05], "depth": 0.1}} for s in "abc"} | {"d": {"fade": {"mjd": [58004.0], "depth": 0.1}}}
        out = {"a": {"by": "dips", "level": "possible"}, "b": {"by": "one fade", "level": "repeating"}, "d": {"by": "one fade", "level": "repeating"}}
        with mock.patch.object(fc, "HERE", Path(self.enterContext(tempfile.TemporaryDirectory()))) as here:
            for n, v in (("bands", {}), ("tess_times", timed), ("tess_pixels", pixels)):
                (here / f"{n}.json").write_text(json.dumps(v), encoding="utf-8")
            fc.whole(out, periods)
            kept = json.loads((here / "confidence.json").read_text(encoding="utf-8"))
        self.assertEqual((kept["a"]["level"], kept["a"]["level from the searches"]), ("eclipses in TESS", "possible"))
        self.assertEqual(kept["b"]["level"], "repeating")
        self.assertIn("why", kept["b"]["TESS"])
        self.assertEqual(kept["c"]["level"], "not explained")
        self.assertEqual(fc.searches_only(kept)["a"]["level"], "possible")
        # the star's own eclipses, securely its, leave the fade out: the search's grade is in conflict, and kept beside
        self.assertEqual((kept["d"]["level"], kept["d"]["level from the searches"]), ("conflicted", "repeating"))
        self.assertEqual(fc.searches_only(kept)["d"]["level"], "repeating")

    def test_a_conflict_looked_at_again_takes_that_level(self):
        import gaia_fades_confidence as fc
        timed = {s: {"middle": 59000.0, "period": 10.0, "length": 0.4, "covariance": [[1e-8, 0], [0, 1e-10]], "eclipses": [{"depth": 0.1}] * 2} for s in "de"}
        pixels = {s: {"could be it": [s]} for s in "de"}
        periods = {s: {"fade": {"mjd": [58004.0], "depth": 0.1}} for s in "de"}
        out = {s: {"by": "one fade", "level": "one survey"} for s in "de"}
        with mock.patch.object(fc, "HERE", Path(self.enterContext(tempfile.TemporaryDirectory()))) as here:
            for n, v in (("bands", {"e": {"verdict": "supported by all bands"}}), ("tess_times", timed), ("tess_pixels", pixels), ("conflicts", {"e": {"level": "not explained"}})):
                (here / f"{n}.json").write_text(json.dumps(v), encoding="utf-8")
            fc.whole(out, periods)
            kept = json.loads((here / "confidence.json").read_text(encoding="utf-8"))
        self.assertEqual(kept["d"]["level"], "conflicted")
        self.assertEqual((kept["e"]["level"], kept["e"]["looked at again"], kept["e"]["level from the searches"]), ("not explained", "not explained", "one survey"))
        self.assertEqual(kept["e"]["colours in Gaia"], "supported by all bands")

    def test_a_survey_that_sees_nothing_there_counts_against(self):
        import gaia_fades_confidence as fc
        sees = {"as good at random": 0.0, "errors": 20, "eclipses": [3, 9], "in the middle": 5, "normal there": 0}
        blank = {"as good at random": 0.9, "errors": 0, "eclipses": [], "in the middle": 100, "normal there": 100}
        self.assertEqual(fc.level({"surveys": {"a": sees, "b": sees}}, False, False, False), "repeating")
        self.assertEqual(fc.level({"surveys": {"a": sees, "b": sees, "c": blank}}, False, False, False), "possible")
        self.assertEqual(fc.evidence({"surveys": {"a": sees, "b": sees, "c": blank}}, False)["of them in two surveys"], 2)


    def test_an_orbit_is_ruled_out_only_if_every_period_it_allows_is(self):
        import gaia_fades_confidence as fc
        t = 57000 + np.arange(0, 3000, 0.07)
        normal = {"ZTF": (t, np.random.default_rng(1).normal(0, 0.005, len(t)))}
        self.assertEqual(fc.left_open(normal, 58000.0, 0.2, 100.0, 0.1), 0.0)
        seldom = {"ZTF": (t[::200], normal["ZTF"][1][::200])}
        self.assertGreater(fc.left_open(seldom, 58000.0, 0.2, 100.0, 0.1), 0.2)

if __name__ == "__main__":
    unittest.main()
