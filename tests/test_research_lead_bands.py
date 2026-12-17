import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

import research_lead_bands as rb  # noqa: E402


class LeadBands(unittest.TestCase):
    def test_bands_do_not_overlap(self):
        spans = sorted(rb.BANDS)
        for (_, hi, _), (lo, _, _) in zip(spans, spans[1:]):
            self.assertLessEqual(hi, lo)

    def test_known_frequencies(self):
        self.assertIn("GPS L1", rb.band(1575.42))
        self.assertIn("GLONASS L1", rb.band(1602.0))
        self.assertIn("Galileo E6", rb.band(1278.75))
        self.assertIn("2.4 GHz", rb.band(2480.0))
        self.assertIsNone(rb.band(1420.4))          # hydrogen line: protected, not interference
        self.assertIn("AWS", rb.band(2150.3))
        self.assertIsNone(rb.band(1665.4))          # OH line: protected
        self.assertIn("US federal", rb.band(1831.2))

    def test_sort(self):
        leads = [{"frequency_mhz": 1590.0, "score": 9.0}, {"frequency_mhz": 1420.0, "score": 4.0},
                 {"frequency_mhz": 1665.0, "score": 6.0}]
        inside, outside = rb.sort_leads(leads)
        self.assertEqual(sum(inside.values()), 1)
        self.assertEqual([x["frequency_mhz"] for x in outside], [1665.0, 1420.0])

    def test_places(self):
        leads = [{"block": "a/B-1", "frequency_mhz": 1500.0, "score": 3.0},
                 {"block": "a/B-1", "frequency_mhz": 1500.5, "score": 5.0},
                 {"block": "a/B-1", "frequency_mhz": 1503.0, "score": 4.0},
                 {"block": "a/B-2", "frequency_mhz": 1500.2, "score": 1.0}]
        places = rb.group_by_place(leads)
        self.assertEqual([(p, len(g)) for p, g in places], [(("B-1", 1500.5), 2), (("B-1", 1503.0), 1),
                                                            (("B-2", 1500.2), 1)])


if __name__ == "__main__":
    unittest.main()
