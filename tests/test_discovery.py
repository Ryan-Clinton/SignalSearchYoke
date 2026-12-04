"""tools/discovery.py on a synthetic cadence: a block cached and loaded back
exactly, the production cadence test scored through it, a candidate that
keeps nothing scoring nothing, and the sealed blocks used once. No archive
is read: the web read is replaced by synth's looks."""
import json
import unittest

import synth

import numpy as np

import discovery
import injection
import matched
import onoff
import seti
import yoke


def _never(looks):
    return [dict(e, label="interference") for e in onoff.judge(looks)]


def _in(judge):
    return lambda cad, searched: discovery.InProcess(judge, cad, searched)


class Discovery(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cad = synth.cadence(seed=3)
        for c in cls.cad:       # as a read from the archive gives them: one coarse channel, its DC bin blanked
            c["s"]["coarse_channel"] = synth.N_F
            c["raw"][:] = c["raw"].astype(np.float32)       # the files hold float32
            seti.blank_dc(c["raw"], 0, synth.N_F)
        cls.urls = [f"synth://{j}" for j in range(6)]
        cls.saved = (seti.read_looks, matched.tones)
        seti.read_looks = lambda urls, lo, hi: {u: dict(c["s"]) for u, c in zip(urls, cls.cad)}
        matched.tones = lambda cad, rng: injection.tones_for(cad, 6, 0, rng, strengths=(60,))
        discovery.cache_block("SYNTH", cls.urls, 1, "clean", {1: (0.0, 1.0)})

    @classmethod
    def tearDownClass(cls):
        seti.read_looks, matched.tones = cls.saved

    def test_loaded_back_exactly(self):
        _, cad, _, _, _ = discovery.load_block("SYNTH", 1)
        for a, b in zip(cad, self.cad):
            np.testing.assert_array_equal(a["raw"], b["raw"])

    def test_cached_once(self):
        self.assertFalse(discovery.cache_block("SYNTH", self.urls, 1, "clean", {1: (0.0, 1.0)}))

    def test_production_test_finds_the_planted(self):
        got = discovery.score_block("SYNTH", 1, _in(onoff.judge), "real", "published")
        n = len(json.loads((discovery._dir("SYNTH", 1) / "block.json").read_text(encoding="utf-8"))["tones"])
        self.assertGreater(n, 0)
        self.assertEqual(got["refused"], 0)
        for how in ("open", "production_rules"):
            with self.subTest(how=how):
                self.assertEqual(sorted(got[how]["false"]), sorted(matched.CUTS_OURS))
                self.assertEqual(len(got[how]["tones"]), n)
                self.assertGreaterEqual(sum(t[10] == "recovered" for t in got[how]["tones"]), n - 1)

    def test_keeping_nothing_scores_nothing(self):
        got = discovery.score_block("SYNTH", 1, _in(_never), "real", "published")
        for how in ("open", "production_rules"):
            self.assertTrue(all(v == 0 for v in got[how]["false"].values()))
            self.assertFalse(any(t[10] == "recovered" for t in got[how]["tones"]))

    def test_matched_cut_and_score(self):
        tones = [{c: "recovered" for c in matched.CUTS_OURS}, {c: None for c in matched.CUTS_OURS}]
        quiet = {"class": "clean", "false": {c: 0 for c in matched.CUTS_OURS}, "tones": tones}
        loud = {"class": "crowded", "false": {c: 5 for c in matched.CUTS_OURS}, "tones": tones}
        ok = discovery.session_score([quiet, dict(quiet, **{"class": "crowded"})], {"clean": 1, "crowded": 1})
        real = dict(quiet, true_order={c: 5 for c in matched.CUTS_OURS})
        self.assertIsNone(discovery.session_score([real, real], {"clean": 1, "crowded": 1})["cut"],
                          "the true order's own false rate counts towards the matched cut")
        self.assertEqual(ok["cut"], "8")
        self.assertEqual(ok["share"], 0.5)
        bad = discovery.session_score([quiet, loud], {"clean": 1, "crowded": 1})
        self.assertIsNone(bad["cut"])
        self.assertIsNone(bad["share"])
        self.assertEqual(discovery.overall({"a": ok, "b": bad}), [1, 0.25, -2.5])

    def test_sealed_used_once(self):
        discovery.OUT.mkdir(parents=True, exist_ok=True)
        (discovery.OUT / "sealed.jsonl").write_text(json.dumps({"sha": "x"}) + "\n", encoding="utf-8")
        try:
            with self.assertRaises(yoke.Refusal):
                discovery.final(__file__)
        finally:
            (discovery.OUT / "sealed.jsonl").unlink()


if __name__ == "__main__":
    unittest.main()
