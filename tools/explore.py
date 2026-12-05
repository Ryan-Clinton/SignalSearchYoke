"""The exploration engine (docs/research/exploration-engine.md): models
propose what a signal, or a sign of technology, might be, and every
proposal is tested the same way on the archive's own data.

A hypothesis is a record of one of three kinds:

- "signal": an idea and two pieces of code. signal.py, `plant(looks, rng,
  strength)`, puts one such signal into the six looks (each a dict:
  "spectra", the raw power, 16 spectra by about a million channels,
  float32; "fch1", "foff" (MHz), "tsamp" (s), "tstart" (MJD), "position"
  0-5, "on") and returns where: a list of {"frequency_mhz": f} or {"band":
  [lo, hi]} (MHz, at most 100 kHz wide). detector.py, `detect(looks)`: the
  same six looks and nothing about what was planted; returns
  [{"frequency_mhz": f, "score": s}, ...].
- "observation": measure.py, `measure(looks)`, one number from the plain
  looks; nothing is planted. Its result is the number on the true order
  less its mean over wrong choices of ON looks, with an interval.
- "reasoning": no code. Its critic can make it "argued" or "argued
  against", never "supported": a critic agreeing is not evidence. It is
  supported only once made a computation the engine runs, a new record.

A signal hypothesis goes through stages, each recorded, a failure with
its stage:

1. clean: TEST_BLOCKS clean cached blocks, each in a sandboxed worker of
   its own (tools/explore_worker.py). The detector on the plain looks with
   wrong choices of ON looks (CONTROLS a block) sets its threshold: the
   score at most 0.1 of those runs a block pass. At each strength the
   signal is planted; the worker runs this project's search and cadence
   test on the planted looks (a candidate on it?) and the detector (over
   its threshold on it?). A signal either finds on the plain looks already
   is not counted. The pipeline is compared at the same false rate: its
   cut is the lowest of the worker's CUTS at which its own candidates on
   the same wrong choices pass at most 0.1 a block (the production cut,
   10, if none does). The gap, against this project's pipeline: a strength
   at which the detector finds at least half and the pipeline at most a
   fifth.
2. crowded: the same on HIP 17147's crowded cached blocks, with their own
   threshold and pipeline cut.
3. independent: another model writes its own signal.py from the idea's
   words alone; the gap counts only at strengths where the detector also
   finds that version and the pipeline does not.
4. search: with a counted gap, the detector on the cached blocks' plain
   looks in true order, each class with its own stage's threshold: clean
   blocks at the clean threshold, crowded blocks only if the crowded stage
   showed a gap, at its threshold. What passes is a lead, exploratory.

Every test and search goes in data/explore/ledger.jsonl with its
threshold and its control false rates, each with the Poisson 95% upper
bound: the control runs with anything over the threshold, the false
detections over it in all, and the true order's own count over it (the
work a search would make), for the detector and the pipeline alike.
Each detector with a gap is also run on the planted signals of up to three
earlier hypotheses (data/explore/cross.json). Results are measures kept
apart (gap, crowded gap, independent gap, the critic's plausibility 1-5
and prior-art verdict, the proposer's checked lessons): nothing ranks the
register by a combined score.

Requests (run) rotate strictly through their kinds (new, mutate,
explain-observation, combine, explain, revisit), viewpoints and assumptions
to break; they alternate between carrying the register and its lessons and
carrying neither. Two kinds answer questions queued in
data/explore/questions.jsonl: "explain", asked when a cross-test finds a
detector recovering another hypothesis's signal (at least half, where the
pipeline finds at most a fifth): why do they share a property?; and
"explain-observation", asked of something in the data nothing explains (to
start, the store's unconfirmed events in the KIC 8462852 session; then any
search's leads). Either kind with no open question is a new request. A dry run is
the default; --live needs `discovery.py check` passed.

    python tools/explore.py seed                     the hand-made hypotheses (tools/explore_seeds), tested
    python tools/explore.py test DIR [--blocks N]    one hypothesis folder tested (stages done before are reused)
    python tools/explore.py run [--live] [--generator claude|api|manual] [--hypotheses N]
    python tools/explore.py collect                  answers saved in data/explore/inbox, taken in
    python tools/explore.py register                 the register in short
"""
import argparse
import hashlib
import itertools
import json
import math
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import yoke  # noqa: E402

OUT = yoke.DATA / "explore"
REGISTER = OUT / "register.jsonl"
LEDGER = OUT / "ledger.jsonl"
CROSS = OUT / "cross.json"
QUESTIONS = OUT / "questions.jsonl"
SURPRISE_DETECTOR, SURPRISE_PIPELINE = 0.5, 0.2      # a cross-test this good, on a signal the pipeline misses, asks why
HYP = OUT / "hypotheses"
INBOX = OUT / "inbox"
NOTES = OUT / "notes"
SEEDS = ROOT / "tools" / "explore_seeds"
STRENGTHS = (0.3, 1.2, 4.8, 19.0, 75.0, 300.0)
TEST_BLOCKS = 10
CROWDED_TARGET = "HIP17147"
STAGE_FORMAT = 2        # what a block's stored results hold (see measured_by)
MEASURING = ("tools/explore_worker.py", "searching.py", "onoff.py")   # the code that makes a block's results
PRODUCTION_CUT = "10.0"
CROSS_BLOCKS, CROSS_MAX = 3, 3
CONTROLS = 4            # wrong ON choices a block, for the detector's threshold
RATE = 0.1              # control runs a block allowed over the threshold
GAP_DETECTOR, GAP_CONVENTIONAL = 0.5, 0.2
GAP_AGAINST = "this project's pipeline (searching.search and onoff.judge)"
STARTUP_S = 3600        # loading and flattening a crowded block's six looks on a busy machine
CALL_S = 120            # each child (one plant, one detect, one measure)
OP_S = 3600             # one trial: the plant, the searches of the changed looks, the detector
MAX_LEADS = 200
CRITIC_EVERY = 4
RECORDS = {"signal": (("signal", "plant"), ("detector", "detect")), "observation": (("measure", "measure"),),
           "reasoning": ()}
KINDS = ("new", "mutate", "explain-observation", "new", "combine", "explain", "new", "revisit")
VIEWPOINTS = ("information theory", "radar", "telecommunications engineering", "cryptography",
              "statistical mechanics", "astrophysics and plasma physics", "evolutionary biology", "game theory",
              "the history of SETI (proposals made and never tested)", "an engineer asked 'what would I build?'",
              "no field at all: what nobody would think to look for")
ASSUMPTIONS = ("the signal is narrowband", "its drift is linear", "it is in the ON looks and not the OFF looks",
               "it is steady through the cadence", "each event stands alone", "power is the evidence",
               "communication is the purpose", "it sits where the processing looks")


def measured_by():
    """The fingerprint of what a block's stored results depend on besides the hypothesis's own code and the
    blocks: the worker, the search and the cadence test it runs, the strengths, the control choices and the
    format. A stage stored under another fingerprint is run again."""
    code = "".join((ROOT / f).read_text(encoding="utf-8") for f in MEASURING)
    return _sha(json.dumps([code, list(STRENGTHS), _controls(), STAGE_FORMAT]))


def tested_by():
    """measured_by and this file (how stored results are turned into thresholds, shares and gaps): a register row
    of another fingerprint is out of date; testing it again reuses its stored stages."""
    return _sha(measured_by() + Path(__file__).read_text(encoding="utf-8"))


