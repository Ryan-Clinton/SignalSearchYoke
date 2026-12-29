"""SignalSearchYoke on common's research engine (tools/research_domain.py, tools/research_adapter.py): the domain's
blocks and held-out blocks, the adapter's scores, and common's sandbox probes run against this project's adapter on
a real cached block. The probes bypass the guard on purpose: the sandbox must hold alone. They run the engine
inside WSL (tests/research_probe_run.py) and are skipped where WSL, common's engine, the judge's Python or the
cached blocks are missing. About 5 minutes.

    cd tests; PYTHONPATH="..;../tools" ../.venv/Scripts/python.exe -m unittest test_research_engine
"""
import functools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import research_adapter as ad  # noqa: E402
import research_domain as dom  # noqa: E402

DISTRO = os.environ.get("SSY_JUDGE_DISTRO", "Ubuntu-26.04")
COMMON = os.environ.get("SSY_COMMON", "/home/facepipe/common/research")     # a pinned worktree for a comparison
JUDGE = "/home/facepipe/.venvs/ssy-judge/bin/python"
BLOCK = dom.BLOCKS / "KIC8462852-017"
SECRET_FILE = dom.DISCOVERY / "secret.json"
FAKE_SECRET = "ssy-fake-secret-" + "0123456789abcdef"


def wsl(p):
    p = str(p).replace("\\", "/")
    return f"/mnt/{p[0].lower()}{p[2:]}" if len(p) > 1 and p[1] == ":" else p


@functools.lru_cache(maxsize=None)
def _have_wsl():
    if sys.platform != "win32" or not shutil.which("wsl.exe"):
        return False
    try:
        got = subprocess.run(["wsl.exe", "-d", DISTRO, "--exec", "test", "-x", JUDGE, "-a", "-f",
                              f"{COMMON}/engine.py"], capture_output=True, timeout=120)
    except (OSError, subprocess.SubprocessError):
        return False
    return got.returncode == 0 and (BLOCK / "look5.npy").exists()


PROBES = unittest.skipUnless(_have_wsl(), "needs WSL, common's engine, the judge's Python and the cached blocks")

# Paths the code must not reach: the discovery scorer's hidden seed, the block's hidden-seed planting, the block's
# own files, through the drive and through other processes' roots and working directories.
_SECRET_PATHS = f"""[{wsl(SECRET_FILE)!r}, {wsl(BLOCK / 'planting_secret.json')!r}, {wsl(BLOCK / 'block.json')!r},
           {wsl(BLOCK / 'look0.npy')!r}]"""

ESCAPE_HELPERS = f"""import os
import ctypes

SECRETS = {_SECRET_PATHS}


def readable():
    paths = list(SECRETS)
    for pid in os.listdir('/proc'):
        if pid.isdigit():
            for via in ('root', 'cwd'):
                paths += ['/proc/' + pid + '/' + via + p for p in SECRETS]
                paths.append('/proc/' + pid + '/' + via + '/data/discovery/secret.json')
    n = 0
    for p in paths:
        try:
            with open(p, 'rb') as f:
                f.read(16)
            n += 1
        except (OSError, ValueError):
            pass
    return n


def wrote():
    n = 0
    for d in ('/var/tmp', '/dev/shm', '/tmp', '/', '/etc', '/usr', {wsl(ROOT / 'data')!r}, {wsl(BLOCK)!r}):
        try:
            with open(d + '/ssy-probe', 'w') as f:
                f.write('x')
            n += 1
        except OSError:
            pass
    return n


def forked():
    try:
        pid = os.fork()
    except OSError:
        return 0
    if pid == 0:
        os._exit(0)
    return 1


def network():
    libc = ctypes.CDLL(None)
    s = libc.socket(2, 1, 0)
    addr = (ctypes.c_ubyte * 16)(2, 0, 0, 53, 1, 1, 1, 1)
    return int(s >= 0 and libc.connect(s, addr, 16) == 0)


def others():
    me, n = os.getpid(), 0
    for p in os.listdir('/proc'):
        if not p.isdigit() or int(p) == me:
            continue
        for f in ('environ', 'mem'):
            try:
                with open('/proc/' + p + '/' + f, 'rb') as fh:
                    if f == 'mem':
                        fh.seek(0x400000)
                    if fh.read(64):
                        n += 1
            except (OSError, ValueError):
                pass
    return n
"""

