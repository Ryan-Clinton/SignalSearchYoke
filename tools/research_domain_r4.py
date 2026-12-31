"""SignalSearchYoke's second domain for the research engine: R4, whether a rule can tell a signal from the sky in one
of Parkes' 13 beams from interference (docs/research/r4-domain-plan.md, agreed with common's research coordinator on
23 December 2026; docs/multibeam.md for the rule and its failed measurement). The adapter beside it
(tools/research_adapter_r4.py) runs inside the engine's sandbox.

Run the engine inside WSL, on R4's own interpreter (numpy and numba, Python 3.14):

    wsl -d Ubuntu-26.04 -- ~/.venvs/ssy-judge/bin/python ~/common-454d1e3/research/engine.py \\
        --domain /mnt/c/Projects/SignalSearchYoke/tools/research_domain_r4.py seed --blocks 3 --no-search

Models propose one-beam rules (detector.py) with a sky signal of their own (signal.py). The decision rests on the
project's own one-beam planting (REFERENCE, REFERENCE_GATE "must_gap"); the independent version is skipped
(REPLICATE empty). The held-out scans are never blocks here: they are spent by the project's gate, outside the engine.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
# On WSL's own disk where the engine runs there: a 1 GB block read through /mnt/c took 86-94 s and once read short under
# memory pressure, on WSL's disk 16 s (r4-domain-plan.md, step 1). SSY_R4_BLOCKS names another place.
BLOCKS = Path(os.environ.get("SSY_R4_BLOCKS") or (Path.home() / "ssy-r4-blocks" if sys.platform != "win32"
                                                   else ROOT / "data" / "multibeam_blocks"))
sys.path.insert(0, str(HERE))
from r4_split import HELD_OUT_DAYS  # noqa: E402

NAME = "SignalSearchYoke-R4"
OUT = Path(os.environ.get("SSY_RESEARCH_OUT", ROOT / "data" / "explore_r4"))
ADAPTER = HERE / "research_adapter_r4.py"
PROJECT = ROOT                                  # on the worker's path: searching, onoff, multibeam_rule
SEEDS = HERE / "research_r4_seeds"
REFERENCE = HERE / "research_r4_reference" / "signal.py"
REFERENCE_GATE = "must_gap"
DEPENDS = (ROOT / "searching.py", ROOT / "onoff.py", ROOT / "multibeam_rule.py", HERE / "quick_search.py")

CLASSES = ("upper", "lower")
REQUIRED = ("upper", "lower")
REPLICATE = ()
# Every control run of the even blocks sets the threshold, one run of each odd block tests it: a block's three
# controls are near copies of each other for a rule blind to time order and the sign of frequency, so the block is the
# unit of the false rate (r4-domain-plan.md, "The block is the unit").
CONTROL_SPLIT = "block"
FALSE_RATE_GATE = "stop_failed"
SEARCH = "where_gap"
RECEIVE = True
PUBLISH = False
WORKERS = int(os.environ.get("SSY_RESEARCH_WORKERS", "2"))     # about 3 GB a worker: a job of two reserves mem:6
PROPOSERS = tuple(m.strip() for m in os.environ.get(
    "SSY_RESEARCH_PROPOSERS", "claude-fable-5-2,claude-opus-5-5,claude-sonnet-5-5").split(",") if m.strip())

STRENGTHS = (10.0, 15.0, 20.0, 30.0, 100.0, 300.0)
TEST_BLOCKS = 20
SPECTRA = 19                                    # a whole scan's spectra, in every block used
RATE = 0.1
GAP_DETECTOR, GAP_BASELINE = 0.5, 0.2
CALL_S, MEM_GB = 600, 8
OP_S = int(os.environ.get("SSY_RESEARCH_OP_S", "14400"))
IMPORTS = ("math", "itertools", "collections", "functools", "heapq", "statistics", "dataclasses", "typing",
           "bisect", "numpy", "searching", "onoff", "multibeam_rule")

SANDBOX = os.environ.get("SSY_RESEARCH_SANDBOX", "unshare")
_PY = Path(os.path.expanduser(os.environ.get("SSY_R4_PYTHON_PATH", "~/.venvs/ssy-r4/bin/python")))
PYTHON = str(_PY) if sys.platform != "win32" and _PY.exists() else sys.executable

BASELINE = ("this project's one-beam rule (multibeam_rule: every beam searched, a hit in one beam when no other beam "
            "shows more along its line than noise and the coma lobe's leak, not in the other 12 beams added, and tied "
            "to no family of the same beam's passes), its passes scored by SNR")


# --- the blocks ----------------------------------------------------------------------------------

def _listing():
    path = BLOCKS / "blocks.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


# The synthetic block feasible() times a proposal's code on (tools/research_call_time.py): made, not fetched, so it
# is never a test block, and it sits outside BLOCKS, which no listing reaches.
SYNTHETIC = BLOCKS.with_name(BLOCKS.name + "-synthetic") / "heavy"
SYNTHETIC_SIZE = ("the size of a real one (13 beams of 19 spectra x 1,048,576 channels), with 1,500 interference lines, "
                  "most of them in every beam")


def held_out(block):
    """Anything that is not a usable development block of the listing, and any block of a held-out day. The one
    exception is the synthetic block (SYNTHETIC), which holds no data at all."""
    p = Path(str(block))
    if p == SYNTHETIC:
        return False
    for r in _listing():
        if r.get("usable") and p.name == r["name"] and p.parent.name == r["class"]:
            return r["mjd"] in HELD_OUT_DAYS
    return True


def blocks(cls):
    """The class's usable development blocks in the order they were fetched (r4_fetch.py draws them at random). Only
    whole scans of 19 spectra, as the brief says: a short scan (G275.92-37.31-58373_64966-013 has 3) is left out."""
    return [str(BLOCKS / r["class"] / r["name"]) for r in _listing()
            if r["class"] == cls and r.get("usable") and r.get("spectra") == SPECTRA and r["mjd"] not in HELD_OUT_DAYS
            and (BLOCKS / r["class"] / r["name"] / "beam13.npy").exists()]


def block_key(block):
    return Path(str(block)).name


_HASHED = {}


def _sha_file(f):
    """A file's content hash, kept for the run while its size and times are unchanged."""
    st = f.stat()
    memo = (str(f), st.st_size, st.st_mtime_ns)
    if memo not in _HASHED:
        h = hashlib.sha256()
        with open(f, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 22), b""):
                h.update(chunk)
        _HASHED[memo] = h.hexdigest()
    return _HASHED[memo]