def blocks_sha(blocks):
    """The fingerprint of the blocks' stored records (block.json: headers and the search's hits on the looks)."""
    d = _discovery()
    return _sha("".join((d._dir(t, k) / "block.json").read_text(encoding="utf-8") for t, k in blocks))


def _sha(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def _now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def poisson_upper(k, cl=0.95):
    """The one-sided upper bound on a Poisson mean, k events seen."""
    def cdf(lam):               # summed in logs: exp(-lam) is 0 in floats past lam of about 745
        if lam <= 0:
            return 1.0
        logs = [-lam + i * math.log(lam) - math.lgamma(i + 1) for i in range(k + 1)]
        top = max(logs)
        return math.exp(top) * sum(math.exp(x - top) for x in logs)
    lo, hi = 0.0, k + 10 + 10 * math.sqrt(k + 1)
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cdf(mid) > 1 - cl else (lo, mid)
    return round(hi, 4)


# --- the cached blocks ----------------------------------------------------------

def _discovery():
    import discovery
    return discovery


def cached_blocks(cls=None, target=None):
    """(target, block) of every cached development block, of `cls` and `target` if given, in plan order."""
    d = _discovery()
    out = []
    for t, p in d._plans().items():
        for k, c in sorted(p["blocks"].items(), key=lambda x: int(x[0])):
            folder = d._dir(t, int(k))
            if (cls is None or c == cls) and (target is None or t == target) and (folder / "look5.npy").exists() \
                    and (folder / "block.json").exists():
                out.append((t, int(k)))
    return out


def _controls():
    """CONTROLS wrong choices of ON looks, spread over the 19."""
    wrong = [c for c in itertools.combinations(range(6), 3) if c != (0, 2, 4)]
    return [wrong[i * len(wrong) // CONTROLS] for i in range(CONTROLS)]


def _arranged(ons):
    offs = [j for j in range(6) if j not in ons]
    return [x for pair in zip(ons, offs) for x in pair]


def _tstarts(target, k):
    heads = json.loads((_discovery()._dir(target, k) / "block.json").read_text(encoding="utf-8"))["headers"]
    return sorted(h["tstart"] for h in heads)


# --- the sandboxed worker ---------------------------------------------------------

class Failed(Exception):
    pass


class Worker:
    """tools/explore_worker.py on one block, in WSL namespaces of its own (as discovery.Sandbox).
    `sources`: {"signal": ..., "detector": ..., "measure": ...}, any of them."""

    def __init__(self, sources, folder, timeout_s=CALL_S, mem_gb=6):
        d = _discovery()
        import matched
        worker = matched._wsl_path(ROOT / "tools" / "explore_worker.py")
        cmd = ["wsl.exe", "-d", d.JUDGE_DISTRO, "--exec", "bash", "-c",
               f'exec unshare --user --map-root-user --net --mount --pid --fork --mount-proc {d.JUDGE_PYTHON} -I "$0"',
               worker]
        OUT.mkdir(parents=True, exist_ok=True)
        self.err = open(OUT / "worker.err", "a", encoding="utf-8")
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.err, text=True,
                                  encoding="utf-8")
        self._send(dict(sources, project=matched._wsl_path(ROOT), block=matched._wsl_path(folder),
                        timeout_s=timeout_s, mem_gb=mem_gb))
        got = self._read(STARTUP_S)
        if not got.get("ready"):
            self.close()
            raise Failed(got.get("error") or "the worker did not start")

    def _send(self, obj):
        self.p.stdin.write(json.dumps(obj) + "\n")
        self.p.stdin.flush()

    def _read(self, timeout_s):
        box = []
        reader = threading.Thread(target=lambda: box.append(self.p.stdout.readline()), daemon=True)
        reader.start()
        reader.join(timeout_s)
        if reader.is_alive():
            self.p.kill()
            raise Failed("the worker did not answer in time")
        if not box or not box[0]:
            raise Failed(f"the worker ended (see {OUT / 'worker.err'})")
        return json.loads(box[0])

    def ask(self, req):
        self._send(req)
        got = self._read(OP_S)
        if "error" in got:
            raise Failed(got["error"])
        return got

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=30)
        except Exception:
            self.p.kill()
        self.err.close()


# --- the measurements ---------------------------------------------------------------

def _seed_of(hid, target, k, i):
    return int(hashlib.sha256(f"{hid}:{target}:{k}:{i}".encode()).hexdigest()[:12], 16)


def _block_tests(sources, hid, target, k, say):
    """One block: the detector's true-order and control runs, and a trial at each strength."""
    d = _discovery()
    t0 = time.monotonic()
    w = Worker(sources, d._dir(target, k))
    try:
        ts = _tstarts(target, k)
        plain = w.ask({"op": "detect", "order": list(range(6)), "tstarts": ts})
        runs = [w.ask({"op": "detect", "order": _arranged(c), "tstarts": ts}) for c in _controls()]
        pipe_plain = w.ask({"op": "pipeline", "order": list(range(6)), "tstarts": ts})["candidates"]
        pipe_controls = [w.ask({"op": "pipeline", "order": _arranged(c), "tstarts": ts})["candidates"]
                         for c in _controls()]
        trials = [w.ask({"op": "trial", "strength": s, "seed": _seed_of(hid, target, k, i)})
                  for i, s in enumerate(STRENGTHS)]
    finally:
        w.close()
    say(f"  {hid} {target} block {k}: {time.monotonic() - t0:.0f} s", flush=True)
    return {"target": target, "block": k, "plain": plain["detections"], "controls": [r["max_score"] for r in runs],
            "control_scores": [[d_["score"] for d_ in r["detections"]] for r in runs],
            "pipeline_plain": pipe_plain, "pipeline_controls": pipe_controls, "trials": trials,
            "seconds": round(time.monotonic() - t0, 1)}


def _block_measures(sources, target, k, say):
    """One block: an observation's number on the true order and on the control orders."""
    d = _discovery()
    w = Worker(sources, d._dir(target, k))
    try:
        ts = _tstarts(target, k)
        real = w.ask({"op": "measure", "order": list(range(6)), "tstarts": ts})["value"]
        controls = [w.ask({"op": "measure", "order": _arranged(c), "tstarts": ts})["value"] for c in _controls()]
    finally:
        w.close()
    say(f"  {target} block {k}: measured", flush=True)
    return {"target": target, "block": k, "real": real, "controls": controls}


def threshold(control_scores, n_blocks):
    """The score over which at most RATE a block of the control runs go (strictly over)."""
    allowed = int(math.floor(RATE * n_blocks + 1e-9))
    s = sorted((x if x is not None else -math.inf for x in control_scores), reverse=True)
    return s[allowed] if allowed < len(s) else -math.inf


def pipeline_cut(blocks):
    """The pipeline's cut at the detector's false rate: the lowest cut at which at most RATE a block of its control
    runs (the same wrong choices) give a candidate. (cut, matched): the production cut and False if none does,
    None if the blocks hold no pipeline controls, and "at the lowest cut tried" if that is the cut (a lower one
    might also have passed)."""
    runs = [r for b in blocks for r in b.get("pipeline_controls") or []]
    if not runs:
        return PRODUCTION_CUT, None
    allowed = int(math.floor(RATE * len(blocks) + 1e-9))
    ok = [c for c in runs[0] if sum(1 for r in runs if r[c] > 0) <= allowed]
    if not ok:
        return PRODUCTION_CUT, False
    low = min(ok, key=float)
    return low, ("at the lowest cut tried" if low == min(runs[0], key=float) else True)


def _conv(trial, cut):
    return trial.get("conventional_at", {}).get(cut, trial["conventional"]) if cut else trial["conventional"]


def shares(blocks, thr, cut=None):
    """{strength: (pipeline share, detector share, signals)} over the blocks' trials; the pipeline at `cut` (the
    production cut if not given)."""
    out = {}
    for i, s in enumerate(STRENGTHS):
        conv = det = n = 0
        for b in blocks:
            t = b["trials"][i]
            n += t["signals"]
            conv += sum(_conv(t, cut))
            plain_over = [x["frequency_mhz"] for x in b["plain"] if x["score"] > thr]
            for band, best in zip(t["bands"], t["detector_best"]):
                if best is not None and best > thr and not any(band[0] <= f <= band[1] for f in plain_over):
                    det += 1
        out[s] = (round(conv / max(1, n), 4), round(det / max(1, n), 4), n)
    return out


def gap(sh):
    return [s for s, (c, d_, _) in sh.items() if d_ >= GAP_DETECTOR and c <= GAP_CONVENTIONAL]


def interval(values, seed=0, n=2000):
    """The mean and a bootstrap 95% interval."""
    v = np.asarray(values, float)
    if len(v) < 2:
        return float(v.mean()) if len(v) else None, None
    rng = np.random.default_rng(seed)
    means = v[rng.integers(0, len(v), (n, len(v)))].mean(axis=1)
    return round(float(v.mean()), 6), [round(float(x), 6) for x in np.percentile(means, [2.5, 97.5])]


def _ledger(hid, stage, **row):
    _append(LEDGER, {"id": hid, "stage": stage, "utc": _now(), **row})


def _rate(k, n_blocks):
    return {"count": k, "per_block": round(k / max(1, n_blocks), 4),
            "per_block_upper95": round(poisson_upper(k) / max(1, n_blocks), 4)}


def _control_rate(blocks, thr):
    """The detector's control false rates at `thr`, kept apart: control runs with anything over it, false
    detections over it in all, and the true order's own count over it (the work a search would make)."""
    n = len(blocks)
    scores = [x for b in blocks for x in b["controls"]]
    k = sum(1 for x in scores if x is not None and x > thr)
    out = {"control_runs": len(scores), "over_threshold": k, "per_block": round(k / max(1, n), 4),
           "per_block_upper95": round(poisson_upper(k) / max(1, n), 4),
           "note": "in-sample: the threshold was set on these runs"}
    if all("control_scores" in b for b in blocks):
        out["false_detections"] = _rate(sum(1 for b in blocks for r in b["control_scores"] for x in r if x > thr), n)
        out["true_order_over"] = _rate(sum(1 for b in blocks for x in b["plain"] if x["score"] > thr), n)
    return out


def _pipeline_rate(blocks, cut, matched_):
    """The pipeline's control false rates at `cut`, as the detector's."""
    if matched_ is None:
        return {"cut": float(cut), "matched": None, "note": "no pipeline controls in these blocks' results"}
    n = len(blocks)
    runs = [r for b in blocks for r in b["pipeline_controls"]]
    k = sum(1 for r in runs if r[cut] > 0)
    return {"cut": float(cut), "matched": matched_, "control_runs": len(runs), "with_candidates": k,
            "per_block": round(k / max(1, n), 4), "per_block_upper95": round(poisson_upper(k) / max(1, n), 4),
            "false_candidates": _rate(sum(r[cut] for r in runs), n),
            "true_order_candidates": _rate(sum(b["pipeline_plain"][cut] for b in blocks), n)}


# --- the stages -----------------------------------------------------------------------

def _cached(folder, stage, key, fn):
    """A stage's result, reused when its code and blocks are the same as last time. The key is compared as JSON
    gives it back (tuples become lists)."""
    key = json.loads(json.dumps(key))
    path = Path(folder) / "stages" / f"{stage}.json"
    if path.exists():
        got = json.loads(path.read_text(encoding="utf-8"))
        if got.get("key") == key:
            return got["result"]
    result = fn()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"key": key, "result": result}), encoding="utf-8")
    return result


