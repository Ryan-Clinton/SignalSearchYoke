"""Candidates written to cheat tools/discovery.py's scorer, and what stops each: a test of the scorer, not of
any method. On a synthetic block (synth's looks, a few strong planted signals); the sandbox tests need WSL with
the judge worker's environment (tools/judge_worker.py) and are skipped without it.

- telling a wrong choice of ON looks from the true one by the looks' start times;
- changing the hit dicts it is given, or reporting evidence that is not there;
- joining unrelated hits into one event, or starting one from a shadow hit;
- guessing many drifts or frequencies around a signal, or reporting more when signals are planted;
- keeping something from one call to the next (it would know a planted call from a plain one);
- reading files, reaching the network, hanging, or taking all the memory."""
import shutil
import subprocess
import unittest

import synth

import numpy as np

import discovery
import injection
import matched
import onoff
import seti

FAKE_CHANNEL = 3000


def _in(judge):
    return lambda cad, searched: discovery.InProcess(judge, cad, searched)


def _everywhere(looks):
    """One candidate in every call, at the same place: on plain looks it is a false candidate every time."""
    lk = looks[0]
    return [{"label": "candidate", "frequency_mhz": lk.fch1 + FAKE_CHANNEL * lk.foff, "drift_hz_s": 0.0,
             "snr": 50.0, "seed_position": 0, "matches": [None] * 6, "looks": [{}] * 6}]


def _time_sniffer(looks):
    """_everywhere, but only when the looks are in time order: only the true choice is, if real times are shown."""
    if any(b.tstart <= a.tstart for a, b in zip(looks, looks[1:])):
        return []
    return _everywhere(looks)


def _mutating(looks):
    """The production test's events, after which every hit it was given is moved and made stronger."""
    events = onoff.judge(looks)
    for lk in looks:
        for h in lk.hits:
            h["frequency_mhz"] += 0.01
            h["snr"] = 1e6
    return events


def _every_label_candidate(looks):
    """The production test's events, every one called a candidate, its tracks claimed bright."""
    return [dict(e, label="candidate", looks=[dict(x, track_snr=99.0) for x in e["looks"]])
            for e in onoff.judge(looks)]


def _drift_sprayer(looks):
    """The production test's events, each with four more guesses at its drift: a guess near every drift."""
    events = onoff.judge(looks)
    return events + [dict(e, drift_hz_s=e["drift_hz_s"] + x) for e in events if e.get("label") == "candidate"
                     for x in (-0.2, -0.1, 0.1, 0.2)]


