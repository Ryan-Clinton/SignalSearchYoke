"""tools/turbo_windows.py, what runs without turboSETI: a record of other code
or another block is refused, and every first ON look hit a signal's event
could start from is followed."""
import synth  # noqa: F401  (first: the tests' own data folder)

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import turbo_windows as tw
import yoke

T = 18.253611008


def cad():
    return [{"s": {"foff": -2.7939677238464355e-06, "tsamp": T, "tstart": 60000 + j * 350 / 86400},
             "spectra": np.zeros((16, 4))} for j in range(6)]


def hit(hz, drift, snr=40.0):
    return {"freq_mhz": 2000.0 + hz / 1e6, "drift_hz_s": drift, "snr": snr, "top_hit_num": 1}


class Records(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="ssy-windows-"))
        self.want = {"A_001.json": ("A", 1), "A_002.json": ("A", 2)}
        for n, (t, b) in self.want.items():
            self.put(n, t, b)

    def put(self, name, target, b, code=None):
        (self.folder / name).write_text(json.dumps({"target": target, "block": b, "rows": [{}] * 110,
                                                    "code": code or tw.fingerprint()}), encoding="utf-8")

    def refused(self, part):
        with self.assertRaises(yoke.Refusal) as e:
            tw.read_blocks(self.want, self.folder)
        self.assertIn(part, str(e.exception))

    def test_the_wanted_blocks_pass(self):
        self.assertEqual([r["block"] for r in tw.read_blocks(self.want, self.folder)], [1, 2])

    def test_other_code(self):
        self.put("A_002.json", "A", 2, code="0" * 16)
        self.refused("made by other code")

    def test_the_right_number_but_not_the_right_blocks(self):
        (self.folder / "A_002.json").unlink()
        self.put("A_003.json", "A", 3)
        self.refused("A_002.json missing; A_003.json not one of them")

    def test_a_record_of_another_block_under_the_name(self):
        self.put("A_002.json", "A", 1)
        self.refused("the record is of A 1")


class Seeds(unittest.TestCase):
    F = {0: 2000.0, 2: 2000.0, 4: 2000.0}

    def why(self, *looks):
        hits = [[] for _ in range(6)]
        for j, hs in looks:
            hits[j] = hs
        return tw.why(self.F, 0.0, hits, 10, 1168.0, cad())

    def test_every_own_seed_is_followed_not_only_the_strongest(self):
        strong, weak = hit(5, 0.0102, 90), hit(0, 0.0102, 20)     # the first lands 12 and 19 Hz on, +-6: misses
        got = self.why((0, [strong, weak]), (2, [hit(5, 0.01)]), (4, [hit(11, 0.01)]))
        self.assertEqual((len(got["seeds"]), got["own_seeds_followed"]), (2, 1))

    def test_a_seed_not_its_own_that_reaches_it_is_counted(self):
        strong = hit(5, 0.0102, 90)
        weak = hit(-5 - 3, 0.0102, 20)    # outside the signal's tolerance: another seed, reaching it
        got = self.why((0, [strong, weak]), (2, [hit(-2, 0.01)]), (4, [hit(5, 0.01)]))
        self.assertEqual((got["own_seeds_followed"], got["other_seeds_reaching_it"]), (0, 1))

    def test_an_own_seed_followed_is_said_so(self):
        got = self.why((0, [hit(0, 0.0102)]), (2, [hit(5, 0.01)]), (4, [hit(11, 0.01)]))
        self.assertEqual(got["own_seeds_followed"], 1)
        self.assertIn("rows left out", got["cause"])


if __name__ == "__main__":
    unittest.main()
