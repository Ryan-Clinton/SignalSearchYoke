"""The one-beam test, offline: what passes, and that a planted signal is found where it was put."""
import sys
import unittest
from pathlib import Path

import numpy as np

import synth  # noqa: F401  (paths and a throwaway data folder)

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import multibeam  # noqa: E402
import onoff  # noqa: E402
import searching  # noqa: E402

WIDTH = 3.338


def hit(snr, freq=1400.0, drift=0.0):
    return {"snr": snr, "frequency_mhz": freq, "drift_hz_s": drift}


def looks(strong, beams=3, n=4096):
    """{beam: look}, noise but for {beam: [(channel, channels crossed, strength), ...]}."""
    rng, out = np.random.default_rng(5), {}
    for b in range(1, beams + 1):
        flat = rng.normal(size=(20, n)).astype(np.float32)
        for channel, k, snr in strong.get(b, []):
            for t in range(20):
                flat[t, channel + round(k * t / 19)] += snr / 20 ** 0.5
        out[b] = onoff.Look([], 58000.0, 1400.0, -WIDTH / 1e6, 15.28, flat, 0)
    return out


def at(channel, k, snr):
    return hit(snr, 1400.0 - channel * WIDTH / 1e6, -k * WIDTH / (19 * 15.28))


class OneBeam(unittest.TestCase):
    def test_alone_and_shared(self):
        self.assertEqual(multibeam.verdict(at(2000, 10, 30), 1, looks({1: [(2000, 10, 30)]})), "one beam")
        self.assertEqual(multibeam.verdict(at(2000, 10, 30), 1, looks({1: [(2000, 10, 30)], 3: [(2000, 10, 15)]})), "shared")

    def test_two_lines_that_start_together_are_two_signals_and_are_named(self):
        both = looks({1: [(2000, 19, 30)], 3: [(2000, -19, 30)]})
        self.assertEqual(multibeam.verdict(at(2000, 19, 30), 1, both), "one beam")
        self.assertTrue(multibeam.met(at(2000, 19, 30), {3: [at(2000, -19, 30)]}, WIDTH, 290))
        self.assertFalse(multibeam.met(at(2000, 19, 30), {3: [at(2100, -19, 30)]}, WIDTH, 290))
        self.assertFalse(multibeam.met(at(2000, 19, 900), {3: [at(2001, 19, 30)]}, WIDTH, 290))     # its own leak, the same line

    def test_a_strong_source_may_leak_as_much_as_the_coma_lobe(self):
        self.assertEqual(multibeam.verdict(at(2000, 10, 1000), 1, looks({3: [(2000, 10, 30)]})), "one beam")
        self.assertEqual(multibeam.verdict(at(2000, 10, 1000), 1, looks({3: [(2000, 10, 90)]})), "shared")

    def test_a_beam_that_cannot_be_measured_is_not_an_empty_one(self):
        some = looks({1: [(2000, 10, 30)]})
        some[3].flat[:] = np.nan
        self.assertEqual(multibeam.verdict(at(2000, 10, 30), 1, some), "unknown")

    def test_beams_must_have_recorded_together(self):
        def index(tstart=58000.0, n=20):
            return {"shape": (n, 1, 100), "attrs": {"tstart": tstart, "tsamp": 15.28, "fch1": 1500.0, "foff": -1e-6}}
        beams = {b: index() for b in range(1, 14)}
        self.assertEqual(multibeam.at_once({**beams, 4: index(n=19)}), {})
        self.assertEqual(set(multibeam.at_once({**beams, 10: index(n=4), 2: index(tstart=58000.001)})), {2, 10})

    def test_a_missing_beam_settles_nothing(self):
        self.assertEqual(multibeam.block({1: "x"}, 11, say=lambda *a, **k: None)["inconclusive"], {"no_fine_file_in_place": list(range(2, 14))})

    def test_a_source_is_strongest_in_its_own_beam(self):
        rng = np.random.default_rng(1)
        for beam in range(1, 14):
            got = multibeam.shares(beam, 6.9, rng)
            self.assertLess(max(v for b, v in got.items() if b != beam), 0.12)

    def test_a_level_signal_does_not_drift(self):
        self.assertFalse(multibeam.drifts(hit(250), 290, WIDTH))
        self.assertFalse(multibeam.drifts(hit(250, drift=-0.0115), 290, WIDTH))        # one channel: a steady tone between two can show that
        self.assertTrue(multibeam.drifts(hit(250, drift=-0.0231), 290, WIDTH))

    def test_weak_interference_in_every_other_beam_shows_when_they_are_added(self):
        everywhere = looks({b: [(2000, 10, 15 if b == 1 else 3.5)] for b in range(1, 14)}, beams=13)       # passes were 10 to 22 strong
        self.assertEqual(multibeam.verdict(at(2000, 10, 15), 1, everywhere), "one beam")           # no one beam shows it over the noise
        self.assertTrue(multibeam.in_other_beams_added(at(2000, 10, 15), 1, everywhere))

    def test_a_source_in_one_beam_leaking_its_coma_lobes_is_not_in_the_others_added(self):
        strong = 1000
        leak = {b: [(2000, 10, strong * multibeam.LOBE[b] / multibeam.EDGE * multibeam.PARKES_JY[1] / multibeam.PARKES_JY[b] / 2)] for b in range(2, 14)}
        some = looks({1: [(2000, 10, strong)], **leak}, beams=13)
        self.assertFalse(multibeam.in_other_beams_added(at(2000, 10, strong), 1, some))
        self.assertFalse(multibeam.in_other_beams_added(at(2000, 10, 30), 1, looks({1: [(2000, 10, 30)]}, beams=13)))

    def test_the_unsteady_receiver_that_was_seen_is_one_family(self):
        seen = [(1474.879397, 0.619), (1472.824387, 0.6554), (1474.468397, 0.619), (1473.961396, 0.619), (1474.280408, 0.5704), (1472.133387, 0.6554)]
        hits = [{**hit(11, f, d), "drifts": True} for f, d in seen]
        for h in hits:
            self.assertEqual(multibeam.family(h, [x for x in hits if x is not h]), ["drift alike", "whole kilohertz apart"])
        lone = {**hit(20, 1473.1234567, -1.7), "drifts": True}
        self.assertEqual(multibeam.family(lone, hits), [])
        self.assertIn("drift alike", multibeam.family({**lone, "drift_hz_s": -0.62}, hits))            # mirrored
        wander = [{**hit(11, 1397.353795 + k * 1e-4, 2.0 + 0.4 * k), "drifts": True} for k in range(3)]
        self.assertEqual(multibeam.family(wander[0], wander[1:]), ["one wandering line"])

    def test_a_beam_in_trouble_is_not_a_crowded_band(self):
        def full(*beams):
            return {"inconclusive": {"beams_with_too_many_hits": list(beams)}}
        self.assertEqual(multibeam.troubled([full(7), full(*range(1, 14)), {"block": 33}]), [7])

    def test_a_steady_sender_is_weaker_in_each_channel_it_crosses(self):
        made = {}
        for steady in (False, True):
            spectra = np.random.default_rng(4).normal(100, 1, (20, 4096)).astype(np.float64)
            before = spectra.copy()
            multibeam.plant(spectra, 1000, 9.0, 100, steady=steady)
            made[steady] = (spectra - before).sum()
        still = np.random.default_rng(4).normal(100, 1, (20, 4096))
        before = still.copy()
        multibeam.plant(still, 1000, 0.0, 100, steady=True)
        self.assertAlmostEqual(made[True] / (still - before).sum(), 1.0, delta=0.05)
        self.assertGreater(made[False], 2 * made[True])

    def test_what_was_there_before_is_not_a_planted_signal_found(self):
        planted = [{"beam": 1, "strength": s} for s in (30, 300, 30)]
        there, weak, strong = hit(40, 1400.0), hit(30, 1401.0), hit(300, 1401.0, 0.5)
        got = multibeam.credited(planted, [[there], [strong, weak], [strong, weak]], {1: [hit(39, 1400.0)]}, WIDTH)
        self.assertEqual(got, [None, strong, weak])                        # old interference; and each hit given once
        self.assertEqual(multibeam.credited(planted[:1], [[hit(80, 1400.0)]], {1: [hit(39, 1400.0)]}, WIDTH)[0]["snr"], 80)

    def test_blocks_are_drawn_from_the_whole_band(self):
        rng = np.random.default_rng(1)
        drawn = np.array([multibeam.spread(44, rng) for _ in range(500)])
        self.assertEqual(set(drawn.ravel().tolist()), set(range(44)))
        self.assertTrue((np.diff(drawn, axis=1) > 0).all())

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


class RuleModule(unittest.TestCase):
    def test_receiver_and_noise_copies_match_their_sources(self):
        """multibeam_rule keeps copies so the research worker need not load the census modules."""
        import gaia_census
        import gaia_rank
        import multibeam_rule
        self.assertEqual(multibeam_rule.RECEIVER, gaia_census.RECEIVER)
        self.assertEqual(multibeam_rule.PARKES_JY, gaia_rank.PARKES_JY)

    def test_rule_module_loads_without_requests(self):
        import subprocess
        code = ("import sys; sys.modules['requests'] = None; sys.path[:0] = ['tools', '.']; import multibeam_rule")
        got = subprocess.run([sys.executable, "-c", code], cwd=str(Path(__file__).resolve().parent.parent),
                             capture_output=True, text=True)
        self.assertEqual(got.returncode, 0, got.stderr)


if __name__ == "__main__":
    unittest.main()
