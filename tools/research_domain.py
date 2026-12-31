"""SignalSearchYoke's domain for common's research engine (~/common/research, README.md there): what its blocks
are, where its results go, its gates and the words of its brief. The adapter beside it
(tools/research_adapter.py) runs inside the engine's sandbox. docs/research/research-engine-migration.md says
how this was built and checked against the local exploration engine (tools/explore.py), which it is meant to
replace step by step; until then that engine and its records (data/explore) are left as they are.

Run the engine inside WSL, on the judge's Python (numpy, Python 3.14), sandboxed by `unshare` there:

    wsl -d Ubuntu-26.04 -- ~/.venvs/ssy-judge/bin/python ~/common/research/engine.py \
        --domain /mnt/c/Projects/SignalSearchYoke/tools/research_domain.py register

The settings are the project's own, agreed by Ryan on 5 December 2026 (research-engine-readiness.md): a gap
required and replicated in the clean class, searched for where it showed, controls split by arrangement and
shaped like a real search (research_adapter.control_choices), and a hypothesis stopped when its false rate is
shown to be over RATE (one search of one block). The comparison with the old engine ran with FALSE_RATE_GATE =
"record" and the old engine's controls (research-engine-migration.md).
"""
import errno
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DISCOVERY = ROOT / "data" / "discovery"
BLOCKS = DISCOVERY / "blocks"

NAME = "SignalSearchYoke"
# Never data/explore: the old engine's records stay as they are. SSY_RESEARCH_OUT gives the tests a folder of their own.
OUT = Path(os.environ.get("SSY_RESEARCH_OUT", ROOT / "data" / "explore_common"))
ADAPTER = HERE / "research_adapter.py"
PROJECT = ROOT                                  # on the worker's path, for searching and onoff
SEEDS = HERE / "research_seeds"
DEPENDS = (ROOT / "searching.py", ROOT / "onoff.py")

CLASSES = ("clean", "crowded")
CROWDED_TARGET = "HIP17147"                     # the crowded class: HIP 17147's crowded blocks (2016)
# "block" since 19 December 2026: every control run of the even blocks sets the threshold, one run of each odd block
# tests it. Held-out runs of the same blocks ("arrangement", until then) passed within one star and missed the other:
# a threshold set on KIC 8462852 alone was beaten by a third of the HIP 17147 blocks' control runs
# (research-engine-migration.md, "the settings change of 19 December").
CONTROL_SPLIT = "block"
FALSE_RATE_GATE = "stop_failed"                 # a "failed" verdict stops a hypothesis; "insufficient" goes on
REQUIRED = REPLICATE = ("clean",)
SEARCH = "where_gap"
SCREEN = None
RECEIVE = True
PUBLISH = False
# 2.6 GB a worker, at most 3.2; WSL has 22 GB (research-engine-readiness.md). A job may set fewer.
WORKERS = int(os.environ.get("SSY_RESEARCH_WORKERS", "3"))
# Ryan's rotation (4 December 2026): Fable with Opus and Sonnet. For the Fable burn (Ryan, 11 Dec 2026: "when
# trading bots is ready i want everyone to burn as many fable credits as they can then i will use that token for a
# reset") a run sets SSY_RESEARCH_PROPOSERS=claude-fable-5-2; the engine still asks Opus for a Fable hypothesis's
# independent version and critic (models.other_model).
PROPOSERS = tuple(m.strip() for m in os.environ.get(
    "SSY_RESEARCH_PROPOSERS", "claude-fable-5-2,claude-opus-5-5,claude-sonnet-5-5").split(",") if m.strip())

STRENGTHS = (0.3, 1.2, 4.8, 19.0, 75.0, 300.0)
TEST_BLOCKS = 20                                # 10 until 19 December 2026; 40 for re-runs (--blocks 40)
# Blocks of each class passed over, for a check on blocks that played no part in choosing the settings (the
# controls were chosen after seeing results on the first TEST_BLOCKS): SSY_RESEARCH_SKIP=10 starts at the 11th.
SKIP = int(os.environ.get("SSY_RESEARCH_SKIP", "0"))
# For seed runs only: the clean blocks target after target, the radar band's left out, so a seed's first N blocks do not
# move with the order the live cells use (see blocks()).
SEED_BLOCKS = os.environ.get("SSY_RESEARCH_SEED_BLOCKS", "") == "fixed"
RATE = 0.1
GAP_DETECTOR, GAP_BASELINE = 0.5, 0.2
# OP_S (seconds a worker may take over one order) changes no stored run, so it is not in the stage key: a stage
# that timed out on a slow block can be re-run with SSY_RESEARCH_OP_S raised, keeping the stages already done.
CALL_S, MEM_GB = 120, 6
OP_S = int(os.environ.get("SSY_RESEARCH_OP_S", "3600"))
IMPORTS = ("math", "itertools", "collections", "functools", "heapq", "statistics", "dataclasses", "typing",
           "bisect", "numpy", "searching", "onoff")

