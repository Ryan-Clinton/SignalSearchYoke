"""The port of BLISS's event stage against its arithmetic in floats, at its
threshold, on ties, on unequal durations, and its cache; and the flag counter
(tools/bliss_flags.py) on counts BLISS wraps."""
import sys
import unittest
from pathlib import Path

import numpy as np

import synth  # noqa: F401  (paths and a throwaway data folder)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import bliss_event_precision as bp  # noqa: E402
import bliss_flags  # noqa: E402

bliss_events = bp.bliss_events


def hit(look, f, drift, start=None, duration=292.0, snr=10.0):
    return {"start_freq_MHz": f, "drift_rate_Hz_per_sec": drift, "snr": snr, "power": 1.0, "bandwidth": 3.0,
            "start_time_sec": 300.0 * look if start is None else start, "duration_sec": duration, "_look": look}


def cadence(rng, unequal=False):
    """Six looks of hits about 60 places, thinner in the OFF looks so that
    events are left as well as vetoed."""
    centres, looks = rng.uniform(1000, 1001, 60), []
    for j in range(6):
        dur = float(rng.uniform(150, 600)) if unequal else 292.0
        looks.append((57000 + j * 300 / 86400, dur, [
            hit(j, float(rng.choice(centres) + rng.normal(0, 2e-5)),
                float(rng.choice([rng.uniform(-4, 4), 0.0, 0.5])), duration=dur)
            for _ in range(int(rng.integers(0, 40 if j % 2 == 0 else 12)))]))
    return looks


class EventPort(unittest.TestCase):
    def test_the_distance_is_the_ports_to_a_floats_rounding(self):
        rng = np.random.default_rng(1)
        for _ in range(300):
            a = hit(0, 1000 + rng.normal(0, 1e-4), rng.uniform(-4, 4), duration=rng.uniform(100, 600))
            b = hit(2, 1000 + rng.normal(0, 1e-4), rng.uniform(-4, 4), duration=rng.uniform(100, 600))
            d, f = bliss_events.distance(a, b), float(bp.distance_float(a, b))
            self.assertLessEqual(abs(d - f), 2e-7 * max(d, 1e-3))

    def test_the_events_are_the_same_on_random_cadences(self):
        rng, events = np.random.default_rng(11), 0
        for k in range(30):
            out = bp.compare(cadence(rng, unequal=k % 2 == 1), orders=1)
            self.assertEqual(out["cases_differing"], 0, k)
            events += out["events_port"]
        self.assertGreater(events, 100)

    def test_the_array_version_is_the_line_for_line_one(self):
        """As bliss_curves.py's selftest asks, on cadences that keep events (its own 600 hold 8 events, in 2 cases)."""
        rng, events = np.random.default_rng(12), 0
        for k in range(12):
            looks = cadence(rng, unequal=k % 2 == 1)
            for ons in ((0, 2, 4), (0, 1, 5)):
                on, off = [looks[j] for j in ons], [looks[j][2] for j in range(6) if j not in ons]
                a, b = bliss_events.event_search(on, off), bliss_events.event_search_fast(on, off)
                self.assertEqual([bp.key(e["hits"]) for e in a], [bp.key(e["hits"]) for e in b])
                events += len(a)
        self.assertGreater(events, 50)

    def test_at_the_threshold_the_two_part(self):
        """5,000 Hz apart (a distance of 50) less 0.02 mHz: under 50 in
        doubles, 50 as a float, so matched here and not in BLISS."""
        def pair(off_hz):
            return [(57000 + j * 300 / 86400, 292.0, [hit(j, 1000.0 + (off_hz / 1e6 if j else 0), 0.0)])
                    for j in (0, 2)]
        for off_hz, port, theirs in ((4999.9, 1, 1), (5000.1, 0, 0), (4999.99998, 1, 0)):
            self.assertEqual(len(bliss_events.event_search_fast(pair(off_hz), [])), port, off_hz)
            self.assertEqual(len(bp.event_search_float(pair(off_hz), [])), theirs, off_hz)

    def test_a_tie_takes_the_first_in_both(self):
        looks = [(57000.0, 292.0, [hit(0, 1000.0, 0.0)]),
                 (57000.01, 292.0, [hit(2, 1000.0 + 1e-6, 0.0, snr=11), hit(2, 1000.0 - 1e-6, 0.0, snr=12)])]
        looks[1][2][1]["start_freq_MHz"] = looks[1][2][0]["start_freq_MHz"]
        self.assertEqual(bliss_events.event_search_fast(looks, [])[0]["hits"][1]["snr"], 11)
        self.assertEqual(bp.event_search_float(looks, [])[0][1]["snr"], 11)

    def test_a_tie_only_in_floats_parts_them_far_from_50(self):
        """Distances of 10.0000001 and 10.0 (1,000 Hz apart, and 0.01 mHz
        more) are one float: BLISS keeps the first, the port the nearer."""
        a = hit(2, 1000.0 + (1000.0 + 1e-5) / 1e6, 0.0, snr=11)
        b = hit(2, 1000.0 + 1000.0 / 1e6, 0.0, snr=12)
        looks = [(57000.0, 292.0, [hit(0, 1000.0, 0.0)]), (57000.01, 292.0, [a, b])]
        da, db = bliss_events.distance(looks[0][2][0], a), bliss_events.distance(looks[0][2][0], b)
        self.assertGreater(da, db)
        self.assertLess(da, 10.000001)
        self.assertEqual(float(bp.distance_float(looks[0][2][0], a)), float(bp.distance_float(looks[0][2][0], b)))
        self.assertEqual(bliss_events.event_search_fast(looks, [])[0]["hits"][1]["snr"], 12)
        self.assertEqual(bliss_events.event_search(looks, [])[0]["hits"][1]["snr"], 12)
        self.assertEqual(bp.event_search_float(looks, [])[0][1]["snr"], 11)

    def test_the_second_hits_duration_is_used_for_both(self):
        a, b = hit(0, 1000.0, 1.0, duration=100.0), hit(2, 1000.0, 1.5, duration=900.0)
        self.assertNotEqual(bliss_events.distance(a, b), bliss_events.distance(b, a))
        self.assertNotEqual(float(bp.distance_float(a, b)), float(bp.distance_float(b, a)))

    def test_the_cache_is_never_asked_a_pair_the_other_way_round(self):
        """BLISS's cache returns a pair's distance whichever way round it is
        asked, and the distance is not symmetric when durations differ. Every
        pair is asked one way only, so leaving the cache out changes nothing."""
        rng, asked = np.random.default_rng(3), set()
        real = bliss_events.distance

        def spy(a, b):
            asked.add((id(a), id(b)))
            return real(a, b)
        bliss_events.distance = spy
        try:
            for _ in range(10):
                asked.clear()
                looks = cadence(rng, unequal=True)
                for ons in ((0, 2, 4), (1, 2, 5)):
                    asked.clear()
                    bliss_events.event_search([looks[j] for j in ons], [looks[j][2] for j in range(6) if j not in ons])
                    self.assertFalse({(b, a) for a, b in asked} & asked)
        finally:
            bliss_events.distance = real


