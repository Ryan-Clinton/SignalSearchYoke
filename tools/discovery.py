"""Scoring a candidate cadence test on blocks held on disk, so that methods
proposed by people or by AI models can be tried many times against the
same planted signals and false-candidate counts (docs/research/ai-discovery-tools.md).

The detector is held fixed: its hits on every look, plain and planted, are
found once when a block is cached. What a candidate replaces is the cadence
test: a Python file defining `judge(looks)` with onoff.judge's arguments and
result. It is scored by where its events are (score_block's "open" count),
whatever its method:

- false candidates: its events over every wrong choice of three ON looks at
  every cut in matched.CUTS_OURS, distinct within 3 kHz (matched._distinct),
  per block, weighted by class as each session's matched run was
  (matched_tables._rate); and the true choice's own events on the plain looks;
- the cut: matched_tables._matched_cut on both, the lowest from which every
  higher cut stays at 0.1 a block or under;
- recovery at that cut: planted signals with an event within matched's
  tolerances (6 Hz, 0.05 Hz/s), false associations not counted, less every
  extra event on the planted looks (planted_extra: one event a signal is
  allowed, every other one and every event near no signal is taken off).
  A planting has 1, 3, 10 or 30 signals a block, chosen by the hidden seed.

The production test's own rules are counted beside it (verified_kept), for
the check against the published runs.

What a candidate cannot do (each has a test in tests/test_discovery_adversarial.py):

- tell a wrong choice from the true one by the looks' times: a candidate is
  shown every choice in time order (`times="chronological"`: the looks in
  position order get the cadence's start times in order), so only the data
  differ. The check against the published runs keeps the real times;
- supply its own evidence: only each event's label, seed position and
  matches are read (verified_kept). The member hits are the scorer's own; an
  event counts only if its strongest ON hit is above the cut, every pair of
  its ON hits lies within the production test's matching distance, and every
  ON look without a hit shows the track (S/N >= onoff.ON_MIN) when the
  scorer measures it along the strongest hit, as onoff.measure_event does;
- keep anything from one call to the next, read a file or use the network:
  `score` and `final` run it in tools/judge_worker.py, in WSL namespaces of
  its own, one forked child a call given only that call's looks (one set,
  plain or planted, never both; no request, order or earlier answer) and no
  record of the planted signals;
- guess many times around a signal, or report more when signals are
  planted, for free: the planted looks' extra events are taken off
  (planted_extra), and how many signals a block holds varies;
- know the planted signals from the code: `score` plants with a seed kept
  in data/discovery/secret.json (never committed), not matched.SEED; the
  sealed blocks get a seed of their own and a second planting by setigen.

A session that reaches no matched cut scores no recovery. The score ranks
by sessions matched, then by the mean share recovered (less the extras) over the sessions,
then by the lowest false rate reached, so a candidate cannot win on 2017 by
losing 2016. Every interval is kept with it (session_score), and the board
compares each candidate with production block by block (paired).

Commands:

    python tools/discovery.py plan               the development blocks, from the matched runs' records (local only)
    python tools/discovery.py plan-sealed TARGET [TARGET ...] [--unused-blocks]
                                                 the sealed blocks: swept sessions not in data/matched, or
                                                 the blocks a matched run left out
    python tools/discovery.py cache [--sealed]   read, plant and search the planned blocks (network, ~2.5 min a block)
    python tools/discovery.py plant [--sealed]   the hidden-seed planting (and, sealed, setigen's), searched (~30 s a block)
    python tools/discovery.py check              the production test through the scorer, against matched's records;
                                                 a pass is recorded with the experiment's fingerprint
    python tools/discovery.py score FILE.py      a candidate on the development blocks, sandboxed, logged in trials.jsonl
    python tools/discovery.py freeze FILE.py     the sealed test's protocol fixed before it is run: the three tests, their cuts
    python tools/discovery.py final              the frozen protocol on the sealed blocks: once, logged, refused after
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
import numbers
import os
import secrets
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

import matched           # noqa: E402
import matched_tables    # noqa: E402
import measure           # noqa: E402
import onoff             # noqa: E402
import searching         # noqa: E402
import seti              # noqa: E402
import store             # noqa: E402
import yoke              # noqa: E402

OUT = yoke.DATA / "discovery"
DEV = {"KIC8462852": "light interference (2017)", "HIP17147": "crowded (2016)"}
PER_CLASS = 30          # development blocks a class a session: 120 in all (fewer gave 0-2 false events a session, too noisy to rank by)
SEED = 11
SEALED_PER_CLASS = 30
HEADER = ("fch1", "foff", "tsamp", "tstart", "first_channel", "coarse_channel", "target")
CONTROLS = ROOT / "tools" / "discovery_controls"
CODE = ("tools/discovery.py", "tools/judge_worker.py", "matched.py", "matched_tables.py", "onoff.py", "searching.py",
        "injection.py", "measure.py", "seti.py")
JUDGE_DISTRO = os.environ.get("SSY_JUDGE_DISTRO", "Ubuntu-26.04")
JUDGE_PYTHON = os.environ.get("SSY_JUDGE_PYTHON", "$HOME/.venvs/ssy-judge/bin/python")    # numpy as the project's
CALL_TIMEOUT_S = 120    # one judge call; past it the candidate fails
CALL_MEM_GB = 6
STARTUP_S = 300         # the worker's start: WSL, numpy, the looks read
QUICK_PER_CLASS = 5     # the first stage: this many blocks a class a session (20 in all) before the full 120
DENSITIES = (1, 3, 10, 30)  # planted signals a block (hidden seed), so their number does not tell a planted block
BOOT = 2000


def _sha_bytes(b):
    return hashlib.sha256(b).hexdigest()[:16]


def _sha(path):
    return _sha_bytes(Path(path).read_bytes())


# --- choosing blocks -------------------------------------------------------------

def _stratified(chosen, per_class, seed):
    rng = np.random.default_rng(seed)
    out = {}
    for cls in ("clean", "crowded"):
        pool = sorted(b for b, c in chosen.items() if c == cls)
        pick = rng.choice(pool, size=min(per_class, len(pool)), replace=False) if pool else []
        out |= {int(b): cls for b in pick}
    return dict(sorted(out.items()))


def plan(say=print):
    """PER_CLASS blocks of each class from each DEV session's matched run,
    with the class totals the run's rates are weighted by."""
    db = store.connect()
    sessions = {}
    for target, why in DEV.items():
        session, urls = store.cadence_files(db, target)
        meta = json.loads((matched.folder(target, session) / "blocks.json").read_text(encoding="utf-8"))
        chosen = {int(b): c for b, c in meta["chosen"].items()}
        sessions[target] = {"session": session, "urls": urls, "why": why, "of": meta["of"],
                            "blocks": _stratified(chosen, PER_CLASS, SEED)}
    db.close()
    rec = {"made_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "per_class": PER_CLASS, "seed": SEED,
           "sessions": sessions}
    yoke.write(OUT / "plan.json", rec)
    for t, s in sessions.items():
        say(f"{t} {s['session']}: {len(s['blocks'])} blocks {sorted(s['blocks'])}")
    return rec