# The worker runs inside WSL, on the judge's interpreter; the engine is run there too (see the docstring).
SANDBOX = os.environ.get("SSY_RESEARCH_SANDBOX", "unshare")
_JUDGE = Path(os.path.expanduser(os.environ.get("SSY_JUDGE_PYTHON_PATH", "~/.venvs/ssy-judge/bin/python")))
PYTHON = str(_JUDGE) if sys.platform != "win32" and _JUDGE.exists() else sys.executable

BASELINE = ("this project's pipeline (searching.search on every changed look and the onoff.judge cadence test on "
            "the six)")


# --- what is unexplained -------------------------------------------------------------------------

def questions():
    """The unexplained observations for the proposers: the old engine's one question (the KIC 8462852 session's
    unconfirmed events), word for word, from tools/research_questions.py."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("ssy_research_questions", HERE / "research_questions.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.questions()


# --- the blocks ----------------------------------------------------------------------------------

def _plan(name):
    path = DISCOVERY / name
    return json.loads(path.read_text(encoding="utf-8"))["sessions"] if path.exists() else {}


def _target_block(block):
    """(target, k) of a block folder TARGET-NNN under data/discovery/blocks, None for anything else."""
    p = Path(str(block).replace("\\", "/"))
    if p.parent.name != "blocks" or p.parent.parent.name != "discovery" or "-" not in p.name:
        return None
    target, _, k = p.name.rpartition("-")
    return (target, int(k)) if k.isdigit() else None


# The synthetic block feasible() times a proposal's code on (tools/research_call_time.py): made, not read from the
# telescope, so it is never a test block, and no listing names it.
SYNTHETIC = DISCOVERY / "synthetic" / "heavy-000"
SYNTHETIC_SIZE = ("the size of a real one (6 looks of 16 spectra x 1,048,575 channels) and as crowded as the busiest "
                  "(2,000 search hits a look)")


def held_out(block):
    """Every block kept for a final test, and anything that is not a development block: a block is used only if it
    is a folder of the discovery scorer's development plan (data/discovery/plan.json) and of no sealed plan
    (sealed_plan.json, the blocks `discovery.py final` is kept for). The sealed blocks share the development
    blocks' folder, so this is decided by the plans, not by the path. The one exception is the synthetic block
    (SYNTHETIC), which holds no data at all."""
    if Path(str(block).replace("\\", "/")) == SYNTHETIC:
        return False
    tk = _target_block(block)
    if tk is None:
        return True
    target, k = tk
    sealed = _plan("sealed_plan.json")
    if str(k) in sealed.get(target, {}).get("blocks", {}):
        return True
    return str(k) not in _plan("plan.json").get(target, {}).get("blocks", {})


def blocks(cls):
    """The cached development blocks of a class: clean blocks of every session, crowded blocks of HIP 17147 only.
    Each target's blocks are in plan order, and the targets take turns two blocks at a time (A A B B A A B B ...), so
    any first N stand for every target, and the even and the odd blocks (CONTROL_SPLIT "block") have each target
    alike. Until 19 December 2026 a class's blocks ran target after target, so the first 10 clean blocks were all
    KIC 8462852.

    With SSY_RESEARCH_SEED_BLOCKS=fixed (seed runs only) the blocks run target after target instead, and every block
    in the radar band is left out. The seeds are positive and negative controls, compared from one engine to the next,
    so their blocks must not depend on the interleave: on 25 December seed_flat_band lost its gap because the
    interleave made HIP17147-078, in the radar band, its third block."""
    each = []
    for target, p in _plan("plan.json").items():
        if cls == "crowded" and target != CROWDED_TARGET:
            continue
        mine = []
        for k, c in sorted(p["blocks"].items(), key=lambda x: int(x[0])):
            folder = BLOCKS / f"{target}-{int(k):03d}"
            if c == cls and (folder / "look5.npy").exists() and (folder / "block.json").exists():
                mine.append(str(folder))
        if mine:
            each.append(mine)
    if SEED_BLOCKS:
        return [b for mine in each for b in mine if not _in_radar(b)][SKIP:]
    out = []
    for at in range(0, max((len(m) for m in each), default=0), 2):
        for mine in each:
            out += mine[at:at + 2]
    return out[SKIP:]


RADAR_MHZ = (1215.0, 1400.0)                    # L-band air-route radar (research_lead_bands.py), with GPS and GLONASS


def _in_radar(block):
    """Whether a block's frequencies reach into the L-band air-route radar band (from its first header)."""
    import numpy
    try:
        h = json.loads((Path(block) / "block.json").read_text(encoding="utf-8"))["headers"][0]
        width = numpy.load(Path(block) / "look0.npy", mmap_mode="r").shape[-1]
    except (OSError, ValueError, KeyError, IndexError):
        return None
    ends = sorted((h["fch1"], h["fch1"] + h["foff"] * width))
    return ends[0] < RADAR_MHZ[1] and ends[1] > RADAR_MHZ[0]


