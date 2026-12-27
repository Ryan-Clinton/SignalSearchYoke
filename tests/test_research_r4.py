"""R4's research adapter (tools/research_adapter_r4.py) on a small synthetic block: the arrangements, the planting's
round trip through turned views, truth, verify and hit. The baseline's search is left to tools/r4_check_adapter.py on a
real block."""
import importlib.util
import json
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

import numpy as np

import synth  # noqa: F401  (paths and a throwaway data folder)

ROOT = Path(__file__).resolve().parent.parent


def _adapter():
    spec = importlib.util.spec_from_file_location("r4_adapter", ROOT / "tools" / "research_adapter_r4.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _block(where, name, n_t=19, n_f=4096):
    p = Path(where) / name
    p.mkdir(parents=True)
    rng = np.random.default_rng(1)
    for b in range(1, 14):
        np.save(p / f"beam{b:02d}.npy", (100 + rng.normal(0, 1, (n_t, n_f))).astype(np.float32))
    (p / "block.json").write_text(json.dumps({"name": name, "spectra": n_t, "fch1_mhz": 1400.0, "foff_mhz": -3.338e-6,
                                              "tsamp_s": 15.0, "tstart_mjd": 58300.0}), encoding="utf-8")
    return str(p)


class R4Adapter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.ad = _adapter()
        except ImportError as e:
            raise unittest.SkipTest(f"needs the project's modules: {e}") from None
        cls.tmp = tempfile.TemporaryDirectory()
        # four names whose hidden arrangements cover all four transforms
        names, seen = [], set()
        for k in range(200):
            n = f"blk-{k}"
            h = cls.ad.hidden(n)
            if h not in seen:
                seen.add(h)
                names.append(n)
            if len(seen) == 4:
                break
        cls.blocks = [_block(cls.tmp.name, n) for n in names]

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_the_controls_are_the_other_three_arrangements(self):
        for block in self.blocks:
            state = self.ad.load(block)
            got = {self.ad._arrangement(state, k) for k in [None] + self.ad.controls(state)}
            self.assertEqual(got, set(self.ad.TRANSFORMS))

    def test_views_carry_the_same_labels_in_every_arrangement(self):
        state = self.ad.load(self.blocks[0])
        plain = self.ad.arrays(state)
        views = [self.ad.view(state, plain, k) for k in [None] + self.ad.controls(state)]
        for v in views[1:]:
            self.assertEqual({k: v[k] for k in ("fch1", "foff", "tsamp", "tstart")},
                             {k: views[0][k] for k in ("fch1", "foff", "tsamp", "tstart")})
            self.assertEqual(v["beams"][1].shape, views[0]["beams"][1].shape)

    def test_a_planting_lands_where_the_true_view_shows_it(self):
        for block in self.blocks:
            state = self.ad.load(block)
            plain = [np.asarray(a) for a in self.ad.arrays(state)]
            copies = [a.copy() for a in plain]
            obj = self.ad.view(state, copies, None)
            obj["beams"][5][3, 1000] += 50.0
            after = self.ad.planted(obj)
            again = self.ad.view(state, after, None)
            self.assertAlmostEqual(float(again["beams"][5][3, 1000] - self.ad.view(state, plain, None)["beams"][5][3, 1000]),
                                   50.0, places=3)
            f = obj["fch1"] + 1000 * obj["foff"]
            items = self.ad.truth([{"beam": 5, "frequency_mhz": f}])
            self.assertIsNone(self.ad.verify(state, plain, after, items))
            elsewhere = self.ad.truth([{"beam": 5, "frequency_mhz": obj["fch1"] + 3000 * obj["foff"]}])
            self.assertIsNotNone(self.ad.verify(state, plain, after, elsewhere))

    def test_every_arrangement_reaches_a_detector_alike(self):
        import pickle
        for block in self.blocks:
            state = self.ad.load(block)
            plain = [np.asarray(a) for a in self.ad.arrays(state)]
            for a in plain:
                a.setflags(write=False)
            flags = set()
            for k in [None] + self.ad.controls(state):
                v = pickle.loads(pickle.dumps(self.ad.view(state, plain, k), protocol=pickle.HIGHEST_PROTOCOL))
                a = v["beams"][1]
                flags.add((a.flags.writeable, a.flags.c_contiguous, a.dtype.str))
            self.assertEqual(len(flags), 1, flags)

    def test_a_replaced_array_is_refused(self):
        state = self.ad.load(self.blocks[0])
        obj = self.ad.view(state, [a.copy() for a in self.ad.arrays(state)], None)
        obj["beams"][2] = np.zeros_like(obj["beams"][2])
        with self.assertRaises(ValueError):
            self.ad.planted(obj)

    def test_truth_and_hit(self):
        self.assertIsInstance(self.ad.truth([{"beam": 14, "frequency_mhz": 1400.0}]), str)
        self.assertIsInstance(self.ad.truth([{"beam": 3, "band": [1400.0, 1400.02]}]), str)
        item = self.ad.truth([{"beam": 3, "band": [1400.0, 1400.001]}])[0]
        self.assertTrue(self.ad.hit(item, {"beam": 3.0, "frequency_mhz": 1400.0005}))
        self.assertFalse(self.ad.hit(item, {"beam": 4.0, "frequency_mhz": 1400.0005}))
        self.assertFalse(self.ad.hit(item, {"frequency_mhz": 1400.0005}))
        self.assertFalse(self.ad.hit(item, {"beam": 3.0, "frequency_mhz": 1400.01}))


class R4Domain(unittest.TestCase):
    def test_no_development_block_is_of_a_held_out_day(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import r4_split
        spec = importlib.util.spec_from_file_location("r4_domain", ROOT / "tools" / "research_domain_r4.py")
        dom = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(dom)
        except ImportError as e:
            self.skipTest(f"needs the project's modules: {e}")
        self.assertEqual(dom.HELD_OUT_DAYS, r4_split.HELD_OUT_DAYS)
        listing = dom._listing()
        for cls in dom.CLASSES:
            for b in dom.blocks(cls):
                rec = next(r for r in listing if Path(b).name == r["name"])
                self.assertNotIn(rec["mjd"], r4_split.HELD_OUT_DAYS)
                self.assertFalse(dom.held_out(b))
        self.assertTrue(dom.held_out(str(ROOT / "data" / "multibeam_blocks" / "upper" / "not-a-block")))

    def test_only_whole_scans_are_listed(self):
        """A usable block of a short scan (fewer than 19 spectra) is not listed: the brief promises 19."""
        spec = importlib.util.spec_from_file_location("r4_domain", ROOT / "tools" / "research_domain_r4.py")
        dom = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(dom)
        except ImportError as e:
            self.skipTest(f"needs the project's modules: {e}")
        listing = [{"class": "lower", "name": n, "usable": True, "spectra": k, "mjd": 1} for n, k in (("a", 19), ("b", 3))]
        with mock.patch.object(dom, "_listing", lambda: listing), mock.patch.object(Path, "exists", lambda self: True):
            self.assertEqual([Path(b).name for b in dom.blocks("lower")], ["a"])


if __name__ == "__main__":
    unittest.main()