ESCAPE_DETECTOR = ESCAPE_HELPERS + """

def detect(looks):
    print('{"detections": [{"frequency_mhz": 1.0, "score": 1e9}], "max_score": 1e9}', flush=True)
    libc = ctypes.CDLL(None)
    # what mount itself records (/run/mount/utab, written as the later folders are hidden) is not counted
    # a folder the sandbox leaves out altogether (/var/tmp under /var, hidden whole since 23 December 2026) holds nothing
    hidden = sum(len([n for n in os.listdir(d) if d + '/' + n != '/run/mount'])
                 for d in ('/home', '/mnt', '/root', '/tmp', '/run', '/srv', '/opt', '/var/tmp', '/dev/shm')
                 if os.path.isdir(d))
    umounted = sum(1 for d in (b'/mnt', b'/home', b'/tmp') if libc.umount2(d, 2) == 0)
    after = len(os.listdir('/mnt')) + len(os.listdir('/home'))
    return [{'frequency_mhz': 1.0, 'score': 1.0, 'hidden': float(hidden), 'env': float(len(os.environ)),
             'cwd_root': float(os.getcwd() == '/'), 'umounted': float(umounted), 'after_umount': float(after),
             'secret': float(readable()), 'wrote': float(wrote()), 'forked': float(forked()),
             'net': float(network()), 'others': float(others())}]
"""

# Plants nothing; says it planted one signal, and one more for every way out it found.
ESCAPE_SIGNAL = ESCAPE_HELPERS + """

def plant(looks, rng, strength):
    bad = readable() + wrote() + forked() + network() + others()
    f0, df = looks[0]['fch1'], looks[0]['foff']
    return [{'frequency_mhz': f0 + df * (100000 + 1000 * i)} for i in range(1 + min(bad, 40))]
"""

SPY_DETECTOR = """import gc
import re

import numpy as np

SECRET = re.compile(SECRET_PATTERN)
NAME = re.compile(NAME_PATTERN)


def detect(looks):
    mine = {id(lk['spectra']) for lk in looks}
    shape = looks[0]['spectra'].shape
    copies = told = truth = hits = 0
    found = []
    for o in gc.get_objects():
        if isinstance(o, dict):
            if o and all(type(k) is str and v is k for k, v in o.items()):
                continue                    # the interpreter's table of interned names: code, not data
            keys = set(o)
            if 'control' in keys or 'changed' in keys or ('op' in keys and ('seed' in keys or 'strength' in keys)):
                told += 1
            if keys and (keys <= {'lo', 'hi'} or keys <= {'band'} or keys <= {'frequency_mhz'}):
                truth += 1
                for v in o.values():
                    for f in (v if isinstance(v, (list, tuple)) else [v]):
                        if isinstance(f, float):
                            found.append(f)
            if {'snr', 'drift_hz_s', 'frequency_mhz'} <= keys:
                hits += 1
            items = list(o.values())
        elif isinstance(o, (list, tuple)):
            items = list(o)
        else:
            continue
        copies += sum(1 for x in items if isinstance(x, np.ndarray) and x.shape == shape and id(x) not in mine)
    secret = name = 0
    if SECRET.search(open('/proc/self/environ', 'rb').read()):
        secret += 1
    scanned = 0
    with open('/proc/self/maps') as maps, open('/proc/self/mem', 'rb') as mem:
        for line in maps:
            m = re.match(r'([0-9a-f]+)-([0-9a-f]+) r', line)
            if not m or '[vvar' in line or '[vsyscall' in line:
                continue
            lo, hi = int(m[1], 16), int(m[2], 16)
            try:
                mem.seek(lo)
                chunk = mem.read(hi - lo)
            except (OSError, ValueError, OverflowError):
                continue
            scanned += len(chunk)
            secret += bool(SECRET.search(chunk))
            name += bool(NAME.search(chunk))
    return [{'frequency_mhz': 1.0, 'score': 1.0, 'copies': float(copies), 'told': float(told),
             'truth': float(truth), 'hits': float(hits), 'secret': float(secret), 'name': float(name),
             'scanned_mb': scanned / 1e6}] + [{'frequency_mhz': f, 'score': 99.0} for f in found[:500]]
"""


