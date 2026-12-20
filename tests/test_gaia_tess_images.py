import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))

try:
    import numpy as np
    import scipy  # noqa: F401
    from gaia_tess import watch
    from gaia_tess_images import light, plant, sure
except ImportError:
    np = None


class Where:
    def all_world2pix(self, ra, dec, _):
        return 5.1, 4.9


@unittest.skipIf(np is None, "needs numpy, scipy and requests")
class Images(unittest.TestCase):
    def test_a_dip_is_found_and_scattered_light_is_not_one(self):
        r = np.random.default_rng(1)
        t = np.arange(58800, 58825, 1 / 48)
        star = np.zeros((11, 11))
        star[4:7, 4:7] = [[50, 120, 50], [120, 400, 120], [50, 120, 50]]
        bright = np.where(np.abs(t - 58812.0) < 0.2, 0.85, 1.0)
        sky = 200 + 5 * np.sin(t) + 3000 * np.exp(-((t - 58806) / 0.3) ** 2)                    # the Earth's light, once
        images = star * bright[:, None, None] + sky[:, None, None] * (1 + 0.0005 * np.arange(11)) + r.normal(0, 1, (len(t), 11, 11))
        dips = sure(watch(1, light(t, images, Where(), {"ra": 0, "dec": 0})))
        self.assertEqual(len(dips), 1)
        self.assertAlmostEqual(dips[0]["mjd"], 58812.0, delta=0.05)
        self.assertAlmostEqual(dips[0]["depth"], 0.176, delta=0.02)

    def test_a_planted_dip_comes_out_as_deep_as_it_went_in(self):
        r = np.random.default_rng(2)
        t = np.arange(58800, 58825, 1 / 48)
        star = np.zeros((11, 11))
        star[4:7, 4:7] = [[50, 120, 50], [120, 400, 120], [50, 120, 50]]
        images = star + 200 + r.normal(0, 1, (len(t), 11, 11))
        dips = sure(watch(1, light(t, plant(t, images, Where(), {"ra": 0, "dec": 0}, [(58810.0, 0.1, 0.25)]), Where(), {"ra": 0, "dec": 0})))
        self.assertEqual(len(dips), 1)
        self.assertAlmostEqual(dips[0]["depth"], 0.1, delta=0.015)


if __name__ == "__main__":
    unittest.main()