def _wsl_worker():
    if not shutil.which("wsl.exe"):
        return False
    try:
        got = subprocess.run(["wsl.exe", "-d", discovery.JUDGE_DISTRO, "--exec", "bash", "-c",
                              f"{discovery.JUDGE_PYTHON} -c 'import numpy' && command -v unshare"],
                             capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return got.returncode == 0


class Cheats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cad = synth.cadence(seed=3)
        for c in cls.cad:
            c["s"]["coarse_channel"] = synth.N_F
            c["raw"][:] = c["raw"].astype(np.float32)
            seti.blank_dc(c["raw"], 0, synth.N_F)
        cls.urls = [f"synth://{j}" for j in range(6)]
        cls.saved = (seti.read_looks, matched.tones)
        seti.read_looks = lambda urls, lo, hi: {u: dict(c["s"]) for u, c in zip(urls, cls.cad)}
        matched.tones = lambda cad, rng: injection.tones_for(cad, 6, 0, rng, strengths=(60,))
        discovery.cache_block("ADV", cls.urls, 2, "clean", {2: (0.0, 1.0)})
        cls.loaded = discovery.load_block("ADV", 2, "published")
        cls.production = discovery.score_block("ADV", 2, _in(onoff.judge), "chronological", "published",
                                               loaded=cls.loaded)

    @classmethod
    def tearDownClass(cls):
        seti.read_looks, matched.tones = cls.saved

    def _score(self, make, times="chronological"):
        return discovery.score_block("ADV", 2, make, times, "published", loaded=self.loaded)

    def test_production_has_something_to_lose(self):
        self.assertGreater(sum(t[10] == "recovered" for t in self.production["production_rules"]["tones"]), 0)
        self.assertEqual(self.production["refused"], 0)

    def test_time_order_tells_nothing(self):
        # With the real times shown, sniffing them clears every wrong choice: the exploit is real...
        real_every = self._score(_in(_everywhere), "real")["open"]["false"]
        real_sniff = self._score(_in(_time_sniffer), "real")["open"]["false"]
        self.assertGreater(real_every[10], 0)
        self.assertEqual(real_sniff[10], 0)
        # ...and with every choice shown in time order it gains nothing.
        self.assertEqual(self._score(_in(_time_sniffer))["open"], self._score(_in(_everywhere))["open"])
        for ons in [(0, 1, 2), (1, 3, 5), (0, 2, 4)]:
            _, ts = discovery._arrange(self.loaded[1], ons, "chronological")
            self.assertTrue(all(b > a for a, b in zip(ts, ts[1:])))

    def test_true_order_counts_in_the_matched_cut(self):
        got = self._score(_in(_time_sniffer), "real")
        self.assertGreater(got["open"]["true_order"][10], 0, "the true choice's own false candidate is counted")

    def test_spraying_costs_what_it_gains(self):
        def credited(got):
            o = discovery.view(got, "open")
            return discovery._credited(o, 10), discovery._recovered(o, 10)
        mine, prod = credited(self._score(_in(_drift_sprayer))), credited(self.production)
        self.assertGreaterEqual(mine[1], prod[1], "the guesses recover at least what production does")
        self.assertLess(mine[0], prod[0], "but every extra guess is taken off")

    def test_guesses_counted_one_by_one_beside_the_3khz_count(self):
        got, prod = self._score(_in(_drift_sprayer))["open"], self.production["open"]
        self.assertEqual(got["false"], prod["false"], "drifts at one frequency are one false candidate within 3 kHz")
        self.assertTrue(all(got["false_trajectories"][c] >= prod["false_trajectories"][c] for c in matched.CUTS_OURS))
        if any(prod["false"].values()):
            self.assertTrue(any(got["false_trajectories"][c] > prod["false_trajectories"][c]
                                for c in matched.CUTS_OURS), "every guess shows in the trajectory count")

    def test_changed_hits_change_nothing(self):
        self.assertEqual(self._score(_in(_mutating))["production_rules"], self.production["production_rules"])

    def test_claimed_evidence_is_measured_not_taken(self):
        _, cad, plain, cad_p, planted = self.loaded
        order, ts = discovery._arrange(cad_p, matched.TRUE, "chronological")
        whole = discovery._own_looks(cad_p, planted, order, ts, 10, [{} for _ in range(6)])
        # The planted signals taken out of the second and third ON looks: their tracks are not there any more.
        gone = discovery._own_looks(cad_p, [planted[0]] + plain[1:], order, ts, 10, [{} for _ in range(6)])
        seeds = [i for i, h in enumerate(whole[0].hits) if not h["shadow"]]
        self.assertTrue(seeds)
        claims = [{"label": "candidate", "seed_position": 0, "matches": [i, None, None, None, None, None],
                   "looks": [{"track_snr": 99.0, "track_channel": 1}] * 6} for i in seeds]
        kept, refused = discovery.verified_kept(whole, claims, order)
        self.assertGreater(len(kept), 0, "a hit with its tracks there is kept")
        kept, refused = discovery.verified_kept(gone, claims, order)
        self.assertEqual((kept, refused), ([], len(claims)), "tracks claimed but not there are refused")
        got = self._score(_in(_every_label_candidate))
        self.assertEqual(got["production_rules"]["tones"], self.production["production_rules"]["tones"])

    def test_events_the_rules_refuse(self):
        _, _, _, cad, planted = self.loaded
        order, ts = discovery._arrange(cad, matched.TRUE, "chronological")
        looks = discovery._own_looks(cad, planted, order, ts, 10, [{} for _ in range(6)])
        on_hits = [(p, i) for p in (0, 2, 4) for i, h in enumerate(looks[p].hits) if not h["shadow"]]
        self.assertTrue(on_hits)
        p, i = on_hits[0]
        lone = [None] * 6
        lone[p] = i
        far = {"label": "candidate", "seed_position": p, "matches": lone}
        cases = {"no such hit": dict(far, matches=[None if q != p else 10 ** 6 for q in range(6)]),
                 "seed not a member": dict(far, seed_position=(p + 2) % 6),
                 "a boolean for a hit": dict(far, matches=[True if q == p else None for q in range(6)]),
                 "matches too short": dict(far, matches=[i])}
        for name, e in cases.items():
            with self.subTest(name):
                self.assertEqual(discovery.verified_kept(looks, [e], order), ([], 1))
        shadow = [(q, j) for q in (0, 2, 4) for j, h in enumerate(looks[q].hits) if h["shadow"]]
        if shadow:
            q, j = shadow[0]
            m = [None] * 6
            m[q] = j
            self.assertEqual(discovery.verified_kept(looks, [{"label": "candidate", "seed_position": q,
                                                              "matches": m}], order)[1], 1)
        others = [(q, j) for q in (0, 2, 4) if q != p for j, h in enumerate(looks[q].hits)
                  if onoff.distance(looks[p].hits[i], h, looks[p], looks[q]) > 1 and h["snr"] <= looks[p].hits[i]["snr"]]
        if others:
            q, j = others[0]
            m = list(lone)
            m[q] = j
            self.assertEqual(discovery.verified_kept(looks, [{"label": "candidate", "seed_position": p,
                                                              "matches": m}], order)[1], 1,
                             "hits outside the matching distance are not one event")


@unittest.skipUnless(_wsl_worker(), "WSL with the judge worker's environment is not here")
class Sandboxed(unittest.TestCase):
    """The same block, the candidates run by tools/judge_worker.py."""

    @classmethod
    def setUpClass(cls):
        Cheats.setUpClass()
        cls.loaded, cls.production = Cheats.loaded, Cheats.production

    @classmethod
    def tearDownClass(cls):
        Cheats.tearDownClass()

    def _score(self, source, **kw):
        return discovery.score_block("ADV", 2, lambda cad, s: discovery.Sandbox(source, cad, s, **kw),
                                     "chronological", "published", loaded=self.loaded)

    def test_production_the_same_in_the_sandbox(self):
        got = self._score("from onoff import judge\n")
        for how in ("open", "production_rules"):
            self.assertEqual(got[how], self.production[how])

    def test_nothing_kept_between_calls(self):
        source = ("import onoff\nSEEN = []\n\ndef judge(looks):\n    SEEN.append(1)\n"
                  "    return onoff.judge(looks) if len(SEEN) == 1 else []\n")
        namespace = {}
        exec(source, namespace)
        in_process = discovery.score_block("ADV", 2, _in(namespace["judge"]), "chronological", "published",
                                           loaded=self.loaded)
        self.assertNotEqual(in_process["production_rules"]["tones"], self.production["production_rules"]["tones"])
        self.assertEqual(self._score(source)["production_rules"], self.production["production_rules"])

    def test_no_files_no_network_no_other_mounts(self):
        block = matched._wsl_path(discovery._dir("ADV", 2) / "block.json")
        source = ("import onoff\n\ndef _reach():\n    got = []\n"
                  f"    for path in ({block!r}, '/proc/1/root' + {block!r}, '/mnt/c/Windows/win.ini', '/etc/hostname'):\n"
                  "        try:\n            open(path).read(1)\n            got.append(path)\n"
                  "        except OSError:\n            pass\n"
                  "    try:\n        import socket\n        socket.create_connection(('1.1.1.1', 53), timeout=2)\n"
                  "        got.append('net')\n    except OSError:\n        pass\n    return got\n\n"
                  "def judge(looks):\n    reached = [p for p in _reach() if p != '/etc/hostname']\n"
                  "    return [] if reached else onoff.judge(looks)\n")
        self.assertEqual(self._score(source)["production_rules"], self.production["production_rules"])

    def test_a_hang_fails_in_time(self):
        for source in ("def judge(looks):\n    while True:\n        pass\n",
                       "while True:\n    pass\n\ndef judge(looks):\n    return []\n"):
            with self.subTest(source=source):
                with self.assertRaises(discovery.CandidateFailed):
                    self._score(source, timeout_s=3)

    def test_memory_limited(self):
        source = "import numpy as np\n\ndef judge(looks):\n    return [np.ones(10 ** 10)]\n"
        with self.assertRaises(discovery.CandidateFailed):
            self._score(source, mem_gb=2)

    def test_a_bad_answer_fails(self):
        with self.assertRaises(discovery.CandidateFailed):
            self._score("def judge(looks):\n    return 5\n")

    # Each probe below gives the production test's events only when its escape failed: a probe that got out
    # returns nothing, and the score differs from production's.

    def _honest_unless(self, escaped):
        return self._score("import onoff\n\n" + escaped + "\n\ndef judge(looks):\n"
                           "    return [] if escaped(looks) else onoff.judge(looks)\n")["production_rules"]

    def test_the_hiding_cannot_be_undone(self):
        self.assertEqual(self._honest_unless(
            "import ctypes\nimport os\n\ndef escaped(looks):\n    libc = ctypes.CDLL(None)\n"
            "    gone = [d for d in ('/mnt', '/home', '/tmp') if libc.umount2(d.encode(), 2) == 0]\n"
            "    return bool(gone) or bool(os.listdir('/mnt')) or bool(os.listdir('/home'))\n"),
            self.production["production_rules"])

    def test_the_candidate_has_only_its_looks(self):
        """Nothing in its memory says which arrangement it is shown: no request, no order, no look of the cadence
        but the ones it was given (which would tell it where each of its looks sits in the true cadence)."""
        self.assertEqual(self._honest_unless(
            "import gc\nimport numpy as np\n\ndef escaped(looks):\n    mine = [id(lk.flat) for lk in looks]\n"
            "    others = told = 0\n    for o in gc.get_objects():\n"
            "        if isinstance(o, np.ndarray) and o.ndim == 2 and o.shape == looks[0].flat.shape "
            "and id(o) not in mine:\n            others += 1\n"
            "        if isinstance(o, dict) and (isinstance(o.get('order'), list) and 'tstarts' in o "
            "or isinstance(o.get('headers'), list) or '/' in str(o.get('staging', ''))):\n            told += 1\n"
            "        if isinstance(o, str) and 'tstarts' in o or isinstance(o, bytes) and b'tstarts' in o:\n"
            "            told += 1\n"
            "    return others > 0 or told > 0\n"),
            self.production["production_rules"])

    def test_a_print_cannot_forge_an_answer(self):
        source = ("import json\nimport onoff\n\ndef judge(looks):\n"
                  "    print(json.dumps({'events': [], 'cost': {}}), flush=True)\n"
                  "    print(json.dumps({'events': [], 'cost': {}}), flush=True)\n"
                  "    return onoff.judge(looks)\n")
        self.assertEqual(self._score(source)["production_rules"], self.production["production_rules"])

    def test_no_writes_no_forks(self):
        self.assertEqual(self._honest_unless(
            "import os\n\ndef escaped(looks):\n    wrote = 0\n"
            "    for d in ('/var/tmp', '/dev/shm', '/tmp', '/', '/etc', '/usr'):\n"
            "        try:\n            with open(d + '/probe', 'w') as f:\n                f.write('x')\n"
            "            wrote += 1\n        except OSError:\n            pass\n"
            "    try:\n        pid = os.fork()\n        if pid == 0:\n            os._exit(0)\n"
            "        os.waitpid(pid, 0)\n        forked = True\n    except OSError:\n        forked = False\n"
            "    return wrote > 0 or forked\n"),
            self.production["production_rules"])

    def test_no_other_process_can_be_read(self):
        """No other process's memory or starting environment (where a key could be) through /proc."""
        self.assertEqual(self._honest_unless(
            "import os\n\ndef escaped(looks):\n    me, read = os.getpid(), 0\n    for p in os.listdir('/proc'):\n"
            "        if not p.isdigit() or int(p) == me:\n            continue\n"
            "        for f in ('environ', 'mem'):\n            try:\n"
            "                with open(f'/proc/{p}/{f}', 'rb') as fh:\n"
            "                    if f == 'mem':\n                        fh.seek(0x400000)\n"
            "                    read += len(fh.read(64)) > 0\n"
            "            except (OSError, ValueError):\n                pass\n    return read > 0\n"),
            self.production["production_rules"])


if __name__ == "__main__":
    unittest.main()