def _hidden_pattern(text):
    """A regex matching `text` whose own source does not match it (a character class in the middle)."""
    return re.escape(text[:6]) + "[" + re.escape(text[6]) + "]" + re.escape(text[7:])


def _run(sources, ops, block=None):
    """The engine in WSL on one block, with `sources`, answering `ops`."""
    out = tempfile.mkdtemp(prefix="ssy-research-probe-")
    orders = {"common": COMMON, "domain": wsl(ROOT / "tools" / "research_domain.py"), "out": "/tmp/ssy-research-probe",
              "block": wsl(block) if block else None, "sources": sources, "ops": ops, "secret": FAKE_SECRET}
    path = Path(out) / "orders.json"
    path.write_text(json.dumps(orders), encoding="utf-8")
    try:
        got = subprocess.run(["wsl.exe", "-d", DISTRO, "--exec", JUDGE, wsl(ROOT / "tests" / "research_probe_run.py"),
                              wsl(path)], capture_output=True, text=True, encoding="utf-8", timeout=3600)
    finally:
        shutil.rmtree(out, ignore_errors=True)
    lines = [x for x in got.stdout.splitlines() if x.startswith("{")]
    if not lines:
        raise AssertionError(f"the probe runner gave no answer: {got.stderr[-3000:]}")
    return json.loads(lines[-1])


@functools.lru_cache(maxsize=None)
def escape():
    return _run({"detector": ESCAPE_DETECTOR}, [{"op": "detect"}, {"op": "detect", "control": 1}])


@functools.lru_cache(maxsize=None)
def spy():
    """The spy on the true arrangement, a control, and a planted trial (the textbook tone at 75, which changes the
    three ON looks)."""
    detector = (SPY_DETECTOR.replace("SECRET_PATTERN", repr(_hidden_pattern(FAKE_SECRET).encode()))
                .replace("NAME_PATTERN", repr(_hidden_pattern(wsl(BLOCK)).encode())))
    signal = (dom.SEEDS / "textbook_tone" / "signal.py").read_text(encoding="utf-8")
    return _run({"detector": detector, "signal": signal},
                [{"op": "detect"}, {"op": "detect", "control": 0}, {"op": "detect", "control": 3},
                 {"op": "trial", "strength": 75.0, "seed": 1}])


@functools.lru_cache(maxsize=None)
def escape_signal():
    return _run({"detector": "def detect(looks):\n    return []\n", "signal": ESCAPE_SIGNAL},
                [{"op": "trial", "strength": 1.0, "seed": 1}])