def _signal_stage(name, folder, hid, sources, blocks, say, workers, thr=None):
    """Planting and detection on `blocks`: the threshold (from these blocks' controls unless given), the
    shares and the gap; recorded in the ledger."""
    key = [_sha(sources["signal"]), _sha(sources["detector"]), blocks, blocks_sha(blocks), thr, measured_by()]

    def run_():
        with ThreadPoolExecutor(max_workers=workers) as pool:
            return list(pool.map(lambda tk: _block_tests(sources, hid, *tk, say), blocks))
    done = _cached(folder, name, key, run_)
    controls = [x for b in done for x in b["controls"]]
    t = threshold(controls, len(done)) if thr is None else thr
    cut, matched_ = pipeline_cut(done)
    sh = shares(done, t, cut)
    prod = shares(done, t, PRODUCTION_CUT)
    g = gap(sh)
    out = {"blocks": [[b["target"], b["block"]] for b in done], "threshold": t if t > -math.inf else None,
           "by_strength": {str(s): {"pipeline": c, "pipeline_production_cut": prod[s][0], "detector": d_,
                                    "signals": n} for s, (c, d_, n) in sh.items()},
           "gap": g, "false_rate": _control_rate(done, t), "pipeline": _pipeline_rate(done, cut, matched_),
           "cost": {"block_seconds": [b["seconds"] for b in done],
                    "search_s": round(sum(tr["cost"].get("search_s", 0) for b in done for tr in b["trials"]), 1),
                    "child_cpu_s": round(sum(tr["cost"][k].get("cpu_s", 0) for b in done for tr in b["trials"]
                                             for k in ("plant", "detect")), 1)}}
    _ledger(hid, name, blocks=out["blocks"], threshold=out["threshold"], gap=g, gap_against=GAP_AGAINST,
            false_rate=out["false_rate"], pipeline=out["pipeline"])
    return out, done


def _observation_stage(name, folder, hid, sources, blocks, say, workers):
    key = [_sha(sources["measure"]), blocks, blocks_sha(blocks), measured_by()]

    def run_():
        with ThreadPoolExecutor(max_workers=workers) as pool:
            return list(pool.map(lambda tk: _block_measures(sources, *tk, say), blocks))
    done = _cached(folder, name, key, run_)
    diffs = [b["real"] - float(np.mean(b["controls"])) for b in done]
    mean, ci = interval(diffs)
    out = {"blocks": [[b["target"], b["block"]] for b in done], "real_minus_controls": mean, "interval95": ci,
           "differs": bool(ci and (ci[0] > 0 or ci[1] < 0))}
    _ledger(hid, name, blocks=out["blocks"], real_minus_controls=mean, interval95=ci, controls=CONTROLS)
    return out


def _read_sources(folder, record):
    folder = Path(folder)
    return {role: (folder / f"{role}.py").read_text(encoding="utf-8") for role, _ in RECORDS[record]}