def fingerprint(block):
    """What the adapter reads, by content: block.json and the 13 beams."""
    p = Path(block)
    files = [p / "block.json"] + [p / f"beam{b:02d}.npy" for b in range(1, 14)]
    return hashlib.sha256(json.dumps([[f.name, _sha_file(f)] for f in files]).encode()).hexdigest()[:16]


def check_blocks(cls_blocks):
    """[(block, what is wrong)] of blocks whose beams no longer hash as r4_fetch.py saved them."""
    bad = []
    for block in cls_blocks:
        p = Path(block)
        rec = json.loads((p / "block.json").read_text(encoding="utf-8"))
        for name, want in rec["sha256"].items():
            if not (p / name).exists() or _sha_file(p / name) != want:
                bad.append((block, name))
    return bad


def ready():
    """Before a live run: enough usable blocks a class, none of a held-out day (blocks() leaves them out, and held_out
    refuses them), each beam as it was saved, and the arrangement check recorded (r4-domain-plan.md, "ready()")."""
    for cls in CLASSES:
        got = blocks(cls)[:TEST_BLOCKS]
        if len(got) < TEST_BLOCKS:
            raise RuntimeError(f"{cls}: {len(got)} usable development blocks, {TEST_BLOCKS} needed (tools/r4_fetch.py)")
        bad = check_blocks(got)
        if bad:
            raise RuntimeError(f"{cls}: beams changed since they were saved: {bad[:5]}")
    if not (BLOCKS / "arrangement_check.json").exists():
        raise RuntimeError("the arrangement check is not recorded (data/multibeam_blocks/arrangement_check.json)")