def measures(stage, done):
    """Beside the engine's measures: the control runs over the stage's threshold in blocks in the radar band and in the
    rest, so a threshold carried by the radar blocks (or a false rate made there) shows. A block's class stays the
    project's own (narrowband hit count, as matched.CROWDED_HITS), which pulsed radar does not raise."""
    t = stage.get("threshold")
    if t is None:
        return None
    out = {}
    for b in done:
        k = {True: "radar", False: "other", None: "unknown"}[_in_radar(b["block"])]
        g = out.setdefault(k, {"blocks": 0, "control_runs": 0, "over": 0})
        runs = [x for x in b.get("controls") or [] if x is not None]
        g["blocks"] += 1
        g["control_runs"] += len(b.get("controls") or [])
        g["over"] += sum(1 for x in runs if x > t)
    return {"by_band": out, "radar_mhz": list(RADAR_MHZ)}


def block_key(block):
    """TARGET:K, so a planting's seed (hypothesis:block:strength) is the old engine's own (explore._seed_of)."""
    tk = _target_block(block)
    return f"{tk[0]}:{tk[1]}" if tk else Path(block).name


_HASHED = {}
HASH_RETRY_S = (60, 300, 900)   # waits before hashing a file again whose read failed (as common 77e369e's load retry)


def _sha_file(f):
    """A file's content hash. A read on /mnt/c can fail with ENOMEM while WSL is short of memory (live10-x0008-test
    on 20 December and live13-x0021-search on 21 December 2026, with 8 GB still available); the file is then hashed
    again from the start after each wait in HASH_RETRY_S. The hash is the same either way, so no stage key moves."""
    st = f.stat()
    memo = (str(f), st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_ino)
    if memo not in _HASHED:
        for wait in (*HASH_RETRY_S, None):
            try:
                h = hashlib.sha256()
                with open(f, "rb") as fh:
                    for chunk in iter(lambda: fh.read(1 << 20), b""):
                        h.update(chunk)
                break
            except OSError as e:
                if wait is None or e.errno not in (errno.ENOMEM, errno.EIO, errno.EAGAIN):
                    raise
                print(f"  {f}: reading for its fingerprint failed ({e}); trying again in {wait} s", flush=True)
                time.sleep(wait)
        _HASHED[memo] = h.hexdigest()[:16]
    return _HASHED[memo]


def fingerprint(block):
    """What the adapter reads of a block, by content: block.json and the six looks. Not the planting files the
    discovery scorer writes beside them (planting_*.json), which the engine never reads."""
    p = Path(block)
    files = [p / "block.json"] + [p / f"look{j}.npy" for j in range(6)]
    return hashlib.sha256(json.dumps([[f.name, _sha_file(f)] for f in files]).encode()).hexdigest()[:16]


def ready():
    """Before a live run, as the old engine: `discovery.py check` passed for today's code and blocks."""
    py = ROOT / ".venv" / "Scripts" / "python.exe"
    code = ("import sys; sys.path[:0] = ['.', 'tools']; import discovery; "
            "sys.exit(0 if discovery.check_passed() else 1)")
    got = subprocess.run([str(py), "-c", code], cwd=str(ROOT), capture_output=True, text=True, timeout=600)
    if got.returncode != 0:
        raise RuntimeError("no check pass for today's code and blocks: run `discovery.py check` first (it must pass)"
                           + (f"\n{got.stderr[-1000:]}" if got.stderr.strip() else ""))


def feasible(engine, proposal):
    """A proposal whose detector (or measure) takes more than half of CALL_S on one call on the synthetic block is
    refused before its test, told the seconds (the hub, 31 December 2026, after x0055 and x0070 each failed by one
    call over the limit)."""
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    import research_call_time as call_time
    block = call_time.make_r5(SYNTHETIC, ROOT)
    return call_time.too_slow(engine, proposal["record"], proposal["sources"], block, SYNTHETIC_SIZE)


# --- the brief ------------------------------------------------------------------------------------