class FlagCounter(unittest.TestCase):
    """bliss_flags's own arithmetic: the drifts, and what it takes as the published result."""

    def test_the_grid_is_exclusive_only_where_the_rounding_lets_it_be(self):
        d17, n17 = bliss_flags.bliss_grid(-2.7939677238464355e-06, 18.253611008, 16)
        self.assertEqual((len(d17), n17 > 784), (785, True))        # 784.0000000000001: the upper end is searched too
        d16, n16 = bliss_flags.bliss_grid(-2.835503418452676e-06, 17.986224128, 16)
        self.assertEqual((len(d16), n16), (762, 762.0))             # and here it is not

    def test_a_changed_published_half_is_seen(self):
        import copy
        import matched
        false = {"30": {"x": []}}
        native_false = {"10": {"c": []}, "30": {"c": []}, "100": {"c": []}}
        new = {"hits": {"kept": {"plain": {"5.0": [1], "10.0": [1], "30.0": [1], "100.0": [1]}, "planted": {"5.0": [2]}}},
               "ways": {"kept": {"false": false, "true_plain": {"30": []}, "judged": [{"30": 1}], "native_10": [{"a": 1}],
                                 "native_on_hits_10": [3], "native_false": native_false}}}
        judged = {"hits": {"plain": [1], "planted": [2]}, "false": false, "true_plain": {"30": []},
                  "tones": [{"judged": {"30": 1}}]}
        native = {"hits_plain": {"10.0": [1], "30.0": [1], "100.0": [1]}, "false": native_false,
                  "tones": [{"bliss": {"10": {"a": 1}}, "bliss_on_hits": {"10": 3}}]}
        self.assertEqual(bliss_flags.differs(new, judged, native), [])
        for path in (("hits", "kept", "planted", "5.0"), ("ways", "kept", "judged"), ("ways", "kept", "native_10"),
                     ("ways", "kept", "native_on_hits_10"), ("ways", "kept", "false"), ("ways", "kept", "true_plain"),
                     ("ways", "kept", "native_false", "100"), ("hits", "kept", "plain", "30.0")):
            bad, at = copy.deepcopy(new), None
            at = bad
            for k in path[:-1]:
                at = at[k]
            at[path[-1]] = ["changed"]
            self.assertTrue(bliss_flags.differs(bad, judged, native), path)
        self.assertEqual(matched.TRUE, (0, 2, 4))

    def test_the_measuring_fingerprint_sees_measuring_code_only(self):
        """Summing code (TABLES_ONLY) changes the summary, not whether a block's
        record stands; a change to how a block is measured makes it again."""
        real = (ROOT / "tools" / "bliss_flags.py").read_bytes().replace(b"\r\n", b"\n")   # a Windows checkout has CRLF

        def reading(src):
            return lambda f: src if f == "tools/bliss_flags.py" else (ROOT / f).read_bytes()
        now = bliss_flags.fingerprint()
        self.assertEqual(bliss_flags.fingerprint(reading(real)), now)
        summing = real.replace(b"def tables(say=_say):\n", b"def tables(say=_say):\n    say('x')\n", 1)
        self.assertNotEqual(summing, real)
        self.assertEqual(bliss_flags.fingerprint(reading(summing)), now)
        measuring = real.replace(b"def one(rec, cad, work):\n", b"def one(rec, cad, work):\n    rec = dict(rec)\n", 1)
        self.assertNotEqual(measuring, real)
        self.assertNotEqual(bliss_flags.fingerprint(reading(measuring)), now)

if __name__ == "__main__":
    unittest.main()