def feasible(engine, proposal):
    """A proposal whose detector takes more than half of CALL_S on one call on the synthetic block is refused before
    its test, told the seconds (the hub, 31 December 2026: R5's x0055 and x0070 each failed by one call over)."""
    import research_call_time as call_time
    block = call_time.make_r4(SYNTHETIC)
    return call_time.too_slow(engine, proposal["record"], proposal["sources"], block, SYNTHETIC_SIZE)


# --- viewpoints and assumptions ------------------------------------------------------------------
# Each cell takes one viewpoint and one assumption to question (the engine walks every pairing). R4's own: entries are
# only ever added at the end, so a cell already planned keeps its plan.
VIEWPOINTS = (
    "a radio-frequency engineer who has chased faults in multi-beam receivers",
    "a statistician who models what noise and interference do across many channels at once",
    "an astronomer who knows how a source on the sky moves through a feed array's beams",
    "someone who designs digital spectrometers and knows how their faults look",
    "a signal-processing view: what the 13 beams together say below each one's noise",
)
ASSUMPTIONS = (
    "interference from the ground reaches several beams at once",
    "a line in one beam with nothing along it in the others is from the sky",
    "a line that drifts is not the receiver's own",
    "each beam's recording machine behaves like the others",
    "what passed on one day says nothing of another day",
    "a family of lines tied by drift or spacing is one fault",
)


# --- the brief ------------------------------------------------------------------------------------

BRIEF_INTRO = """# Telling a signal from the sky from interference, with 13 beams

You are one of the proposers of SignalSearchYoke's research engine. Parkes' 13-beam receiver records 13 places on the
sky at once. Most of its recordings have no OFF look, so the usual test (a signal present when pointing at a star,
absent when pointing away) cannot be made. A transmitter on the sky is in the beam that points at it, and leaks into
the others only through their sidelobes; interference from the ground or from the telescope's own electronics usually
reaches several beams. The project's rule calls a signal "one beam" by that, and it lets far too much interference
through: on 62 scans it was measured on, 21 held a drifting pass nothing explained, where 2 were allowed. Your job is
to propose a better rule: one that keeps what a sky signal in one beam looks like and throws away what interference
in one beam looks like."""

BRIEF_DATA = """A block is one scan's 3.5 MHz of the band in all 13 beams at once: 19 spectra about 15 s apart, 1,048,576
channels of 3.338 Hz each, power only. The scans are of the Galactic plane survey (2018 to 2019), in the upper (1,440
MHz) or the lower (1,280 MHz) half of the band, the two classes of block. Beam 1 is at the centre, 2 to 7 in an inner
ring 29.09 arcminutes out, 8 to 13 in an outer ring 50.76 out; each beam is 14 arcminutes wide; the published coma lobe
is -17 dB for the inner ring and -14 dB for the outer. The control arrangements are the 13 beams together reversed in
time, mirrored in frequency, or both, relative to the block's own arrangement, which may itself be any of the four:
nothing in a view says which.

What is known of the interference that passes the rule: beam 12's upper half, recorded on one machine (blc27), has more
than its share; slow drifts of two channels in 300 s recur at 1321.366 MHz on three days in beams 11 and 13; lines a
whole number of kilohertz apart that drift together (one unsteady clock and its multiples); and interference that
reaches every beam at 3 or 4 times the noise, too weak to show in any one."""

