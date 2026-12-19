"""The one-beam test, offline: what passes, and that a planted signal is found where it was put."""
import sys
import unittest
from pathlib import Path

import numpy as np

import synth  # noqa: F401  (paths and a throwaway data folder)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import multibeam  # noqa: E402
import searching  # noqa: E402

WIDTH = 3.338


def hit(snr, freq=1400.0, drift=0.0):
    return {"snr": snr, "frequency_mhz": freq, "drift_hz_s": drift}


class OneBeam(unittest.TestCase):
    def test_alone_passes_and_shared_does_not(self):
        self.assertTrue(multibeam.passes(hit(12), {2: [], 3: [hit(50, 1400.01)]}, WIDTH))
        self.assertFalse(multibeam.passes(hit(12), {2: [], 3: [hit(5.5)]}, WIDTH))

    def test_a_strong_signal_may_leak_a_little(self):
        self.assertTrue(multibeam.passes(hit(1000), {3: [hit(15)]}, WIDTH))
        self.assertFalse(multibeam.passes(hit(1000), {3: [hit(25)]}, WIDTH))

    def test_the_same_signal_with_its_drift_read_differently_is_still_the_same(self):
        other = hit(9, 1400.0 + 30e-6, -0.1)        # 30 Hz off at the start, level at the end
        self.assertFalse(multibeam.passes(hit(12), {3: [other]}, WIDTH, span_s=300))

    def test_a_level_signal_does_not_drift(self):
        self.assertFalse(multibeam.drifts(hit(250), 290, WIDTH))
        self.assertTrue(multibeam.drifts(hit(250, drift=-0.0115), 290, WIDTH))

    def test_a_planted_signal_is_found_where_it_was_put(self):
        rng = np.random.default_rng(3)
        foff, tsamp = -WIDTH / 1e6, 15.28
        for drift in (0.0, 1.0, -1.5):
            spectra = rng.chisquare(96, (20, 65536)).astype(np.float32)
            multibeam.plant(spectra, 30000, drift * tsamp / (foff * 1e6), 30)
            best = searching.search(spectra, foff, tsamp, 1400.0, sk=False)[0]
            self.assertLess(abs(best["frequency_mhz"] - (1400.0 + 30000 * foff)) * 1e6, 6 * WIDTH)
            self.assertLess(abs(best["drift_hz_s"] - drift), 0.1)
            self.assertTrue(18 < best["snr"] < 42, best["snr"])


if __name__ == "__main__":
    unittest.main()