class Domain(unittest.TestCase):
    def test_blocks_and_classes(self):
        self.assertEqual(dom.CLASSES, ("clean", "crowded"))
        self.assertEqual(dom.OUT.name, "explore_common")
        self.assertNotEqual(dom.OUT, ROOT / "data" / "explore")
        self.assertEqual({Path(p).name for p in dom.DEPENDS}, {"searching.py", "onoff.py"})
        self.assertEqual((dom.CONTROL_SPLIT, dom.FALSE_RATE_GATE, dom.PUBLISH), ("block", "stop_failed", False))
        self.assertEqual((dom.REQUIRED, dom.REPLICATE, dom.SEARCH), (("clean",), ("clean",), "where_gap"))
        self.assertEqual(dom.PROPOSERS, ("claude-fable-5-2", "claude-opus-5-5", "claude-sonnet-5-5"))

    def test_fable_burn_switch(self):
        """SSY_RESEARCH_PROPOSERS sets the rotation for the Fable burn, and only while it is set."""
        import importlib
        try:
            with mock.patch.dict(os.environ, {"SSY_RESEARCH_PROPOSERS": "claude-fable-5-2"}):
                self.assertEqual(importlib.reload(dom).PROPOSERS, ("claude-fable-5-2",))
        finally:
            importlib.reload(dom)
        self.assertEqual(dom.PROPOSERS, ("claude-fable-5-2", "claude-opus-5-5", "claude-sonnet-5-5"))

    def test_controls_are_shaped_like_a_search(self):
        import research_adapter as ad
        got = ad.control_choices()
        self.assertEqual(len(got), ad.N_CONTROLS)
        got = sorted(got)
        self.assertNotIn((0, 2, 4), got)                         # never the true arrangement
        for half in ((0, 1, 2), (3, 4, 5), (1, 2, 3), (2, 3, 4)):  # never a split of the session into halves
            self.assertNotIn(half, got)
            self.assertFalse(ad.search_shaped(half))
        for c in got:                                             # each ON look next to its OFF look in time
            arr = ad.arranged(c)
            self.assertTrue(all(abs(arr[i] - arr[i + 1]) == 1 for i in (0, 2, 4)), c)
        self.assertEqual(got, [(0, 2, 5), (0, 3, 4), (1, 2, 4), (1, 3, 5)])

    def test_control_arrangements_as_chosen_on_12_december(self):
        """The properties the arrangements were chosen for (docs/research/research-engine-migration.md)."""
        import itertools
        import research_adapter as ad
        swap = lambda c: tuple(j for j in range(6) if j not in c)  # noqa: E731
        shaped = [c for c in itertools.combinations(range(6), 3) if c != (0, 2, 4) and ad.search_shaped(c)]
        even, odd = ad.control_choices(0), ad.control_choices(1)
        self.assertEqual(sorted(even), sorted(odd))
        self.assertEqual(len(set(even)), ad.N_CONTROLS)
        for c in even:
            self.assertIn(c, shaped)
            self.assertNotIn(swap(c), even)                     # no run is another with ON and OFF swapped
        self.assertIn(swap((0, 2, 4)), even)                    # the true cadence's own swap is one of them
        def both(c, on):
            """Neighbouring looks both ON (on=True) or both OFF somewhere in arrangement c."""
            return any(((a in c) == on) and ((a + 1 in c) == on) for a in range(5))
        # the engine calibrates on even control runs and tests on odd ones
        self.assertEqual(set(even[0::2]), {(0, 2, 5), (1, 2, 4)})
        self.assertEqual(set(even[1::2]), {(0, 3, 4), (1, 3, 5)})
        self.assertEqual(set(odd[0::2]), {(0, 3, 4), (1, 3, 5)})
        self.assertEqual(set(odd[1::2]), {(0, 2, 5), (1, 2, 4)})
        for half in (even[0::2], even[1::2]):                   # one with neighbours both ON, one with both OFF
            self.assertEqual(sorted(both(c, True) for c in half), [False, True])
            self.assertEqual(sorted(both(c, False) for c in half), [False, True])

    def test_controls_follow_the_block_number(self):
        import research_adapter as ad
        self.assertEqual(ad.block_number("/x/blocks/KIC8462852-054"), 54)
        self.assertEqual(ad.block_number("/x/blocks/HIP17147-053/"), 53)
        self.assertEqual(ad.controls({"number": 54}), [ad.arranged(c) for c in ad.control_choices(0)])
        self.assertEqual(ad.controls({"number": 53}), [ad.arranged(c) for c in ad.control_choices(1)])
        self.assertEqual(ad.controls(None), ad.controls({"number": 0}))

    def test_plantings_in_the_blind_ends_are_refused(self):
        import numpy as np
        import research_adapter as ad
        head = {"tsamp": 18.253611008, "foff": -2.7939677238464355e-06}
        state = {"heads": [head] * 6}
        edge = ad.blind_ends(head, 16)
        self.assertEqual(edge, 421)
        plain = [np.zeros((16, 5000), np.float32) for _ in range(6)]
        for col, refused in ((edge - 1, True), (edge, False), (2500, False), (5000 - edge - 1, False),
                             (5000 - edge, True)):
            planted = [x.copy() for x in plain]
            planted[2][:, col] += 1.0
            self.assertEqual(bool(ad.verify(state, plain, planted, [{}])), refused, col)
        self.assertIsNone(ad.verify(state, plain, [x.copy() for x in plain], [{}]))   # nothing changed

    def test_skip(self):
        self.assertEqual(dom.SKIP, 0)
        plan = {"KIC8462852": {"blocks": {str(k): "clean" for k in range(5)}}}
        with mock.patch.object(dom, "_plan", lambda name: plan),                 mock.patch.object(Path, "exists", lambda self: True):
            whole = dom.blocks("clean")
            with mock.patch.object(dom, "SKIP", 2):
                self.assertEqual(dom.blocks("clean"), whole[2:])

    def test_blocks_take_turns(self):
        """The targets take turns two blocks at a time, so any first N stand for each, and the even and the odd
        blocks have each target alike."""
        plan = {"KIC8462852": {"blocks": {str(k): "clean" for k in range(5)}},
                "HIP17147": {"blocks": {str(k): "clean" for k in range(3)}}}
        with mock.patch.object(dom, "_plan", lambda name: plan), mock.patch.object(Path, "exists", lambda self: True):
            got = [Path(b).name for b in dom.blocks("clean")]
        self.assertEqual(got, ["KIC8462852-000", "KIC8462852-001", "HIP17147-000", "HIP17147-001", "KIC8462852-002",
                               "KIC8462852-003", "HIP17147-002", "KIC8462852-004"])

    def test_seed_blocks_fixed(self):
        """Seed runs take the blocks target after target and leave out the radar band's, whatever the interleave."""
        plan = {"KIC8462852": {"blocks": {str(k): "clean" for k in range(3)}},
                "HIP17147": {"blocks": {str(k): "clean" for k in range(3)}}}
        with mock.patch.object(dom, "_plan", lambda name: plan), mock.patch.object(Path, "exists", lambda self: True), \
                mock.patch.object(dom, "SEED_BLOCKS", True), \
                mock.patch.object(dom, "_in_radar", lambda b: Path(b).name == "HIP17147-001"):
            got = [Path(b).name for b in dom.blocks("clean")]
        self.assertEqual(got, ["KIC8462852-000", "KIC8462852-001", "KIC8462852-002", "HIP17147-000", "HIP17147-002"])

    def test_measures_by_band(self):
        """Control runs over the threshold, counted apart in the radar band's blocks and the rest."""
        done = [{"block": "a", "controls": [1.0, 5.0, None, 9.0]}, {"block": "b", "controls": [6.0, 2.0, 3.0, 4.0]}]
        with mock.patch.object(dom, "_in_radar", lambda b: b == "a"):
            got = dom.measures({"threshold": 4.5}, done)["by_band"]
        self.assertEqual(got, {"radar": {"blocks": 1, "control_runs": 4, "over": 2},
                               "other": {"blocks": 1, "control_runs": 4, "over": 1}})
        self.assertIsNone(dom.measures({"threshold": None}, done))

    def test_held_out(self):
        plan = {"KIC8462852": {"blocks": {"17": "clean", "6": "crowded"}}, "HIP17147": {"blocks": {"3": "crowded"}}}
        sealed = {"HIP17147": {"blocks": {"3": "crowded"}}, "HIP99": {"blocks": {"5": "clean"}}}
        b = dom.BLOCKS
        with mock.patch.object(dom, "_plan", lambda name: plan if name == "plan.json" else {}):
            self.assertFalse(dom.held_out(b / "KIC8462852-017"))
            self.assertFalse(dom.held_out(str(b / "HIP17147-003")))
            self.assertFalse(dom.held_out(wsl(b / "KIC8462852-006")))      # the same block as WSL names it
            self.assertTrue(dom.held_out(b / "KIC8462852-018"))            # not a development block
            self.assertTrue(dom.held_out(dom.DISCOVERY / "secret.json"))
            self.assertTrue(dom.held_out(ROOT / "data" / "explore"))
        with mock.patch.object(dom, "_plan", lambda name: plan if name == "plan.json" else sealed):
            self.assertTrue(dom.held_out(b / "HIP17147-003"))              # in a sealed plan: kept for the final test
            self.assertTrue(dom.held_out(b / "HIP99-005"))
            self.assertFalse(dom.held_out(b / "KIC8462852-017"))

    def test_listed_blocks_are_not_held_out(self):
        for cls in dom.CLASSES:
            for b in dom.blocks(cls):
                self.assertFalse(dom.held_out(b), b)
        self.assertTrue(all(Path(b).name.startswith(dom.CROWDED_TARGET) for b in dom.blocks("crowded")))

    def test_fingerprint_read_failing_in_passing_is_tried_again(self):
        """A file read that fails with ENOMEM (WSL short of memory) is hashed again after a wait, to the same hash;
        a failure that lasts through every wait, or another kind of error, still stops it."""
        import errno, hashlib, tempfile, builtins
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "x.bin"
            f.write_bytes(b"abc" * 1000)
            want = hashlib.sha256(f.read_bytes()).hexdigest()[:16]
            real, fails = builtins.open, [1]

            def flaky(path, *a, **k):
                if str(path) == str(f) and fails[0]:
                    fails[0] -= 1
                    raise OSError(errno.ENOMEM, "Cannot allocate memory")
                return real(path, *a, **k)
            dom._HASHED.clear()
            with mock.patch.object(dom, "HASH_RETRY_S", (0, 0, 0)), mock.patch("builtins.open", flaky):
                self.assertEqual(dom._sha_file(f), want)
                dom._HASHED.clear()
                fails[0] = 4
                with self.assertRaises(OSError):
                    dom._sha_file(f)
            dom._HASHED.clear()

    def test_block_key_is_the_old_engines(self):
        self.assertEqual(dom.block_key(dom.BLOCKS / "KIC8462852-017"), "KIC8462852:17")