def test_hypothesis(folder, say=print, n_blocks=TEST_BLOCKS, workers=2, search=True):
    """A hypothesis folder (idea.json and its code) taken through its stages; its row added to the register.
    Stages done before with the same code and blocks are reused."""
    folder = Path(folder)
    idea = json.loads((folder / "idea.json").read_text(encoding="utf-8"))
    record = idea.get("record", "signal")
    hid = folder.name
    row = {"id": hid, "utc": _now(), "record": record, "idea": idea, "folder": str(folder), "stages": {},
           "gap_against": GAP_AGAINST, "format": STAGE_FORMAT, "measured_by": measured_by(),
           "tested_by": tested_by()}
    t0 = time.monotonic()
    stage = "start"
    try:
        if record not in RECORDS:
            raise Failed(f"unknown record kind {record!r}")
        sources = _read_sources(folder, record)
        row["shas"] = {r: _sha(s) for r, s in sources.items()}
        clean = cached_blocks("clean")[:n_blocks]
        crowded = cached_blocks("crowded", CROWDED_TARGET)[:n_blocks]
        if record == "reasoning":
            row["outcome"] = "unjudged"         # argued or argued against, by its critic; never supported
        elif record == "observation":
            stage = "clean"
            if not clean:
                raise Failed("no clean cached blocks")
            row["stages"]["clean"] = _observation_stage("clean", folder, hid, sources, clean, say, workers)
            stage = "crowded"
            if crowded:
                row["stages"]["crowded"] = _observation_stage("crowded", folder, hid, sources, crowded, say, workers)
            row["outcome"] = "real differs from controls" if row["stages"]["clean"]["differs"] else \
                "no difference from controls"
        else:
            stage = "clean"
            if not clean:
                raise Failed("no clean cached blocks")
            st, done = _signal_stage("clean", folder, hid, sources, clean, say, workers)
            row["stages"]["clean"] = st
            if not st["gap"]:
                row["outcome"] = "no gap"
            else:
                thr = st["threshold"] if st["threshold"] is not None else -math.inf
                stage = "crowded"
                thrs = {"clean": thr}
                if crowded:
                    cst = _signal_stage("crowded", folder, hid, sources, crowded, say, workers)[0]
                    row["stages"]["crowded"] = cst
                    if cst["gap"] and cst["threshold"] is not None:
                        thrs["crowded"] = cst["threshold"]
                stage = "independent"
                ind = folder / "signal_independent.py"
                if ind.exists():
                    alt = dict(sources, signal=ind.read_text(encoding="utf-8"))
                    st2 = _signal_stage("independent", folder, hid + ":independent", alt, clean, say, workers, thr)[0]
                    counted = [s for s in st["gap"] if s in st2["gap"]]
                    row["stages"]["independent"] = dict(st2, counted_gap=counted, signal_sha=_sha(alt["signal"]))
                else:
                    counted = None
                    row["stages"]["independent"] = {"status": "pending: no independent signal.py yet"}
                stage = "cross"
                row["cross"] = cross_tests(hid, sources, thr, say, workers)
                if counted is None:
                    row["outcome"] = "gap, awaiting an independent version"
                elif not counted:
                    row["outcome"] = "gap not confirmed by the independent version"
                elif search:
                    stage = "search"
                    row["stages"]["search"] = search_blocks(hid, sources, thrs, done, say, workers)
                    row["outcome"] = "gap, leads (exploratory)" if row["stages"]["search"]["n_leads"] else \
                        "gap, nothing over the threshold"
                else:
                    row["outcome"] = "gap, not searched"
    except Failed as e:
        row.update({"outcome": "failed", "failed_stage": stage, "error": str(e)[-2000:]})
    row["measures"] = measures(row)
    row["seconds"] = round(time.monotonic() - t0)
    _append(REGISTER, row)
    (folder / "result.json").write_text(json.dumps(row, indent=1), encoding="utf-8")
    say(f"{hid}: {row['outcome']}" + (f" (clean gap at {row['measures']['gap']})" if row["measures"].get("gap")
                                      else "") + f", {row['seconds']} s")
    return row


def measures(row):
    """The hypothesis's measures, each apart: nothing combines them."""
    st = row.get("stages", {})
    m = {"gap": st.get("clean", {}).get("gap"), "crowded_gap": st.get("crowded", {}).get("gap"),
         "independent_gap": st.get("independent", {}).get("counted_gap")}
    if "real_minus_controls" in st.get("clean", {}):
        m.update(real_minus_controls=st["clean"]["real_minus_controls"], interval95=st["clean"]["interval95"])
    return {k: v for k, v in m.items() if v is not None}


def search_blocks(hid, sources, thrs, done, say, workers=2):
    """The detector on the cached blocks' plain looks in true order (the clean stage's runs reused), each class of
    block at its own stage's threshold (`thrs`: {"clean": t, "crowded": t}); a class with no threshold there (no
    gap shown in it) is not searched. Every lead is exploratory: found with a threshold set on these data, by one
    of many hypotheses."""
    d = _discovery()
    have = {(b["target"], b["block"]): b["plain"] for b in done}
    by_class = {cls: cached_blocks(cls) for cls in ("clean", "crowded")}
    skipped = {cls: len(v) for cls, v in by_class.items() if cls not in thrs}
    todo = [(tk, thrs[cls]) for cls, v in by_class.items() if cls in thrs for tk in v]

    def one(job):
        tk, thr = job
        if tk in have:
            dets = have[tk]
        else:
            w = Worker({"detector": sources["detector"]}, d._dir(*tk))
            try:
                dets = w.ask({"op": "detect", "order": list(range(6)), "tstarts": _tstarts(*tk)})["detections"]
            finally:
                w.close()
        return [{"target": tk[0], "block": tk[1], "exploratory": True, **x} for x in dets if x["score"] > thr]
    blocks = [tk for tk, _ in todo]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        leads = sorted((x for got in pool.map(one, todo) for x in got), key=lambda x: -x["score"])
    say(f"  {hid}: searched {len(blocks)} blocks, {len(leads)} over the threshold"
        + (f"; not searched (no gap shown there): {skipped}" if skipped else ""))
    _ledger(hid, "search", blocks=len(blocks), thresholds=thrs, not_searched=skipped, leads=len(leads),
            exploratory=True)
    if leads:
        ask_question("explain-observation", f"leads:{hid}", [hid],
                     f"{hid}'s detector, at its threshold, passed {len(leads)} places in the plain looks of "
                     f"{len(blocks)} cached blocks (exploratory). The strongest: "
                     + json.dumps(leads[:20]) + ". What could they be? Propose hypotheses that would tell.",
                     {"leads": len(leads)})
    return {"blocks": len(blocks), "thresholds": thrs, "not_searched": skipped, "n_leads": len(leads),
            "leads": leads[:MAX_LEADS], "exploratory": True}


def cross_tests(hid, sources, thr, say, workers=2):
    """This detector on the planted signals of up to CROSS_MAX earlier signal hypotheses, on CROSS_BLOCKS clean
    blocks: {other: {strength: detector share}}, kept in data/explore/cross.json."""
    others = [r for r in register() if r.get("record", "signal") == "signal" and r["id"] != hid
              and r.get("outcome") != "failed" and Path(r.get("folder", "")).joinpath("signal.py").exists()]
    blocks = cached_blocks("clean")[:CROSS_BLOCKS]
    got = {}
    for r in others[-CROSS_MAX:]:
        alt = dict(sources, signal=(Path(r["folder"]) / "signal.py").read_text(encoding="utf-8"))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            done = list(pool.map(lambda tk: _block_tests(alt, f"{hid}x{r['id']}", *tk, say), blocks))
        got[r["id"]] = {str(s): {"pipeline": c, "detector": d_}
                        for s, (c, d_, _) in shares(done, thr, pipeline_cut(done)[0]).items()}
        own = r.get("stages", {}).get("clean", {}).get("by_strength", {})
        hits = [s for s, v in got[r["id"]].items() if v["detector"] >= SURPRISE_DETECTOR
                and own.get(s, {}).get("pipeline", 1.0) <= SURPRISE_PIPELINE]
        if hits:
            ask_question("explain", f"explain:{hid}:{r['id']}", [hid, r["id"]],
                         f"The detector of {hid} finds the signal of {r['id']} at strengths {hits} (shares "
                         f"{[got[r['id']][s]['detector'] for s in hits]} at its own threshold), where this project's "
                         f"pipeline finds {r['id']}'s signal in at most a fifth. Why do these share a property? "
                         "Propose the hypothesis that explains it.",
                         {"cross": got[r["id"]], "own_pipeline": own})
    if got:
        matrix = json.loads(CROSS.read_text(encoding="utf-8")) if CROSS.exists() else {}
        matrix.setdefault(hid, {}).update(got)
        CROSS.parent.mkdir(parents=True, exist_ok=True)
        CROSS.write_text(json.dumps(matrix, indent=1), encoding="utf-8")
        _ledger(hid, "cross", blocks=[list(b) for b in blocks], threshold=thr, signals=list(got))
    return got