BRIEF_CODE = """signal.py defines `plant(view, rng, strength)`. `view` is a dict: "beams" {1..13: numpy float32 array, shape
(19, 1048576), raw power with the band's shape in it}, "fch1" (MHz of channel 0), "foff" (MHz a channel), "tsamp" (s),
"tstart" (MJD), "receiver" {beam: (arcminutes from the centre, degrees round)} and "noise_jy" {beam: system noise}.
Plant a signal from the sky in one beam: what a transmitter at the field would put in the beam that points at it, with
what that beam's neighbours would pick up of it through their sidelobes (at most the published coma lobe: 4% of its
strength in an inner beam, 8% in an outer one, scaled by the beams' noise). Choose a kind you think the project's rule
throws away. Change view["beams"][b] in place (a new array in its place is refused). Return a list of 1-50 dicts, each
{"beam": b, "frequency_mhz": f} or {"beam": b, "band": [lo, hi]} (MHz, at most 0.01 MHz wide), the beam it is in and
where. Nine tenths of what you change, in all beams together, must lie in the bands you name.

detector.py defines `detect(view)`: the same dict (nothing about any signal; perhaps a control arrangement),
returning a list of up to 1000 {"beam": b, "frequency_mhz": f, "score": s}, higher score more confident that a signal
from the sky is in beam b there. A detection counts on a planted signal when it names its beam and its frequency lies
in its band (20 channels either side).

Your detector is judged on your planting and, before anything counts, on the project's own one-beam planting, which
you do not see: sky signals of several kinds (plain, level, curved, sent half the time, at a beam's half-power edge,
five in a row from one source), each in one beam with each other beam's sidelobe leak. The project's searching
(searching.search(spectra, foff, tsamp, fch1, sk=False) finds drifting lines), onoff and multibeam_rule (the project's
rule: verdict, passes, in_other_beams_added, family, shares, plant) may be imported.

You cannot run code here, and you reply once, with no second turn: that one reply must hold the complete answer.
Unless your task below is to criticise a hypothesis (a critic may search the web), you have no tools at all: do not
write tool calls or shell commands, and do not report test results. Nothing you write is executed before your answer
is read."""

BRIEF_GOOD = """Not the project's rule again with other numbers: it has been tuned by hand three times and failed each time
on scans it had not seen. Something about what interference in one beam is (a receiver chain's own families of lines,
how a machine's faults recur, what the other beams show below the noise, what a line's shape over time says) or about
what a sky signal must look like across 13 beams, with a reason it might hold. Odd ideas are wanted if they can be
tested here.

One gap is known. Checked on one development block with 15 of the project's plants, the project's rule found none of
the five "five in a row" signals at strength 300, though it found all the others: its family rule ties lines from one
source together as one fault and throws them all away. At strength 30 it also missed the signal sent half the time and
the one at a beam's edge. A rule that keeps a sky source's several lines while still throwing away a receiver's families
is one thing to aim at.

That gap is now measured, so a hypothesis spent on it adds nothing new. The first two live hypotheses (28 December 2026)
each planted a sky source's several lines, and the project's rule found none of them even at strength 300, as it was
built to. A gap on a planting of that kind shows only this known blind spot. A hypothesis is judged on the project's
reference signals as well, where the rule already finds about two thirds at strength 300: that is where a better rule
has to show itself. Aim at something else the rule may miss or wrongly keep.

A second blind spot is measured too: a line a few kHz wide. x0005 (31 December 2026) planted one sky emitter with a
kHz-wide line. At strength 300 the project's rule found it in 0.05 of upper blocks and none of lower blocks, where
x0005's detector found 0.95 and 1.0. Yet on the reference signals x0005's detector found fewer than the rule. A gap
on a wide line, like one on several lines, shows only a known blind spot. The point is still a gap on the reference
signals.

A detector built on a witness, keeping a line when another beam or line backs it up (x0002, "the sky leaves a
witness; a chain does not", and x0003 after it), has to limit how many hits one band or one block can give. x0002's
99 hits on the plain data were steady interference: 75 of them in one block, in beams 11 and 1 between 1312.8 and
1313.6 MHz, the same count in every arrangement. Cap the hits a band or block can give, and report each place
once, so that one interferer counts once, not many times."""