# The viewpoints and assumptions live in a library (config/research_library.json), each with its source and how
# firm it is, and the ideas this data cannot test beside them (docs/research/viewpoints-library.md). Entries are
# only ever added at the end: a cell takes entry cell % count, and a cell already planned keeps its own plan.
LIBRARY = ROOT / "config" / "research_library.json"
_LIB = json.loads(LIBRARY.read_text(encoding="utf-8"))
VIEWPOINTS = tuple(e["words"] for e in _LIB["viewpoints"])
ASSUMPTIONS = tuple(e["words"] for e in _LIB["assumptions"])

BRIEF_INTRO = """# Proposing a signal nobody has looked for

You are one of the proposers of SignalSearchYoke's research engine. Nobody knows what an intelligent signal
looks like. Radio SETI has searched mostly for one kind: a steady narrowband tone, drifting in a straight line,
present when the telescope points at a star (the ON looks) and absent when it points away (the OFF looks).
Testing any other idea used to cost too much; here it costs nothing but machine time, so every inkling can be
tried. Your job is to propose one idea of what such a signal, or a sign of technology, could look like in these
data, and how to test it."""

BRIEF_DATA = """A block is six looks at one star in the order ON, OFF, ON, OFF, ON, OFF, each about 5 minutes, the
whole about 27 minutes (Green Bank Telescope, Breakthrough Listen's public data). Each look is 16 spectra 18.25 s
apart, over one coarse channel of 1,048,575 channels of 2.79 Hz (about 2.9 MHz). Power only: there is no phase.
The sessions used are KIC 8462852 at 1.1-2.7 GHz (2017) and HIP 17147 at L band (2016, crowded with
interference). The classes of block: clean, and crowded (HIP 17147's busiest blocks). The control arrangements
are wrong choices of three ON looks shaped like a real search (each ON look next to its OFF look in time, never
the session's first half against its second), shown with the cadence's start times in order, as the true one is.

Known interference in these blocks that repeats at a fixed interval, as measured: mobile phone networks, every 26.667 ms
(CDMA, seen at 1933-1936 and 1977-1980 MHz) and every 10 ms (3G and 4G, seen at 2135-2138 and 2150-2152 MHz), in blocks
of the clean class too, strong in some looks and absent in others; and satellite navigation, at whole milliseconds, in
HIP 17147 at 1180-1186 MHz, in every look."""

BRIEF_CODE = """signal.py defines `plant(looks, rng, strength)`. `looks` is a list of six dicts: "spectra" (numpy
float32, shape (16, n_channels), raw power with the instrument's band shape in it), "fch1" (MHz of channel 0),
"foff" (MHz a channel, negative), "tsamp" (s), "tstart" (MJD), "position" (0-5), "on" (bool). Change
looks[j]["spectra"] in place or replace it with an array of the same shape. `rng` is a numpy Generator. Return a
list of 1-50 dicts, each {"frequency_mhz": f} or {"band": [lo, hi]} (MHz, at most 0.1 MHz wide, which is 35,000
channels; a wider one fails the whole hypothesis), saying where each signal you planted is. A planting that changes any channel within about 420 channels of either end of the
slice is refused: the production search never looks there, so a signal there says nothing about what it cannot
see. Plant anywhere else.

detector.py defines `detect(looks)`: the same six dicts (nothing about any signal, perhaps a wrong choice of ON
looks), returning a list of up to 1000 {"frequency_mhz": f, "score": s}, higher score more confident. A detection
counts on a planted signal when its frequency lies in that signal's band (6 Hz either side of a single
frequency).

measure.py defines `measure(looks)`: the same six dicts, returning one finite number.

This project's searching (its flatten(spectra) takes the band shape out) and onoff may be imported.

You cannot run code here, and you reply once, with no second turn: that one reply must hold the complete answer.
Unless your task below is to criticise a hypothesis (a critic may search the web), you have no tools at all: do not
write tool calls or shell commands, and do not report test results. Nothing you write is executed before your answer
is read."""

BRIEF_GOOD = """Not a better narrowband detector: the field has many. Something the conventional search would not
see or would throw away, with a reason it might be real (physics, engineering, information theory, biology,
anything), honest about prior work you know of. Ideas that are odd, unfashionable or that an expert would dismiss
are wanted, if they can be tested here.

Report each place your detector finds once. x0060 (29 December 2026) gave every 8192-channel cell under a passing
window as its own detection, so one feature counted 29 times or more. Its 299 leads were 7 features, one a block, and its
false candidates in the control runs were inflated in the same way, so neither count said how many separate
places there were.

Leave room inside a call's time. Later stages plant other versions of the signal, and one call over the limit fails
the whole hypothesis. x0055 (29 December 2026) took up to 103 s of its 120 s per detect call on its own plantings,
then went over on the independent version, and failed."""