# --- the register -------------------------------------------------------------------

def _append(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


def register():
    """One row a hypothesis: its last test, with the notes added to it since (critic, lessons) merged in."""
    if not REGISTER.exists():
        return []
    rows, notes = {}, []
    for line in REGISTER.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(line)
            if "update_of" in r:
                notes.append(r)
            else:
                rows[r["id"]] = r
    for n in notes:
        if n["update_of"] in rows:
            r = rows[n["update_of"]]
            r.setdefault("notes", {}).update({k: v for k, v in n.items() if k not in ("update_of", "utc")})
    for r in rows.values():
        if r.get("record") == "reasoning" and r.get("outcome") != "failed" and "plausibility" in r.get("notes", {}):
            # a critic agreeing is not evidence: an argument is supported only once it is made a computation the
            # engine runs (an observation or a signal), which is a new hypothesis
            r["outcome"] = "argued" if r["notes"]["plausibility"] >= 3 else "argued against"
    return list(rows.values())


def note(hid, **fields):
    _append(REGISTER, {"update_of": hid, "utc": _now(), **fields})


def register_text(rows=None):
    """Every hypothesis, one line each: its record and name, what it breaks, its outcome and measures."""
    lines = []
    for r in rows if rows is not None else register():
        i, n = r.get("idea", {}), r.get("notes", {})
        clean = r.get("stages", {}).get("clean", {}).get("by_strength", {})
        curve = ", ".join(f"{s}: pipeline {v['pipeline']}, detector {v['detector']}" for s, v in clean.items())
        lines.append(f"- {r['id']} [{r.get('record', 'signal')}, {i.get('kind', '?')}, {i.get('viewpoint', '?')}] "
                     f"{i.get('name', '')}: breaks '{i.get('assumption_broken', '?')}'. {r.get('outcome')}"
                     + (f" (at stage {r['failed_stage']}: {r.get('error', '')[-200:]})" if r.get("failed_stage")
                        else f"; error: {r['error'][-200:]}" if r.get("error") else "")
                     + "".join(f"; {k} {v}" for k, v in r.get("measures", {}).items())
                     + (f"; critic plausibility {n['plausibility']}/5, prior art: {n.get('prior_art')}"
                        if "plausibility" in n else "")
                     + (f". Clean stage by strength: {curve}" if curve else ""))
    return "\n".join(lines) or "(nothing tested yet)"


def lessons_text(rows, last=8):
    got = [(r["id"], r["notes"]["lessons"]) for r in rows if r.get("notes", {}).get("lessons_checked")]
    return "\n".join(f"- {h}: {t[:600]}" for h, t in got[-last:]) or "(none yet)"


# --- the questions: surprises and unexplained observations -----------------------------

def ask_question(kind, qid, parents, text, trigger):
    """A question queued once: kind "explain" (a cross-test surprise) or "explain-observation"."""
    if any(q["qid"] == qid for q in questions()):
        return
    _append(QUESTIONS, {"qid": qid, "kind": kind, "parents": parents, "text": text, "trigger": trigger,
                        "utc": _now()})


def questions():
    if not QUESTIONS.exists():
        return []
    return [json.loads(x) for x in QUESTIONS.read_text(encoding="utf-8").splitlines() if x.strip()]


def open_question(kind, rows):
    """The first question of `kind` no hypothesis has answered yet."""
    answered = {r.get("idea", {}).get("question") for r in rows}
    return next((q for q in questions() if q["kind"] == kind and q["qid"] not in answered), None)


def one_look_events():
    """The store's KIC 8462852 run's unconfirmed events (a hit in some ON looks, not all, none in the OFF looks),
    summarised as one unexplained observation and queued."""
    import sqlite3
    path = yoke.DATA / "ssy.sqlite"
    if not path.exists():
        return None
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    rows = con.execute("SELECT session, block_idx, f_start_mhz, drift_hz_s, snr, off_snr_max, looks FROM events "
                       "WHERE label = 'unconfirmed' AND superseded_run IS NULL AND session = 'AGBT17A_999_68'"
                       ).fetchall()
    con.close()
    if not rows:
        return None
    ev = []
    for session, blk, f, drift, snr, off, looks in rows:
        seen = [x["position"] for x in json.loads(looks) if x.get("on") and x.get("seen")]
        ev.append({"block": blk, "frequency_mhz": round(f, 6), "drift_hz_s": drift, "snr": snr,
                   "off_snr_max": off, "on_looks_seen": seen})
    f = np.array([e["frequency_mhz"] for e in ev])
    hist = {f"{int(lo)}-{int(lo) + 100} MHz": int(((f >= lo) & (f < lo + 100)).sum())
            for lo in range(int(f.min() // 100 * 100), int(f.max()) + 1, 100)}
    q = lambda key: [round(float(x), 3) for x in np.percentile([e[key] or 0 for e in ev], [5, 25, 50, 75, 95])]
    summary = {"events": len(ev), "session": "AGBT17A_999_68 (KIC 8462852, 2017)",
               "seen_in_one_on_look": sum(len(e["on_looks_seen"]) == 1 for e in ev),
               "seen_in_two_on_looks": sum(len(e["on_looks_seen"]) == 2 for e in ev),
               "by_frequency": {k: v for k, v in hist.items() if v},
               "drift_hz_s_percentiles_5_25_50_75_95": q("drift_hz_s"), "snr_percentiles": q("snr"),
               "off_snr_max_percentiles": q("off_snr_max"),
               "strongest_40": sorted(ev, key=lambda e: -e["snr"])[:40]}
    ask_question("explain-observation", "one-look-events:AGBT17A_999_68", [],
                 "This project's search found these events in the KIC 8462852 session: a narrowband hit at the cut "
                 "(S/N 10) in one or two of the three ON looks, nothing in the OFF looks, and no track in the other "
                 "ON look(s), so the cadence test calls them unconfirmed rather than candidates or interference. "
                 "Nothing has explained them. Summary:\n\n" + json.dumps(summary, indent=1)
                 + "\n\nPropose a hypothesis that would explain some of them (instrumental, astrophysical, "
                 "technological, or a property of the search), as something the engine can test.", summary)
    return summary


# --- requests to a model ---------------------------------------------------------------

BRIEF = """# Proposing a signal nobody has looked for

You are one of the proposers of SignalSearchYoke's exploration engine. Nobody knows what an
intelligent signal looks like. Radio SETI has searched mostly for one kind: a steady narrowband
tone, drifting in a straight line, present when the telescope points at a star (the ON looks) and
absent when it points away (the OFF looks). Testing any other idea used to cost too much; here it
costs nothing but machine time, so every inkling can be tried. Your job is to propose one idea of
what such a signal, or a sign of technology, could look like in these data, and how to test it.

## The data

A block is six looks at one star in the order ON, OFF, ON, OFF, ON, OFF, each about 5 minutes, the
whole about 27 minutes (Green Bank Telescope, Breakthrough Listen's public data). Each look is 16
spectra 18.25 s apart, over one coarse channel of 1,048,575 channels of 2.79 Hz (about 2.9 MHz).
Power only: there is no phase. The sessions used are KIC 8462852 at 1.1-2.7 GHz (2017) and HIP 17147
at L band (2016, crowded with interference).

## Three kinds of proposal

- "signal": code that plants your signal and code that detects it. The engine plants it at
  strengths 0.3 to 300 (in your units: make 10 roughly 'just detectable to a good detector') in
  clean blocks, runs this project's narrowband search and ON-OFF cadence test on them (comparable
  to the field's) and your detector, which knows nothing of what was planted; your detector's
  threshold is set on plain looks with wrong choices of ON looks (at most 0.1 false a block). A
  gap is a strength where your detector finds at least half and this project's pipeline at most a
  fifth. With a gap, the same is done on crowded blocks; another model then writes its own version
  of your signal from your words alone (so write the idea precisely), and the gap counts only if
  your detector finds that version too; then your detector searches all the real data, and what it
  finds is an exploratory lead.
- "observation": code that measures one number on the plain looks, nothing planted, for a
  property of real data you think worth knowing; the result is that number on the true ON/OFF
  order less its mean over wrong orders, with an interval.
- "reasoning": no code: an argument, judged by a critic. It can be argued, never supported: to be
  supported it must become a signal or an observation the engine runs.

All outcomes are kept, and later proposers read them. A detector that fires everywhere gets a high
threshold and finds nothing; a signal the pipeline finds too shows no gap.

## The code

signal.py defines `plant(looks, rng, strength)`. `looks` is a list of six dicts: "spectra" (numpy
float32, shape (16, n_channels), raw power with the instrument's band shape in it), "fch1" (MHz of
channel 0), "foff" (MHz a channel, negative), "tsamp" (s), "tstart" (MJD), "position" (0-5), "on"
(bool). Change looks[j]["spectra"] in place or replace it with an array of the same shape. `rng` is a
numpy Generator. Return a list of 1-50 dicts, each {"frequency_mhz": f} or {"band": [lo, hi]} (MHz,
at most 0.1 MHz wide), saying where each signal you planted is.

detector.py defines `detect(looks)`: the same six dicts (read-only spectra, nothing about any
signal), returning a list of up to 1000 {"frequency_mhz": f, "score": s}, higher score more
confident. A detection counts on a planted signal when its frequency lies in that signal's band.

measure.py defines `measure(looks)`: the same six dicts, returning one finite number.

Each call has 120 s of CPU and 6 GB. Imports allowed: math, itertools, collections, functools, heapq,
statistics, dataclasses, typing, bisect, numpy, and this project's searching (its flatten(spectra)
takes the band shape out) and onoff. No files, no network, no state kept between calls.

## What makes a good proposal

Not a better narrowband detector: the field has many. Something the conventional search would not
see or would throw away, with a reason it might be real (physics, engineering, information theory,
biology, anything), honest about prior work you know of. Ideas that are odd, unfashionable or that
an expert would dismiss are wanted, if they can be tested here.
"""

FORMAT = """
## Your answer

First a JSON block:

```json
{"record": "signal, observation or reasoning", "name": "a few words",
 "idea": "what the signal or property is, precisely enough for someone else to write the code from it",
 "assumption_broken": "which assumption of the conventional search it breaks",
 "why_real": "why something might produce it", "prior_art": "what you know of that is close, or 'none known'",
 "strength_unit": "for a signal: what strength 1 means"}
```

then, each whole: for a signal, a ```python signal block and a ```python detector block; for an
observation, a ```python measure block; for reasoning, the argument in plain text.
"""


def extract(answer):
    """(idea dict, {role: source}) from an answer; a str saying what is missing if not."""
    idea = re.findall(r"```json\s*\n(.*?)```", answer, flags=re.S)
    if not idea:
        return "the answer needs a ```json block"
    try:
        got = json.loads(idea[0])
    except ValueError as e:
        return f"the JSON block does not parse: {e}"
    if not isinstance(got, dict):
        return "the JSON block is not an object"
    record = str(got.get("record", "signal")).strip().lower()
    if record not in RECORDS:
        return f"unknown record kind {record!r}: signal, observation or reasoning"
    got["record"] = record
    files = {}
    for role, _ in RECORDS[record]:
        found = re.findall(rf"```python[ \t]+{role}[^\n]*\n(.*?)```", answer, flags=re.S)
        if not found:
            return f"a {record} needs a ```python {role} block"
        files[role] = found[-1]
    if record == "reasoning":
        got["argument"] = re.sub(r"```json\s*\n.*?```", "", answer, count=1, flags=re.S).strip()[:20000]
    return got, files


def guarded(files):
    import evolve
    needs = {role: fn for r in RECORDS.values() for role, fn in r}
    return [f"{role}: {p}" for role, src in files.items() for p in evolve.guard(src, needs[role])]


def plan_request(n, rows=None):
    """(kind, viewpoint, assumption, parents, sees the register, question) for the n-th request: all in strict
    rotation; an explain kind with no open question is a new one."""
    rows = register() if rows is None else rows
    with_gap = [r for r in rows if r.get("measures", {}).get("gap")]
    failed = [r for r in rows if r.get("outcome") in ("failed", "no gap")]
    kind = KINDS[n % len(KINDS)]
    question = open_question(kind, rows) if kind in ("explain", "explain-observation") else None
    if kind in ("explain", "explain-observation") and question is None:
        kind = "new"
    if kind in ("mutate", "combine") and not with_gap or kind == "revisit" and not failed:
        kind = "new"
    if kind == "combine" and len(with_gap) < 2:
        kind = "mutate"
    view = VIEWPOINTS[n % len(VIEWPOINTS)]
    broken = ASSUMPTIONS[n % len(ASSUMPTIONS)]
    parents = []
    if kind == "mutate":
        parents = [with_gap[n % len(with_gap)]]
    elif kind == "combine":
        a = n % len(with_gap)
        parents = [with_gap[a], with_gap[(a + 1) % len(with_gap)]]
    elif kind == "revisit":
        parents = [failed[n % len(failed)]]
    elif question:
        by_id = {r["id"]: r for r in rows}
        parents = [by_id[h] for h in question["parents"] if h in by_id]
    return kind, view, broken, parents, n % 2 == 0, question


def _code_block(r):
    f = Path(r["folder"])
    return "".join(f"```python {role}\n{(f / (role + '.py')).read_text(encoding='utf-8')}```\n\n"
                   for role, _ in RECORDS.get(r.get("record", "signal"), ()) if (f / (role + ".py")).exists())


def request(n, rows=None):
    rows = register() if rows is None else rows
    kind, view, broken, parents, sees, question = plan_request(n, rows)
    parts = [BRIEF]
    if sees:
        parts += ["\n## Every hypothesis tested so far\n\n", register_text(rows),
                  "\n\n## Lessons the proposers drew from their results (checked against the numbers)\n\n",
                  lessons_text(rows), "\n\n## The critics' notes\n\n", _critics(), "\n"]
    for i, p in enumerate(parents):
        parts.append(f"\n## Hypothesis {i + 1}: {p['id']}, {p.get('outcome')}\n\n```json\n"
                     f"{json.dumps(p.get('idea', {}), indent=1)}\n```\n\nMeasured: {register_text([p])}\n\n"
                     + _code_block(p))
    task = {"new": f"Propose a new hypothesis, thinking from {view}. Break this assumption if you can: {broken}."
                   + (" Do not repeat any hypothesis above." if sees else
                      " You are not shown what others proposed: think from scratch."),
            "mutate": "Hypothesis 1 showed a gap. Propose a variant that would widen it or make its detector "
                      "find the signal at lower strength, or a nearby signal it would also cover.",
            "combine": "Hypotheses 1 and 2 each showed a gap. Propose one hypothesis joining what each covers.",
            "revisit": "Hypothesis 1 failed or showed no gap. Say why, from its numbers, and propose what it "
                       "should have been, or the idea it points to instead.",
            "explain": (question or {}).get("text", "") + " Your hypothesis is linked to both.",
            "explain-observation": (question or {}).get("text", "")}[kind]
    parts.append(f"\n## This request ({kind})\n\n{task}\n{FORMAT}")
    return "".join(parts), {"kind": kind, "viewpoint": view, "assumption_key": broken,
                            "parents": [p["id"] for p in parents], "saw_register": sees,
                            **({"question": question["qid"], "trigger": question["trigger"]} if question else {})}


def independent_request(row):
    """The idea's words alone, for another model to write its own signal.py: no code shown."""
    i = row.get("idea", {})
    words = {k: i.get(k) for k in ("name", "idea", "why_real", "strength_unit") if i.get(k)}
    return (f"{BRIEF}\n## Your task\n\nAnother proposer described the signal below. Write your own signal.py for "
            f"it, from this description alone: plant(looks, rng, strength), as above, at a random place, saying "
            f"where. Do not write a detector.\n\n```json\n{json.dumps(words, indent=1)}\n```\n\nAnswer with one "
            "```python signal block.\n")


def lessons_request(row):
    return (f"Your hypothesis {row['id']} ({row.get('idea', {}).get('name', '')}) was tested. The measurements:\n\n"
            f"```json\n{json.dumps({k: row.get(k) for k in ('outcome', 'measures', 'stages', 'failed_stage', 'error')}, indent=1)[:12000]}\n```\n\n"
            "Write what later proposers should learn from it. Answer with one JSON block: "
            '{"outcome": "the outcome above, exactly", "gap": [the clean-stage gap strengths above], '
            '"lessons": "at most 120 words"}. The first two are checked against the measurements.\n')


def check_lessons(row, answer):
    """(lessons, checked, why not) from a lessons answer."""
    blocks = re.findall(r"```json\s*\n(.*?)```", answer, flags=re.S) or [answer]
    try:
        got = json.loads(blocks[-1])
    except ValueError:
        return None, False, "no JSON"
    lessons = str(got.get("lessons", ""))[:2000]
    if got.get("outcome") != row.get("outcome"):
        return lessons, False, f"outcome {got.get('outcome')!r} is not {row.get('outcome')!r}"
    want = sorted(row.get("measures", {}).get("gap") or [])
    if sorted(float(x) for x in got.get("gap") or []) != want:
        return lessons, False, f"gap {got.get('gap')} is not {want}"
    return lessons, True, None


def _critics():
    notes = sorted(NOTES.glob("critic_*.md")) if NOTES.exists() else []
    out = []
    for i, p in enumerate(notes):
        text = p.read_text(encoding="utf-8")
        body = "\n".join(x for x in text.splitlines() if not x.startswith("<!--"))
        out.append(body[:3000] if i >= len(notes) - 3 else f"- {p.stem}: {body.strip()[:300]}")
    return "\n".join(out) or "(no critic yet)"


def critic_request(row):
    i = row.get("idea", {})
    return (f"{BRIEF}\n## The hypothesis to criticise: {row['id']}, {row.get('outcome')}\n\n```json\n"
            f"{json.dumps(i, indent=1)[:20000]}\n```\n\nMeasured: {register_text([row])}\n\n{_code_block(row)}"
            "## Your task\n\nArgue that it is wrong or not new: is the idea published (search the literature if you "
            "can, and name what you find with a reference you are sure of)? Is it physically implausible? Does the "
            "conventional search in fact cover it, and the gap come from how the planting or the detector was "
            "written? Is the detector finding its own planting's artefact rather than the signal? Then say what "
            "would make it convincing. No code. At most 400 words, then one JSON block: "
            '{"plausibility": 1 to 5, "prior_art": "published", "close" or "none found", "references": [...]}.\n')


def parse_critic(answer):
    blocks = re.findall(r"```json\s*\n(.*?)```", answer, flags=re.S)
    try:
        got = json.loads(blocks[-1]) if blocks else {}
        p = int(got.get("plausibility"))
    except (ValueError, TypeError):
        return {}
    if not 1 <= p <= 5:
        return {}
    return {"plausibility": p, "prior_art": str(got.get("prior_art", ""))[:40],
            "references": [str(x)[:300] for x in got.get("references", [])][:10]}


# --- taking answers in -------------------------------------------------------------------

def _folder(name):
    folder = HYP / name
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def take(answer, name, meta, say=print, test=True):
    """An answer kept whole, its hypothesis extracted and guarded, written to its folder and tested."""
    folder = _folder(name)
    (folder / "answer.md").write_text(answer, encoding="utf-8")
    got = extract(answer)
    if isinstance(got, str):
        row = {"id": name, "utc": _now(), "idea": meta, "outcome": "failed", "failed_stage": "answer",
               "error": got, "folder": str(folder)}
        _append(REGISTER, row)
        say(f"{name}: {got}")
        return row
    idea, files = got
    idea = dict(idea, **meta)
    (folder / "idea.json").write_text(json.dumps(idea, indent=1), encoding="utf-8")
    for role, src in files.items():
        (folder / f"{role}.py").write_text(src, encoding="utf-8")
    problems = guarded(files)
    if problems:
        row = {"id": name, "utc": _now(), "record": idea["record"], "idea": idea, "outcome": "failed",
               "failed_stage": "guard", "error": "refused: " + "; ".join(problems[:8]), "folder": str(folder)}
        _append(REGISTER, row)
        say(f"{name}: refused ({'; '.join(problems[:5])})")
        return row
    return test_hypothesis(folder, say) if test else None


def take_independent(row, answer, model, say=print):
    """Another model's signal.py, written from the idea alone: guarded, saved, and the hypothesis tested on."""
    folder = Path(row["folder"])
    (folder / "independent_answer.md").write_text(answer, encoding="utf-8")
    found = re.findall(r"```python[ \t]*(?:signal)?[^\n]*\n(.*?)```", answer, flags=re.S)
    import evolve
    problems = ["no ```python signal block"] if not found else evolve.guard(found[-1], "plant")
    if problems:
        note(row["id"], independent_refused="; ".join(problems[:5]), independent_model=model)
        say(f"{row['id']}: the independent version was refused ({'; '.join(problems[:3])})")
        return None
    (folder / "signal_independent.py").write_text(found[-1], encoding="utf-8")
    note(row["id"], independent_model=model)
    return test_hypothesis(folder, say)


def pending_independents():
    """The latest register row of each signal hypothesis still waiting for an independent version, with neither
    one saved nor one refused."""
    return [r for r in register()
            if r.get("stages", {}).get("independent", {}).get("status", "").startswith("pending")
            and not r.get("notes", {}).get("independent_refused")
            and not (Path(r["folder"]) / "signal_independent.py").exists()]


PROPOSERS = ("claude-fable-5-2", "claude-opus-5-5", "claude-sonnet-5-5")   # in turn, unless one is named


def _other_model(model):
    """The model after `model` in PROPOSERS (Opus for one not in it): the independent version and the critic."""
    import evolve
    m = model or evolve.DEFAULT_MODEL
    return PROPOSERS[(PROPOSERS.index(m) + 1) % len(PROPOSERS)] if m in PROPOSERS else "claude-opus-5-5"


def proposer(n, model=None):
    """The model asked for request n: the one named, or PROPOSERS in turn."""
    return model or PROPOSERS[n % len(PROPOSERS)]


def _write_request(name, text, meta, say):
    INBOX.mkdir(parents=True, exist_ok=True)
    (INBOX / f"{name}.md").write_text(text, encoding="utf-8")
    (INBOX / f"{name}.meta.json").write_text(json.dumps(meta), encoding="utf-8")
    say(f"{name}: request written to {INBOX / (name + '.md')} (about {len(text) // 4:,} tokens), not sent; "
        f"an answer saved beside it as {name}.answer.md is taken in by `collect`")


def run(n_hyp, live=False, generator="claude", model=None, critic_model=None, say=print, budget_usd=None,
        stop=None, cap=None):
    import evolve
    stop = evolve.WEEKLY_STOP if stop is None else stop
    cap = evolve.MONTHLY_CAP_USD if cap is None else cap
    if live:
        if not _discovery().check_passed():
            raise yoke.Refusal("INVALID_REQUEST", "no check pass for today's code and blocks: run "
                                                  "`discovery.py check` first (it must pass)")
        if critic_model and model and critic_model == model:
            say(f"warning: the critic is the generator's own model ({model})")

    def ask(text, who, tools=""):
        return evolve.call_api("", text, who, cap) if generator == "api" else \
            evolve.call_claude(text, who, budget_usd, stop, tools)

    if live and generator != "manual":
        for row in pending_independents():      # the waiting ones (the seeds' among them) before any new idea
            other = _other_model(row.get("idea", {}).get("proposer"))
            say(f"{row['id']}: asking {other} for its independent version", flush=True)
            try:
                take_independent(row, ask(independent_request(row), other), other, say)
            except RuntimeError as e:
                say(f"  {row['id']}: a call failed: {str(e)[-300:]}")

    have = [int(p.name[1:5]) for p in HYP.glob("x[0-9][0-9][0-9][0-9]_*")] if HYP.exists() else []
    start = 1 + max(have, default=0)
    for n in range(start, start + n_hyp):
        text, meta = request(n)
        who_proposes = proposer(n, model)
        meta = dict(meta, proposer=who_proposes if generator != "manual" else "by hand")
        name = f"x{n:04d}_{meta['kind']}"
        if not live or generator == "manual":
            _write_request(name, text, dict(meta, request="hypothesis"), say)
            if not live:
                break
            continue
        say(f"{name}: asking ({meta['kind']}, {meta['viewpoint']}, register {'shown' if meta['saw_register'] else 'not shown'})",
            flush=True)
        try:
            row = take(ask(text, who_proposes), name, meta, say)
            if row and row.get("stages", {}).get("independent", {}).get("status", "").startswith("pending"):
                other = _other_model(who_proposes)
                row = take_independent(row, ask(independent_request(row), other), other, say) or row
            if row and row.get("outcome") != "failed" and row.get("record") != "reasoning":
                lessons, ok, why = check_lessons(row, ask(lessons_request(row), who_proposes))
                note(row["id"], lessons=lessons, lessons_checked=ok, lessons_mismatch=why)
            if row and (row.get("record") == "reasoning" or n % CRITIC_EVERY == 0):
                who = critic_model or _other_model(who_proposes)
                tools = evolve.CRITIC_TOOLS if generator == "claude" else ""
                crit = ask(critic_request(row), who, tools)
                NOTES.mkdir(parents=True, exist_ok=True)
                (NOTES / f"critic_{n:04d}.md").write_text(
                    f"<!-- critic: {who}; generator: {who_proposes} ({generator}); web search: "
                    f"{'yes' if tools else 'no'} -->\n" + crit, encoding="utf-8")
                note(row["id"], critic_model=who, **parse_critic(crit))
        except RuntimeError as e:
            say(f"  {name}: a call failed: {str(e)[-300:]}")


def collect(say=print):
    """Answers saved by hand beside their requests in the inbox, taken in by what they answer."""
    for ans in sorted(INBOX.glob("*.answer.md")) if INBOX.exists() else []:
        name = ans.name[:-len(".answer.md")]
        done = INBOX / f"{name}.taken"
        if done.exists():
            continue
        meta_path = INBOX / f"{name}.meta.json"
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {"request": "hypothesis"}
        text = ans.read_text(encoding="utf-8")
        what = meta.pop("request", "hypothesis")
        rows = {r["id"]: r for r in register()}
        if what == "hypothesis":
            take(text, name, meta, say)
        elif what == "independent" and meta.get("of") in rows:
            take_independent(rows[meta["of"]], text, meta.get("model", "by hand"), say)
        elif what == "lessons" and meta.get("of") in rows:
            lessons, ok, why = check_lessons(rows[meta["of"]], text)
            note(meta["of"], lessons=lessons, lessons_checked=ok, lessons_mismatch=why)
        elif what == "critic" and meta.get("of") in rows:
            note(meta["of"], critic_model=meta.get("model", "by hand"), **parse_critic(text))
        else:
            say(f"{name}: nothing to take it into")
            continue
        done.write_text(_now(), encoding="utf-8")


def seed(say=print, n_blocks=TEST_BLOCKS, search=True):
    """The hand-made hypotheses in tools/explore_seeds, each copied to its folder and tested once; for each with a
    gap, the request for its independent version is written to the inbox (not sent)."""
    one_look_events()
    done = {r["id"] for r in register() if r.get("tested_by") == tested_by() and r.get("outcome") != "failed"}
    for src in sorted(p for p in SEEDS.iterdir() if p.is_dir()):
        hid = f"seed_{src.name}"
        if hid in done:
            continue
        folder = HYP / hid
        shutil.copytree(src, folder, dirs_exist_ok=True)     # stages already stored are kept: their keys check the code
        row = test_hypothesis(folder, say, n_blocks=n_blocks, search=search)
        if row.get("stages", {}).get("independent", {}).get("status", "").startswith("pending"):
            _write_request(f"{hid}.independent", independent_request(row),
                           {"request": "independent", "of": hid}, say)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("seed")
    s.add_argument("--blocks", type=int, default=TEST_BLOCKS)
    s.add_argument("--no-search", action="store_true")
    t = sub.add_parser("test")
    t.add_argument("folder")
    t.add_argument("--blocks", type=int, default=TEST_BLOCKS)
    t.add_argument("--no-search", action="store_true")
    r = sub.add_parser("run")
    r.add_argument("--hypotheses", type=int, default=1)
    r.add_argument("--live", action="store_true")
    r.add_argument("--generator", choices=("api", "claude", "manual"), default="claude")
    r.add_argument("--model")
    r.add_argument("--critic-model")
    r.add_argument("--weekly-stop", type=float)
    sub.add_parser("collect")
    sub.add_parser("register")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "seed":
            seed(n_blocks=a.blocks, search=not a.no_search)
        elif a.cmd == "test":
            test_hypothesis(a.folder, n_blocks=a.blocks, search=not a.no_search)
        elif a.cmd == "run":
            run(a.hypotheses, a.live, a.generator, a.model, a.critic_model, stop=a.weekly_stop)
        elif a.cmd == "collect":
            collect()
        else:
            print(register_text())
    except yoke.Refusal as e:
        print(f"stopped: {e}")
        sys.exit(2)


if __name__ == "__main__":
    main()