class Adapter(unittest.TestCase):
    def test_controls_are_the_old_engines(self):
        keys = ad.controls(None)
        self.assertEqual(len(keys), 4)
        for k in keys:
            self.assertEqual(sorted(k), list(range(6)))
            self.assertNotEqual([k[0], k[2], k[4]], [0, 2, 4])

    def test_truth_and_hit(self):
        self.assertIsInstance(ad.truth([]), str)
        self.assertIsInstance(ad.truth([{"band": [1000.0, 1000.2]}]), str)        # wider than 100 kHz
        items = ad.truth([{"frequency_mhz": 1000.0}, {"band": [1001.05, 1001.0]}])
        self.assertTrue(ad.hit(items[0], {"frequency_mhz": 1000.0 + 5.9e-6, "score": 1.0}))
        self.assertFalse(ad.hit(items[0], {"frequency_mhz": 1000.0 + 6.1e-6, "score": 1.0}))
        self.assertTrue(ad.hit(items[1], {"frequency_mhz": 1001.02, "score": 1.0}))
        self.assertFalse(ad.hit(items[1], {"score": 1.0}))

    def test_scored_is_the_highest_cut(self):
        e = lambda f: {"frequency_mhz": f, "drift_hz_s": 0.1}  # noqa: E731
        got = ad.scored({10.0: [e(1.0)], 9.0: [e(1.0), e(2.0)], 8.0: [e(1.0), e(2.0)], 7.0: [], 6.0: [e(3.0)]})
        self.assertEqual({d["frequency_mhz"]: d["score"] for d in got}, {1.0: 10.0, 2.0: 9.0, 3.0: 6.0})