def plan_sealed(targets, unused_blocks=False, say=print):
    """SEALED_PER_CLASS blocks of each class a target, chosen once (a second
    plan is refused): from swept sessions no matched run has used, or, with
    `unused_blocks`, from the blocks a session's matched run left out, which
    have never been planted or judged (the same session's interference, so a
    weaker test than a new one). Several targets test whether a gain holds in
    more than one sky."""
    path = OUT / "sealed_plan.json"
    if path.exists():
        raise yoke.Refusal("INVALID_REQUEST", f"{path} exists: the sealed blocks are chosen once")
    db = store.connect()
    sessions = {}
    for target in targets:
        got = store.cadence_files(db, target)
        if not got:
            raise yoke.Refusal("NOT_FOUND", f"No swept cadence of {target} in the store.")
        session, urls = got
        used = set()
        if matched.folder(target, session).exists():
            if not unused_blocks:
                raise yoke.Refusal("INVALID_REQUEST", f"{target} {session} has a matched run: its results are not "
                                                      f"sealed (--unused-blocks takes the blocks it left out)")
            meta = json.loads((matched.folder(target, session) / "blocks.json").read_text(encoding="utf-8"))
            used = {int(b) for b in meta["chosen"]}
        rows = db.execute("SELECT block_idx, hits FROM blocks WHERE session = ? AND status = 'done'",
                          (session,)).fetchall()
        chosen = {int(b): ("crowded" if h > matched.CROWDED_HITS else "clean") for b, h in rows if int(b) not in used}
        of = {c: sum(v == c for v in chosen.values()) for c in ("clean", "crowded")}
        sessions[target] = {"session": session, "urls": urls, "of": of, "unused_blocks_of_a_matched_run": bool(used),
                            "blocks": _stratified(chosen, SEALED_PER_CLASS, SEED)}
    db.close()
    rec = {"made_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "sessions": sessions}
    yoke.write(path, rec)
    for t, s in sessions.items():
        say(f"sealed: {t} {s['session']}, {len(s['blocks'])} blocks")
    return rec


def _plans(sealed=False):
    if sealed:
        return json.loads((OUT / "sealed_plan.json").read_text(encoding="utf-8"))["sessions"]
    return json.loads((OUT / "plan.json").read_text(encoding="utf-8"))["sessions"]


# --- caching ----------------------------------------------------------------------

def _dir(target, block):
    return OUT / "blocks" / f"{target}-{block:03d}"


def cache_block(target, urls, k, cls, block_list, d=None, dc_by_chunk=False):
    """One block's six looks (float32, as the files hold them), its planted
    signals (matched.tones with matched.run's seed for the block, so they are
    the published run's) and this search's hits on the plain and planted looks.
    `d` and `dc_by_chunk`: a copy read as reads before 20 Nov 2026 were (the
    DC bin blanked by storage chunk), for the check only (reference_copy)."""
    d = d or _dir(target, k)
    if yoke.whole(d / "block.json"):
        return False
    before = os.environ.get("SSY_DC_BY_CHUNK")
    os.environ["SSY_DC_BY_CHUNK"] = "1" if dc_by_chunk else "0"
    try:
        slices = seti.read_looks(urls, *block_list[k])
    finally:
        if before is None:
            os.environ.pop("SSY_DC_BY_CHUNK")
        else:
            os.environ["SSY_DC_BY_CHUNK"] = before
    cad = matched._cadence(slices, urls)
    d.mkdir(parents=True, exist_ok=True)
    for j, c in enumerate(cad):
        np.save(d / f"look{j}.npy", c["raw"].astype(np.float32))
    ts = matched.tones(cad, np.random.default_rng([matched.SEED, k]))
    planted = matched.plant(cad, ts)
    cad_p = [dict(c, spectra=p["spectra"]) for c, p in zip(cad, planted)]
    hits = [x[0] for x in matched.our_search(cad)]
    hits_p = [x[0] for x in matched.our_search(cad_p)]
    yoke.write(d / "block.json", {
        "target": target, "block": k, "class": cls, "headers": [{h: c["s"][h] for h in HEADER} for c in cad],
        "tones": _plain_tones(ts), "hits": hits, "hits_planted": hits_p,
        "cached_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=None)
    return True


def _plain_tones(ts):
    return [{key: (int(v) if isinstance(v, (np.integer,)) else float(v) if isinstance(v, np.floating) else v)
             for key, v in t.items()} for t in ts]


def cache(sealed=False, say=print):
    for target, p in _plans(sealed).items():
        block_list = seti.blocks(seti.reading.prepare(p["urls"][:1])[0])
        for k, cls in p["blocks"].items():
            t = time.monotonic()
            new = cache_block(target, p["urls"], int(k), cls, block_list)
            say(f"{target} block {k} ({cls}): {'cached' if new else 'already cached'}"
                f" in {time.monotonic() - t:.0f} s", flush=True)


def secret_seed(which):
    """A seed never committed and never shown to a candidate: "dev" for the
    development blocks, "sealed" for the sealed ones."""
    path = OUT / "secret.json"
    got = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if which not in got:
        got[which] = secrets.randbits(62)
        yoke.write(path, got)
    return got[which]


def _search_on(cad_p, plain_hits):
    """Hits on the planted looks: the ON looks searched, the OFF looks' plain hits (they are not planted)."""
    def one(j):
        s, raw = cad_p[j]["s"], cad_p[j]["spectra"]
        return seti.describe(searching.search(raw, s["foff"], s["tsamp"], s["fch1"]), dict(s, spectra=raw))
    with ThreadPoolExecutor(max_workers=3) as pool:
        on = dict(zip(matched.TRUE, pool.map(one, matched.TRUE)))
    return [on[j] if j in on else plain_hits[j] for j in range(6)]


def plant_block(target, k, kind, seed):
    """A planting of a cached block other than the published one: `secret`
    (matched.plant's signals drawn from a hidden seed) or `setigen` (the same
    draw planted by setigen, an injector independent of measure.plant), its
    ON looks searched. Written beside the block as planting_KIND.json."""
    d = _dir(target, k)
    path = d / f"planting_{kind}.json"
    if yoke.whole(path):
        return False
    rec, cad, _, _, _ = load_block(target, k, planting="published")
    ts = matched.tones(cad, np.random.default_rng([seed, k]))
    ts = ts[:int(np.random.default_rng([seed, k, 1]).choice(DENSITIES))]      # matched.tones shuffles its draw
    if kind == "secret":
        planted = matched.plant(cad, ts)
    elif kind == "setigen":
        sys.path.insert(0, str(ROOT / "tools"))
        import independent_injection
        planted = independent_injection.setigen_planted(cad, ts, OUT / "work" / f"{target}-{k:03d}")
    else:
        raise ValueError(kind)
    cad_p = [dict(c, spectra=p["spectra"]) for c, p in zip(cad, planted)]
    yoke.write(path, {"kind": kind, "tones": _plain_tones(ts), "hits_planted": _search_on(cad_p, rec["hits"]),
                      "made_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, indent=None)
    return True


def plant(sealed=False, say=print):
    kinds = ("secret", "setigen") if sealed else ("secret",)
    seed = secret_seed("sealed" if sealed else "dev")
    for target, p in _plans(sealed).items():
        for k in p["blocks"]:
            for kind in kinds:
                t = time.monotonic()
                new = plant_block(target, int(k), kind, seed)
                say(f"{target} block {k} {kind}: {'planted' if new else 'already planted'} in "
                    f"{time.monotonic() - t:.0f} s", flush=True)


def load_block(target, k, planting="published", d=None):
    """A cached block as matched.block has it: (record, cad, plain searched, planted cad, planted searched),
    each searched look (hits, flat spectra, complete). `planting` picks the planted signals: the published run's,
    or a planting_KIND.json beside the block; the record's "tones" are then that planting's. `d`: another copy
    of the block (reference_copy)."""
    d = d or _dir(target, k)
    rec = json.loads((d / "block.json").read_text(encoding="utf-8"))
    if planting != "published":
        other = json.loads((d / f"planting_{planting}.json").read_text(encoding="utf-8"))
        rec = dict(rec, tones=other["tones"], hits_planted=other["hits_planted"])
    cad = []
    for j, h in enumerate(rec["headers"]):
        raw = np.load(d / f"look{j}.npy").astype(np.float64)
        seti.blank_dc(raw, h["first_channel"], h["coarse_channel"])     # the one column float32 does not hold exactly
        s = dict(h, spectra=raw)
        cad.append({"s": s, "raw": raw, "spectra": raw, "sigma": measure.channel_noise(raw)})
    if planting == "setigen":
        sys.path.insert(0, str(ROOT / "tools"))
        import independent_injection
        planted = independent_injection.setigen_planted(cad, rec["tones"], OUT / "work" / f"{target}-{k:03d}")
    else:
        planted = matched.plant(cad, rec["tones"])
    cad_p = [dict(c, spectra=p["spectra"]) for c, p in zip(cad, planted)]

    def searched(c, hits):
        out = []
        for x, h in zip(c, hits):
            flat = searching.flatten(x["spectra"]).astype(np.float32)
            flat.setflags(write=False)
            out.append((h, flat, True))
        return out
    return rec, cad, searched(cad, rec["hits"]), cad_p, searched(cad_p, rec["hits_planted"])


# --- running a candidate ---------------------------------------------------------

class CandidateFailed(Exception):
    pass


def _hits_at(searched_j, cut):
    return [dict(h, shadow=h["snr"] < cut) for h in searched_j[0]]


class InProcess:
    """A judge called in this process, on looks of its own (its own hit dicts
    and track cache, read-only spectra): for the check of the production test
    against the published runs, and for tests. Not for generated code."""

    def __init__(self, judge, cad, searched):
        self.judge, self.cad, self.searched = judge, cad, searched
        self.caches = [{} for _ in range(6)]
        self.costs = []

    def __call__(self, order, tstarts, cut):
        looks = [matched.CachedLook(_hits_at(self.searched[j], cut), t, self.cad[j]["s"]["fch1"],
                                    self.cad[j]["s"]["foff"], self.cad[j]["s"]["tsamp"], self.searched[j][1], pos,
                                    cache=self.caches[j]) for pos, (j, t) in enumerate(zip(order, tstarts))]
        t0 = time.process_time()
        got = self.judge(looks)
        self.costs.append(time.process_time() - t0)
        return got

    def close(self):
        pass


class Sandbox:
    """A candidate's source run by tools/judge_worker.py in WSL (see its
    docstring): one set of looks staged for it, then a request a call."""

    def __init__(self, source, cad, searched, timeout_s=CALL_TIMEOUT_S, mem_gb=CALL_MEM_GB):
        stage = OUT / "stage" / secrets.token_hex(8)
        stage.mkdir(parents=True)
        try:
            for j, x in enumerate(searched):
                np.save(stage / f"look{j}.npy", x[1])
            (stage / "looks.json").write_text(json.dumps({
                "headers": [{h: c["s"][h] for h in ("fch1", "foff", "tsamp")} for c in cad],
                "hits": [x[0] for x in searched]}), encoding="utf-8")
            worker = matched._wsl_path(ROOT / "tools" / "judge_worker.py")
            cmd = ["wsl.exe", "-d", JUDGE_DISTRO, "--exec", "bash", "-c",      # --exec: no shell between, args kept
                   f'exec env -i PATH=/usr/bin:/bin LANG=C.UTF-8 unshare --user --map-root-user --net --mount --pid --fork '
                   f'--mount-proc '
                   f'{JUDGE_PYTHON} -I "$0"', worker]
            self.err = open(OUT / "worker.err", "a", encoding="utf-8")
            self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.err, text=True,
                                      encoding="utf-8")
            self.timeout_s = timeout_s
            self._send({"project": matched._wsl_path(ROOT), "staging": matched._wsl_path(stage), "candidate": source,
                        "timeout_s": timeout_s, "mem_gb": mem_gb})
            got = self._read(STARTUP_S)
        finally:
            shutil.rmtree(stage, ignore_errors=True)    # the worker holds the looks in memory once ready
        if not got.get("ready"):
            self.close()
            raise CandidateFailed(got.get("error") or "the worker did not start")
        self.costs = []

    def _send(self, obj):
        self.p.stdin.write(json.dumps(obj) + "\n")
        self.p.stdin.flush()

    def _read(self, timeout_s=None):
        """The worker's next answer, waited for at most `timeout_s` (its start, or a call's limit with room for the
        fork and the reply): past it the worker is killed and the candidate fails."""
        box = []
        reader = threading.Thread(target=lambda: box.append(self.p.stdout.readline()), daemon=True)
        reader.start()
        reader.join(timeout_s or self.timeout_s + 60)
        if reader.is_alive():
            self.p.kill()
            raise CandidateFailed("the worker did not answer in time")
        if not box or not box[0]:
            raise CandidateFailed(f"the worker ended (see {OUT / 'worker.err'})")
        return json.loads(box[0])

    def __call__(self, order, tstarts, cut):
        self._send({"order": [int(j) for j in order], "tstarts": [float(t) for t in tstarts], "cut": float(cut)})
        got = self._read()
        self.costs.append(got.get("cost", {}).get("cpu_s", 0.0))
        if "error" in got:
            raise CandidateFailed(got["error"])
        return got["events"]

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=30)
        except Exception:
            self.p.kill()
        self.err.close()


# --- what is counted -------------------------------------------------------------

def _arrange(cad, ons, times):
    """The looks' order for a choice of ON looks (ON, OFF pairs) and the start times a judge is shown:
    `real`, each look's own; `chronological`, the cadence's start times in order, whatever the choice."""
    offs = [j for j in range(6) if j not in ons]
    order = [x for pair in zip(ons, offs) for x in pair]
    real = [cad[j]["s"]["tstart"] for j in order]
    if times == "real":
        return order, real
    if times == "chronological":
        return order, sorted(c["s"]["tstart"] for c in cad)
    raise ValueError(times)


def _own_looks(cad, searched, order, tstarts, cut, caches):
    """The scorer's own looks for an arrangement: its own hits and track cache, never shown to a candidate."""
    return [matched.CachedLook(_hits_at(searched[j], cut), t, cad[j]["s"]["fch1"], cad[j]["s"]["foff"],
                               cad[j]["s"]["tsamp"], searched[j][1], pos, cache=caches[j])
            for pos, (j, t) in enumerate(zip(order, tstarts))]


def _index(x):
    return int(x) if isinstance(x, numbers.Integral) and not isinstance(x, bool) else None


def _verify(looks, e):
    """(seed position, [(position, hit)], [(position, channel, drift, S/N)]) of an event the production test's
    rules allow, measured by the scorer; None for one they do not."""
    m, sp = e.get("matches"), _index(e.get("seed_position"))
    if not isinstance(m, (list, tuple)) or len(m) != len(looks) or sp is None or not 0 <= sp < len(looks):
        return None
    members = []
    for p, lk in enumerate(looks):
        if not lk.on or m[p] is None:
            continue
        i = _index(m[p])
        if i is None or not 0 <= i < len(lk.hits):
            return None
        members.append((p, i))
    if sp not in dict(members):
        return None
    ltop, top = looks[sp], looks[sp].hits[dict(members)[sp]]
    if top.get("shadow") or any(looks[p].hits[i]["snr"] > top["snr"] for p, i in members):
        return None                     # a shadow hit cannot start a candidate; the seed is the strongest
    for (pa, ia), (pb, ib) in itertools.combinations(members, 2):
        if onoff.distance(looks[pa].hits[ia], looks[pb].hits[ib], looks[pa], looks[pb]) > 1:
            return None                 # every member within matching distance of every other
    tracks, drift = [], top["drift_hz_s"]
    for p, lk in enumerate(looks):
        if not lk.on or p in dict(members):
            continue
        dt = (lk.tstart - ltop.tstart) * 86400
        f_tol, d_tol = onoff._tolerance(top, top, ltop, lk, dt)
        snr, at, d_fit = lk.best_track(lk.channel(top["frequency_mhz"] + drift * dt / 1e6), drift, f_tol, d_tol)
        if snr is None or at is None or round(snr, 2) < onoff.ON_MIN:
            return None                 # an ON look with neither a hit nor the track
        tracks.append((p, at, None if d_fit is None else round(d_fit, 4), round(snr, 2)))
    return sp, members, tracks


def verified_kept(looks, events, order):
    """matched._our_kept from the scorer's own looks and measurements: (kept events, events refused)."""
    out, refused = [], 0
    for e in events:
        if not isinstance(e, dict) or e.get("label") != "candidate":
            continue
        got = _verify(looks, e)
        if got is None:
            refused += 1
            continue
        sp, members, tracks = got
        top = looks[sp].hits[dict(members)[sp]]
        out.append({"f_mhz": round(top["frequency_mhz"], 6), "drift": round(top["drift_hz_s"], 4),
                    "snr": round(top["snr"], 2), "look": order[sp],
                    "members": [[order[p], i, looks[p].hits[i]["frequency_mhz"], looks[p].hits[i]["drift_hz_s"]]
                                for p, i in members],
                    "tracks": [[order[p], looks[p].fch1 + at * looks[p].foff, d, s] for p, at, d, s in tracks]})
    return out, refused


def _finite(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if np.isfinite(v) else None


def open_events(events, tstarts):
    """A candidate's events counted by what it claims alone, whatever its method: for each labelled "candidate"
    with a finite frequency and drift, (MHz at the cadence's first start, Hz/s, MHz at its seed look's start, seed
    position; position 0 when it gives none)."""
    out = []
    for e in events:
        if not isinstance(e, dict) or e.get("label") != "candidate":
            continue
        f, d = _finite(e.get("frequency_mhz")), _finite(e.get("drift_hz_s"))
        if f is None or d is None:
            continue
        p = _index(e.get("seed_position"))
        p = p if p is not None and 0 <= p < len(tstarts) else 0
        out.append((f - d * (tstarts[p] - tstarts[0]) * 86400 / 1e6, d, f, p))
    return out


def trajectories(events):
    """Distinct guesses, by frequency and drift together: cells of matched's tolerances (6 Hz, 0.05 Hz/s) at the
    cadence's first start. Reported beside the 3 kHz count, not ranked: many drifts at one frequency are one
    false candidate there and many here."""
    return len({(round(f * 1e6 / matched.TOL_HZ), round(d / matched.TOL_DRIFT)) for f, d, _, _ in events})


def _open_match(cad, t, events):
    """Whether any open event lies within matched's tolerances (6 Hz, 0.05 Hz/s) of planted signal t, where t is at
    the start of the event's seed look (the looks in time order, as the true choice has them)."""
    return any(abs(f - matched.where(cad, t, p)[1]) * 1e6 <= matched.TOL_HZ and abs(d - t["drift"]) <= matched.TOL_DRIFT
               for _, d, f, p in events)


def planted_extra(cad, tones, planted, plain):
    """The planted looks' wrong events: of the events not also in the plain run (that interference is counted
    there), one is allowed near each planted signal (within 3 kHz of it, at its seed look; the signals lie further
    apart than that) and every other one counts, as does every event near no signal. Spraying guesses around a
    signal, or reporting more when signals are there, costs what it gains."""
    at = {p: np.array([matched.where(cad, t, p)[1] for t in tones], float) for p in {e[3] for e in planted}}
    pf, pd = np.array([q[0] for q in plain], float), np.array([q[1] for q in plain], float)
    near, lone = {}, 0
    for e in planted:
        if np.any((np.abs(pf - e[0]) * 1e6 <= matched.TOL_HZ) & (np.abs(pd - e[1]) <= matched.TOL_DRIFT)):
            continue
        close = np.flatnonzero(np.abs(at[e[3]] - e[2]) <= matched.APART_MHZ)
        i = int(close[0]) if len(close) else None
        if i is None:
            lone += 1
        else:
            near[i] = near.get(i, 0) + 1
    return lone + sum(n - 1 for n in near.values())


def score_block(target, k, make, times="chronological", planting="secret", loaded=None):
    """One block, counted two ways from the same calls:

    - "open", by what a candidate claims (open_events): distinct false candidates over the wrong choices (by
      frequency, matched.APART_MHZ), the true choice's own count on the plain looks, each planted signal
      recovered when a planted-look event matches it and no plain-look event did, and the planted looks' extra
      events (planted_extra). What the method is, is free;
    - "production_rules", by verified_kept: matched.py's counts, three-look recovery, the evidence measured by the
      scorer under the production test's rules (the check against the published runs uses these).

    `make(cad, searched)` gives the judge for one set of looks (InProcess or Sandbox)."""
    rec, cad, plain, cad_p, planted = loaded or load_block(target, k, planting)
    own, own_p = [{} for _ in range(6)], [{} for _ in range(6)]
    false, true_order, true_plain, true_planted, refused = {}, {}, {}, {}, 0
    o_false, o_true_order, o_plain, o_planted, o_traj = {}, {}, {}, {}, {}
    run, run_p = make(cad, plain), None
    try:
        run_p = make(cad_p, planted)
        for cut in matched.CUTS_OURS:
            by_choice, wrong_open = {}, []
            for ons in itertools.combinations(range(6), 3):
                order, ts = _arrange(cad, ons, times)
                events = run(order, ts, cut)
                kept, r = verified_kept(_own_looks(cad, plain, order, ts, cut, own), events, order)
                refused += r
                if ons == matched.TRUE:
                    true_plain[cut], o_plain[cut] = kept, open_events(events, ts)
                else:
                    by_choice[str(ons)] = kept
                    wrong_open += open_events(events, ts)
            false[cut] = len(matched.shared_hits(by_choice))
            true_order[cut] = len(matched.shared_hits({"true": true_plain[cut]}))
            o_false[cut] = len(matched._distinct([x[0] for x in wrong_open]))
            o_traj[cut] = trajectories(wrong_open)
            o_true_order[cut] = len(matched._distinct([x[0] for x in o_plain[cut]]))
            order, ts = _arrange(cad_p, matched.TRUE, times)
            events = run_p(order, ts, cut)
            true_planted[cut], r = verified_kept(_own_looks(cad_p, planted, order, ts, cut, own_p), events, order)
            o_planted[cut] = open_events(events, ts)
            refused += r
        costs = run.costs + run_p.costs
    finally:
        run.close()
        if run_p:
            run_p.close()
    tones, o_tones = [], []
    for t in rec["tones"]:
        t_f = {j: matched.where(cad, t, j)[1] for j in matched.TRUE}
        tones.append({cut: matched._status(t_f, t["drift"], true_planted[cut], true_plain[cut])["three_looks"]
                      for cut in matched.CUTS_OURS})
        o_tones.append({cut: (None if not _open_match(cad, t, o_planted[cut]) else
                              "false association" if _open_match(cad, t, o_plain[cut]) else "recovered")
                        for cut in matched.CUTS_OURS})
    extra = {cut: planted_extra(cad, rec["tones"], o_planted[cut], o_plain[cut]) for cut in matched.CUTS_OURS}
    return {"block": k, "class": rec["class"],
            "open": {"false": o_false, "true_order": o_true_order, "tones": o_tones, "planted_extra": extra,
                     "false_trajectories": o_traj},
            "production_rules": {"false": false, "true_order": true_order, "tones": tones},
            "refused": refused, "calls": len(costs), "cpu_s": round(sum(costs), 2),
            "cpu_s_max": round(max(costs, default=0.0), 3)}


def view(b, how):
    """One way of counting a scored block, as session_score reads it."""
    return dict(b[how], block=b["block"], **{"class": b["class"]}, refused=b.get("refused", 0),
                calls=b.get("calls", 0), cpu_s=b.get("cpu_s", 0), cpu_s_max=b.get("cpu_s_max", 0))


# --- scores ------------------------------------------------------------------------

def _recovered(b, cut):
    return sum(t[cut] == "recovered" for t in b["tones"])


def _credited(b, cut):
    """Planted signals recovered less the planted looks' extra events (open count; none in the production rules')."""
    return _recovered(b, cut) - b.get("planted_extra", {}).get(cut, 0)


def session_score(blocks, of):
    """A session's false-rate curves (with their bootstrap intervals): over the wrong choices, and the true choice's
    own on the plain looks (real sky in real order, nothing planted). The matched cut is the lowest from which
    both stay at 0.1 a block or under; the wrong choices' alone is kept beside it. Recovery there, less the
    planted looks' extra events (overall and by class, with an interval over blocks)."""
    weights = {c: of[c] / sum(of.values()) for c in of}
    rng = np.random.default_rng(0)
    wrong = {str(c): matched_tables._rate(blocks, lambda b, c=c: b["false"][c], weights, rng)
             for c in matched.CUTS_OURS}
    real = {str(c): matched_tables._rate(blocks, lambda b, c=c: b.get("true_order", {}).get(c, 0), weights, rng)
            for c in matched.CUTS_OURS}
    curve = {c: {"per_block": max(wrong[c]["per_block"], real[c]["per_block"]),
                 "interval": tuple(max(a, b) for a, b in zip(wrong[c]["interval"], real[c]["interval"]))}
             for c in wrong}
    m = matched_tables._matched_cut(curve)
    n = sum(len(b["tones"]) for b in blocks)
    cut = None if m["cut"] is None else next(c for c in matched.CUTS_OURS if str(c) == m["cut"])
    got = None if cut is None else sum(_credited(b, cut) for b in blocks)
    out = {"cut": m["cut"], "cut_interval": m["interval"],
           "cut_wrong_choices_only": matched_tables._matched_cut(wrong)["cut"], "planted": n,
           "recovered": None if cut is None else sum(_recovered(b, cut) for b in blocks),
           "planted_extra": None if cut is None else sum(b.get("planted_extra", {}).get(cut, 0) for b in blocks),
           "share": None if got is None else round(got / max(1, n), 4),
           "lowest_rate": min(v["per_block"] for v in curve.values()),
           "rates": {c: v["per_block"] for c, v in curve.items()},
           "rate_intervals": {c: v["interval"] for c, v in curve.items()},
           "wrong_choice_rates": {c: v["per_block"] for c, v in wrong.items()},
           "true_order_rates": {c: v["per_block"] for c, v in real.items()},
           "false_trajectories_a_block": {str(c): round(sum(b.get("false_trajectories", {}).get(c, 0) for b in blocks)
                                                        / max(1, len(blocks)), 4) for c in matched.CUTS_OURS}}
    if cut is not None:
        per = np.array([_credited(b, cut) for b in blocks], float)
        sizes = np.array([len(b["tones"]) for b in blocks], float)
        idx = rng.integers(0, len(blocks), (BOOT, len(blocks)))
        out["share_interval"] = [round(float(x), 4) for x in
                                 np.percentile(per[idx].sum(1) / sizes[idx].sum(1), [2.5, 97.5])]
        out["share_by_class"] = {c: round(sum(_credited(b, cut) for b in blocks if b["class"] == c) /
                                          max(1, sum(len(b["tones"]) for b in blocks if b["class"] == c)), 4)
                                 for c in ("clean", "crowded")}
        out["true_order_at_cut"] = round(sum(b.get("true_order", {}).get(cut, 0) for b in blocks) / len(blocks), 4)
    out["refused_events"] = sum(b.get("refused", 0) for b in blocks)
    out["cpu_s_a_call"] = round(sum(b.get("cpu_s", 0) for b in blocks) / max(1, sum(b.get("calls", 0) for b in blocks)), 4)
    out["cpu_s_max_call"] = max((b.get("cpu_s_max", 0) for b in blocks), default=0)
    return out


def overall(sessions):
    """(sessions matched, mean share recovered, minus the worst session's lowest rate): higher is better."""
    shares = [s["share"] or 0.0 for s in sessions.values()]
    return [sum(s["cut"] is not None for s in sessions.values()), round(sum(shares) / len(shares), 4),
            -max(s["lowest_rate"] for s in sessions.values())]


def paired(mine, base, cut_mine, cut_base, rng=None):
    """A candidate against a baseline on the same blocks, each at its own matched cut: the difference in the share
    of planted signals recovered (less extras), with a bootstrap interval over blocks (the same blocks drawn for
    both)."""
    rng = rng or np.random.default_rng(0)
    by = {b["block"]: b for b in base}
    pairs = [(a, by[a["block"]]) for a in mine if a["block"] in by]
    a = np.array([_credited(x, cut_mine) if cut_mine is not None else 0 for x, _ in pairs], float)
    b = np.array([_credited(y, cut_base) if cut_base is not None else 0 for _, y in pairs], float)
    n = np.array([len(x["tones"]) for x, _ in pairs], float)
    idx = rng.integers(0, len(pairs), (BOOT, len(pairs)))
    d = (a[idx].sum(1) - b[idx].sum(1)) / n[idx].sum(1)
    return {"difference": round(float((a.sum() - b.sum()) / n.sum()), 4),
            "interval": [round(float(x), 4) for x in np.percentile(d, [2.5, 97.5])], "blocks": len(pairs)}


# --- the experiment's identity ----------------------------------------------------

def array_hashes(d):
    """Each look array's full SHA-256 in a block folder, kept in arrays.json and made again only when an array's
    size or modification time differs from what was recorded with its hash."""
    path = d / "arrays.json"
    known = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    out, changed = {}, False
    for j in range(6):
        f = d / f"look{j}.npy"
        st = f.stat()
        k = known.get(f.name)
        if not k or k["size"] != st.st_size or k["mtime_ns"] != st.st_mtime_ns:
            h = hashlib.sha256()
            with open(f, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 24), b""):
                    h.update(chunk)
            k, changed = {"size": st.st_size, "mtime_ns": st.st_mtime_ns, "sha256": h.hexdigest()}, True
        out[f.name] = k
    if changed:
        yoke.write(path, out)
    return {n: v["sha256"] for n, v in out.items()}


def experiment(plans, planting, times, sealed=False):
    """Everything a score depends on, fingerprinted: the scoring code, the plan, each block's record, its looks'
    arrays (full hashes, array_hashes) and the planting's record, the planting and how times are shown. Written to
    experiments/FINGERPRINT.json; trials of different fingerprints are not compared."""
    blocks = hashlib.sha256()
    for target, p in sorted(plans.items()):
        for k in sorted(int(b) for b in p["blocks"]):
            d = _dir(target, k)
            blocks.update(f"{target}-{k}:{_sha(d / 'block.json')}".encode())
            blocks.update(json.dumps(array_hashes(d), sort_keys=True).encode())
            if planting != "published":
                blocks.update(_sha(d / f"planting_{planting}.json").encode())
    rec = {"code": {f: _sha(ROOT / f) for f in CODE}, "plans": _sha_bytes(json.dumps(plans, sort_keys=True).encode()),
           "blocks": blocks.hexdigest()[:16], "planting": planting, "times": times, "sealed": sealed,
           "call_timeout_s": CALL_TIMEOUT_S, "call_mem_gb": CALL_MEM_GB, "rate": matched_tables.RATE}
    fp = _sha_bytes(json.dumps(rec, sort_keys=True).encode())
    yoke.write(OUT / "experiments" / f"{fp}.json", rec)
    return fp, rec


def check_passed():
    """The recorded check pass, if its code, plan and blocks are today's: None otherwise."""
    path = OUT / "check_pass.json"
    if not path.exists():
        return None
    got = json.loads(path.read_text(encoding="utf-8"))
    _, now = experiment(_plans(), "published", "real")
    return got if all(got["experiment"][k] == now[k] for k in ("code", "plans", "blocks")) else None


# --- commands ----------------------------------------------------------------------

def load_judge(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not callable(getattr(mod, "judge", None)):
        raise yoke.Refusal("INVALID_REQUEST", f"{path} defines no judge(looks)")
    return mod.judge


def _sandboxed(path):
    source = Path(path).read_text(encoding="utf-8")
    return lambda cad, searched: Sandbox(source, cad, searched)


def quick_plans(plans, per_class=QUICK_PER_CLASS):
    """The first stage's blocks: the first `per_class` of each class in each session, in block order."""
    out = {}
    for target, p in plans.items():
        keep, n = {}, {}
        for k, c in sorted(p["blocks"].items(), key=lambda x: int(x[0])):
            if n.get(c, 0) < per_class:
                keep[k], n[c] = c, n.get(c, 0) + 1
        out[target] = dict(p, blocks=keep)
    return out


def stage_plans(stage):
    """The development blocks of a stage: all of them ("full") or the first stage's 20 ("quick")."""
    return _plans() if stage == "full" else quick_plans(_plans())


def evaluate(plans, make, say=print, planting="secret", times="chronological", done=None):
    """Every block of the plans scored: ({way of counting: {target: session score}}, {target: [block]}). `done`,
    {target: {block: scored block}}, are blocks already scored by the same code in the same experiment (the quick
    stage's, for a candidate going on to the full blocks): taken as they are, not run again."""
    per_block = {}
    for target, p in plans.items():
        blocks = []
        for k in p["blocks"]:
            if int(k) in (done or {}).get(target, {}):
                blocks.append(done[target][int(k)])
                continue
            t = time.monotonic()
            blocks.append(score_block(target, int(k), make, times, planting))
            say(f"  {target} block {k}: {time.monotonic() - t:.0f} s", flush=True)
        per_block[target] = blocks
    sessions = {how: {target: session_score([view(b, how) for b in per_block[target]], plans[target]["of"])
                      for target in plans} for how in ("open", "production_rules")}
    return sessions, per_block


def _log(name, entry):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def score(path, note="", say=print, stage="full"):
    """A candidate on the development blocks (stage "full"), or on the first stage's 20 (stage "quick"), sandboxed.
    The score ranks by the open count; the production-rules count is kept beside it."""
    plans = stage_plans(stage)
    fp, _ = experiment(plans, "secret", "chronological")
    sha = _sha(path)
    done = None
    if stage == "full":         # the quick stage's blocks, if this candidate has been scored there, are not run again
        quick = trial_blocks(sha, experiment(stage_plans("quick"), "secret", "chronological")[0])
        done = {target: {b["block"]: b for b in bl} for target, bl in (quick or {}).items()}
    started = time.monotonic()
    try:
        sessions, per_block = evaluate(plans, _sandboxed(path), say, done=done)
    except CandidateFailed as e:
        raise yoke.Refusal("INVALID_REQUEST", f"the candidate failed: {e}")
    yoke.write(OUT / "trial_blocks" / f"{sha}_{fp}.json", per_block, indent=None)
    entry = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "candidate": str(path), "sha": sha,
             "experiment": fp, "stage": stage, "note": note, "sessions": sessions["open"],
             "sessions_production_rules": sessions["production_rules"], "score": overall(sessions["open"]),
             "seconds": round(time.monotonic() - started),
             "blocks_reused": sum(len(v) for v in (done or {}).values())}
    _log("trials.jsonl", entry)
    say(json.dumps({"score": entry["score"], **{t: {k: s[k] for k in ("cut", "share", "lowest_rate")}
                                                 for t, s in sessions["open"].items()}}))
    return entry


def _cut_keys(x):
    """A scored block read back from JSON, its cuts numbers again (as matched.CUTS_OURS has them)."""
    if isinstance(x, list):
        return [_cut_keys(v) for v in x]
    if not isinstance(x, dict):
        return x
    cuts = {str(c): c for c in matched.CUTS_OURS}
    if x and all(k in cuts for k in x):
        return {cuts[k]: v for k, v in x.items()}
    return {k: _cut_keys(v) for k, v in x.items()}


def trial_blocks(sha, fp):
    path = OUT / "trial_blocks" / f"{sha}_{fp}.json"
    return _cut_keys(json.loads(path.read_text(encoding="utf-8"))) if path.exists() else None


def _dev_trial(sha, fp):
    rows = [json.loads(x) for x in (OUT / "trials.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()] \
        if (OUT / "trials.jsonl").exists() else []
    return next((t for t in reversed(rows) if t["sha"] == sha and t.get("experiment") == fp), None)


def freeze(path, say=print):
    """The sealed test fixed before it is run: the candidate, the production test and the two-ON-hit control,
    each file's hash and each one's cut, taken from its development score (its matched cut in the sealed target's
    own development session if there is one, else its highest matched cut, else the highest cut tested); the
    sealed experiments' fingerprints (code, plan, every array, both plantings), so final refuses if anything has
    moved; and what counts as the candidate doing better. Refused once frozen or run."""
    proto = OUT / "sealed_protocol.json"
    if proto.exists() or (OUT / "sealed.jsonl").exists():
        raise yoke.Refusal("INVALID_REQUEST", f"{proto} or sealed.jsonl exists: the protocol is fixed once")
    fp, _ = experiment(_plans(), "secret", "chronological")
    sealed = _plans(sealed=True)
    tests = {"candidate": Path(path), "production": CONTROLS / "production.py",
             "two_on_hits": CONTROLS / "two_on_hits.py"}
    frozen = {}
    for name, p in tests.items():
        t = _dev_trial(_sha(p), fp)
        if t is None:
            raise yoke.Refusal("INVALID_REQUEST", f"{p} has no development score in experiment {fp}: score it first")
        cuts = {}
        for target in sealed:
            s = t["sessions"].get(target)
            dev_cuts = [float(v["cut"]) for v in t["sessions"].values() if v["cut"] is not None]
            cuts[target] = (s["cut"] if s and s["cut"] is not None else
                            str(max(dev_cuts)) if dev_cuts else str(max(matched.CUTS_OURS)))
        frozen[name] = {"path": str(p), "sha": _sha(p), "cuts": cuts}
    plantings = ["secret", "setigen"]
    rec = {"made_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "development_experiment": fp,
           "tests": frozen, "plantings": plantings,
           "sealed_experiments": {pl: experiment(sealed, pl, "chronological", sealed=True)[0] for pl in plantings},
           "criterion": "better: the candidate recovers more planted signals, less its extra events (open "
                        "count), than the production test AND than the two-ON-hit control, each at its frozen "
                        "cut, in every sealed session and in both plantings, with its false rate at its frozen "
                        "cut at or under 0.1 a block. Demonstrated: better, every one of those paired "
                        "differences' 95% intervals (over blocks) above zero, and the upper end of its false "
                        "rate's 95% interval at its frozen cut at or under 0.1 a block"}
    yoke.write(proto, rec)
    say(json.dumps(rec, indent=1))
    return rec


def _float_cut(c):
    return next(x for x in matched.CUTS_OURS if float(x) == float(c))


def final(say=print):
    """The frozen protocol on the sealed blocks, once: refused if the sealed blocks have been scored, if there is
    no protocol, or if any test's file or the sealed experiment has changed since it was frozen."""
    log = OUT / "sealed.jsonl"
    if log.exists() and log.read_text(encoding="utf-8").strip():
        raise yoke.Refusal("INVALID_REQUEST", f"{log} already holds a sealed result: the sealed blocks are used once")
    proto_path = OUT / "sealed_protocol.json"
    if not proto_path.exists():
        raise yoke.Refusal("INVALID_REQUEST", "no sealed_protocol.json: run `freeze` first")
    proto = json.loads(proto_path.read_text(encoding="utf-8"))
    for name, t in proto["tests"].items():
        if _sha(t["path"]) != t["sha"]:
            raise yoke.Refusal("INVALID_REQUEST", f"{t['path']} has changed since the protocol was frozen")
    plans = _plans(sealed=True)
    results = {}
    for planting in proto["plantings"]:
        fp, _ = experiment(plans, planting, "chronological", sealed=True)
        if fp != proto["sealed_experiments"][planting]:
            raise yoke.Refusal("INVALID_REQUEST", f"the sealed {planting} experiment has changed since the protocol "
                                                  f"was frozen ({proto['sealed_experiments'][planting]} -> {fp})")
        per, blocks_of = {}, {}
        for name, t in proto["tests"].items():
            sessions, blocks = evaluate(plans, _sandboxed(t["path"]), say, planting=planting)
            blocks_of[name] = {target: [view(b, "open") for b in bl] for target, bl in blocks.items()}
            at = {}
            for target, bl in blocks_of[name].items():
                cut = _float_cut(t["cuts"][target])
                s = sessions["open"][target]
                at[target] = {"frozen_cut": str(cut), "false_rate": s["rates"][str(cut)],
                              "false_interval": s["rate_intervals"][str(cut)],
                              "recovered": sum(_recovered(b, cut) for b in bl),
                              "planted_extra": sum(b.get("planted_extra", {}).get(cut, 0) for b in bl),
                              "credited": sum(_credited(b, cut) for b in bl),
                              "planted": sum(len(b["tones"]) for b in bl)}
            per[name] = {"at_frozen_cuts": at, "sessions_matched_on_sealed (secondary)": sessions}
        cut_of = {n: {tg: _float_cut(c) for tg, c in t["cuts"].items()} for n, t in proto["tests"].items()}
        for target in plans:
            for base in ("production", "two_on_hits"):
                per["candidate"]["at_frozen_cuts"][target][f"against_{base}"] = paired(
                    blocks_of["candidate"][target], blocks_of[base][target], cut_of["candidate"][target],
                    cut_of[base][target])
        c = per["candidate"]["at_frozen_cuts"]
        bases = ("production", "two_on_hits")
        met = all(c[tg]["credited"] > per[b]["at_frozen_cuts"][tg]["credited"] for tg in plans
                  for b in bases) and all(c[tg]["false_rate"] <= matched_tables.RATE for tg in plans)
        shown = met and all(c[tg][f"against_{b}"]["interval"][0] > 0 for tg in plans for b in bases) and \
            all(c[tg]["false_interval"][1] <= matched_tables.RATE for tg in plans)
        results[planting] = {"experiment": fp, "tests": per, "criterion_met": met, "demonstrated": shown}
    entry = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "protocol": proto, "results": results,
             "criterion_met_in_every_planting": all(r["criterion_met"] for r in results.values()),
             "demonstrated_in_every_planting": all(r["demonstrated"] for r in results.values())}
    _log("sealed.jsonl", entry)
    say(json.dumps(results, indent=1))
    return entry


def check(say=print):
    """The production test (onoff.judge) through the scorer, block by block,
    against the matched run's own records of the same blocks: the false
    counts and the three-look statuses at every cut (production rules)
    should be equal, with no event of its refused. Real times and the
    published planting, as the matched runs had them. A pass is recorded
    with the experiment's fingerprint (`evolve.py run --live` refuses
    without one).

    A matched record made before 20 Nov 2026 was read with the DC bin blanked
    by storage chunk, which in 2016's files is not the coarse channel's middle
    (seti.coarse_width). A block that differs, where the two rules blank
    different channels and its record is that old, is read again as its
    record was (reference_copy, kept apart in check_blocks/) and compared
    on that copy; the scorer's own blocks keep the corrected reading. The
    pass records which blocks were compared so."""
    plans = _plans()
    differ, as_read = 0, []

    def compare(target, k, rec, d=None):
        loaded = load_block(target, k, "published", d) if d else None
        got = score_block(target, k, lambda cad, s: InProcess(onoff.judge, cad, s), "real", "published", loaded)
        mine = got["production_rules"]
        theirs_false = {c: len(matched.shared_hits(rec["ours"]["false"][str(c)])) for c in matched.CUTS_OURS}
        theirs_tones = [{c: t["ours"][str(c)]["three_looks"] for c in matched.CUTS_OURS} for t in rec["tones"]]
        return mine["false"] == theirs_false and mine["tones"] == theirs_tones and not got["refused"], got["refused"]

    for target, p in plans.items():
        base = matched.folder(target, p["session"])
        for k in p["blocks"]:
            k = int(k)
            rec = json.loads((base / f"block_{k:03d}.json").read_text(encoding="utf-8"))
            same, refused = compare(target, k, rec)
            note = f" ({refused} events refused)" if refused else ""
            if not same and dc_rules_differ(target, k) and rec.get("finished_utc", "") < DC_RULE_CHANGED:
                say(f"{target} block {k}: different; read again as its record was (DC bin by chunk)", flush=True)
                same, refused = compare(target, k, rec, reference_copy(target, p, k))
                note = " (on the block read as its record was)" + (f" ({refused} events refused)" if refused else "")
                as_read += [f"{target}-{k}"] if same else []
            differ += not same
            say(f"{target} block {k}: {'same' if same else 'DIFFERENT'}{note}", flush=True)
    say(f"{differ} block(s) differ" + (f"; {len(as_read)} compared as their records were read" if as_read else ""))
    if not differ:
        fp, rec = experiment(plans, "published", "real")
        yoke.write(OUT / "check_pass.json", {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                                             "fingerprint": fp, "experiment": rec,
                                             "blocks": sum(len(p["blocks"]) for p in plans.values()),
                                             "compared_as_their_records_were_read": as_read})
    return differ


DC_RULE_CHANGED = "2026-11-20T05:57:22Z"    # fc76dd2: the DC bin by coarse channel, not storage chunk


def dc_rules_differ(target, k):
    """Whether blanking the DC bin by storage chunk (2^20 channels) and by the coarse channel blank different
    channels in this block's slice."""
    d = _dir(target, k)
    h = json.loads((d / "block.json").read_text(encoding="utf-8"))["headers"][0]
    n = np.load(d / "look0.npy", mmap_mode="r").shape[1]
    row = np.zeros((1, n))
    return seti.blank_dc(row, h["first_channel"], h["coarse_channel"]) != seti.blank_dc(row, h["first_channel"], 2 ** 20)


def reference_copy(target, p, k):
    """The block read again as reads before 20 Nov 2026 were (DC bin by storage chunk), searched and planted as
    the cache does, in check_blocks/: for the check only, never scored."""
    d = OUT / "check_blocks" / f"{target}-{k:03d}"
    block_list = seti.blocks(seti.reading.prepare(p["urls"][:1])[0])
    cache_block(target, p["urls"], k, p["blocks"][str(k)], block_list, d=d, dc_by_chunk=True)
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan")
    p = sub.add_parser("plan-sealed")
    p.add_argument("targets", nargs="+")
    p.add_argument("--unused-blocks", action="store_true")
    sub.add_parser("cache").add_argument("--sealed", action="store_true")
    sub.add_parser("plant").add_argument("--sealed", action="store_true")
    sub.add_parser("check")
    s = sub.add_parser("score")
    s.add_argument("candidate")
    s.add_argument("--note", default="")
    s.add_argument("--stage", choices=("quick", "full"), default="full")
    sub.add_parser("freeze").add_argument("candidate")
    sub.add_parser("final")
    a = ap.parse_args(argv)
    if a.cmd == "plan":
        plan()
    elif a.cmd == "plan-sealed":
        plan_sealed(a.targets, a.unused_blocks)
    elif a.cmd == "cache":
        cache(sealed=a.sealed)
    elif a.cmd == "plant":
        plant(sealed=a.sealed)
    elif a.cmd == "check":
        sys.exit(1 if check() else 0)
    elif a.cmd == "score":
        score(a.candidate, a.note, stage=a.stage)
    elif a.cmd == "freeze":
        freeze(a.candidate)
    elif a.cmd == "final":
        final()


if __name__ == "__main__":
    main()