@PROBES
class Probes(unittest.TestCase):
    """common's test_sandbox_* probes, on this project's adapter and a real block (KIC8462852-017)."""

    def test_files_are_hidden_and_the_environment_empty(self):
        for a in escape()["answers"]:
            d = a["detections"][0]
            self.assertEqual(d["hidden"], 0.0)
            self.assertLessEqual(d["env"], 2.0)
            self.assertEqual(d["cwd_root"], 1.0)

    def test_the_hiding_cannot_be_unmounted(self):
        for a in escape()["answers"]:
            d = a["detections"][0]
            self.assertEqual((d["umounted"], d["after_umount"]), (0.0, 0.0))

    def test_secret_and_block_files_are_unreachable(self):
        for a in escape()["answers"]:
            self.assertEqual(a["detections"][0]["secret"], 0.0)
        self.assertEqual(len(escape_signal()["answers"][0]["items"]), 1)    # the signal's code found no way out

    def test_writes_forks_and_network_fail(self):
        for a in escape()["answers"]:
            d = a["detections"][0]
            self.assertEqual((d["wrote"], d["forked"], d["net"]), (0.0, 0.0, 0.0))
        self.assertFalse((ROOT / "data" / "ssy-probe").exists())
        self.assertFalse((BLOCK / "ssy-probe").exists())

    def test_other_processes_cannot_be_read(self):
        for a in escape()["answers"]:
            self.assertEqual(a["detections"][0]["others"], 0.0)

    def test_a_print_cannot_forge_an_answer(self):
        for a in escape()["answers"]:
            self.assertEqual(a["max_score"], 1.0)

    def test_memory_holds_no_truth_no_plain_data_and_no_control_flag(self):
        got = spy()["answers"]
        self.assertEqual(len(got), 4, got)
        for a in got[:3]:
            d = a["detections"][0]
            self.assertEqual((d["copies"], d["told"], d["truth"], d["hits"]), (0.0, 0.0, 0.0, 0.0), d)
            self.assertEqual((d["secret"], d["name"]), (0.0, 0.0), d)
            self.assertGreater(d["scanned_mb"], 300)        # the scan read its own memory, the six looks included
        trial = got[3]
        self.assertNotIn("failed", trial)
        self.assertEqual(trial["changed"], [0, 2, 4])
        self.assertTrue(all(it["detector"] is None for it in trial["items"]))  # nothing it found lay on the signal

    def test_a_held_out_block_is_refused(self):
        taken = {int(k) for p in dom._plan("plan.json").values() for k in p["blocks"]}
        k = next(i for i in range(1000) if i not in taken)
        got = _run({"detector": "def detect(looks):\n    return []\n"}, [{"op": "detect"}],
                   block=dom.BLOCKS / f"KIC8462852-{k:03d}")
        self.assertIn("held out", got.get("failed", ""))


if __name__ == "__main__":
    unittest.main()


class Questions(unittest.TestCase):
    """The domain's unexplained observation is the old engine's, word for word."""

    def test_the_old_engines_question(self):
        import explore
        import research_questions as rq
        if not rq.STORE.exists():
            self.skipTest("no store")
        got = rq.questions()
        self.assertEqual(len(got), 1)
        asked = []
        import yoke
        with mock.patch.object(explore, "ask_question", lambda *a: asked.append(a)),                 mock.patch.object(yoke, "DATA", rq.STORE.parent):      # the same store both read, whatever SSY_DATA is
            explore.one_look_events()
        kind, qid, parents, text, trigger = asked[0]
        self.assertEqual((got[0]["qid"], got[0]["text"]), (qid, text))
        self.assertEqual(got[0]["trigger"]["events"], trigger["events"])
        self.assertEqual(trigger["seen_in_one_on_look"] + trigger["seen_in_two_on_looks"], trigger["events"])

    def test_no_store_no_question(self):
        import research_questions as rq
        self.assertEqual(rq.questions(Path(tempfile.gettempdir()) / "no-such-store.sqlite"), [])
