"""One block, and one hypothesis's two pieces of code, run where the code
can reach nothing else: started by tools/explore.py inside WSL in its own
user, mount, network and process namespaces (`unshare`), as
tools/judge_worker.py is. It

1. reads its orders (the cached block's folder, the hypothesis's signal
   and detector sources) and loads the block's six plain looks (raw
   spectra, their headers, the search's own hits on them);
2. hides every other file (empty file systems over /mnt, /home, /root,
   /run, /tmp, /srv, /opt; a /proc of its own; no network) and compiles
   the two sources, running neither;
3. answers each request in children forked for it alone, each under a
   memory and CPU limit and killed past its time:

   - "trial": the signal's plant(looks, rng, strength) on copies of the
     looks, in one child; what it changed comes back over a pipe inside
     WSL, with where it says it put the signal (its truth). This worker,
     not the hypothesis, then runs the production search on every changed
     look and the production cadence test on the six, and says for each
     planted signal whether a candidate lies on it; then the detector's
     detect(looks), in another child that is given the planted looks and
     nothing else, and the best score it gives on each planted signal.
     The cadence test is run at each cut in CUTS, from the production
     cut down to 6, so tools/explore.py
     can compare the two at the same false rate;
   - "detect": the detector on the plain looks, in the order asked (the
     true one for a search, a wrong choice of ON looks for a control);
   - "measure": an observation's measure(looks) on the plain looks, in the
     order asked: one number, nothing planted;
   - "pipeline": the production cadence test on the plain looks' own hits,
     in the order asked, at each cut in CUTS: its candidate counts (a
     wrong order is the pipeline's control, the true order its workload).

A planted signal the conventional search already had a candidate on in
the plain looks is not counted as found by it; tools/explore.py does the
same for the detector, against its own detections on the plain looks.

What goes back is numbers only: never a look, never the code's own objects.

    python explore_worker.py      (tools/explore.py starts it; one JSON request a line on stdin, one answer a line out)
"""
import json
import os
import resource
import select
import signal
import struct
import subprocess
import sys
import time

HIDE = ("/mnt", "/home", "/root", "/run", "/tmp", "/srv", "/opt")
MAX_TRUTH = 50
MAX_DETECTIONS = 1000
MAX_BAND_MHZ = 0.1          # a planted signal's band is at most 100 kHz: wider says nothing about where it is
TOL_MHZ = 6e-6              # matched's frequency tolerance, for a signal given as one frequency
CUT = 10.0                  # the production search's cut: hits under it are shadow hits
CUTS = (10.0, 9.0, 8.0, 7.0, 6.0)  # the cadence test's cuts. Not 5, the search's shadow floor: no shadow hits are
                                   # left there, and its cadence test takes about 75 s a call against 3 s at 6


def _reply(out, obj):
    out.write(json.dumps(obj) + "\n")
    out.flush()


def _hide():
    for d in HIDE:
        if os.path.isdir(d):
            subprocess.run(["mount", "-t", "tmpfs", "-o", "size=1m,mode=0555", "none", d], check=True)
    for k in list(os.environ):
        if k not in ("PATH", "LANG"):
            del os.environ[k]


def _number(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v and abs(v) != float("inf") else None


def _write_all(fd, data):
    view = memoryview(data)
    while view:
        view = view[os.write(fd, view):]


def _limits(mem_bytes, cpu_s):
    resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s + 1))


def _run_child(body, timeout_s, mem_bytes):
    """body(w) in a forked child under the limits, writing its answer to w; (bytes written, error or None, cost)."""
    r, w = os.pipe()
    t0 = time.monotonic()
    pid = os.fork()
    if pid == 0:
        os.close(r)
        try:
            _limits(mem_bytes, int(timeout_s) + 1)
            body(w)
        except BaseException as e:      # the hypothesis's own failure, reported
            try:
                msg = json.dumps({"error": f"{type(e).__name__}: {str(e)[:1000]}"}).encode()
                _write_all(w, struct.pack("<Q", len(msg)) + msg)
            except BaseException:
                pass
        os._exit(0)
    os.close(w)
    chunks, killed = [], False
    while True:
        left = timeout_s - (time.monotonic() - t0)
        if left <= 0:
            os.kill(pid, signal.SIGKILL)
            killed = True
            break
        ready, _, _ = select.select([r], [], [], left)
        if ready:
            b = os.read(r, 1 << 22)
            if not b:
                break
            chunks.append(b)
    os.close(r)
    _, status, ru = os.wait4(pid, 0)
    cost = {"wall_s": round(time.monotonic() - t0, 3), "cpu_s": round(ru.ru_utime + ru.ru_stime, 3),
            "max_rss_mb": round(ru.ru_maxrss / 1024, 1)}
    if killed:
        return b"", f"over its time ({timeout_s} s)", cost
    data = b"".join(chunks)
    if len(data) < 8:
        return b"", f"no answer (exit status {status}: its memory limit, or it ended itself)", cost
    return data, None, cost


def _framed(data):
    """The child's answer: a JSON header, then any raw bytes after it."""
    n = struct.unpack("<Q", data[:8])[0]
    head = json.loads(data[8:8 + n].decode())
    return head, data[8 + n:]


def main():
    out = sys.stdout
    orders = json.loads(sys.stdin.readline())
    sys.path.insert(0, orders["project"])
    import math  # noqa: F401  what the hypotheses may use, loaded before the files are hidden
    import bisect, collections, dataclasses, functools, heapq, itertools, statistics, typing  # noqa: F401,E401
    import numpy as np
    import numpy.fft, numpy.linalg, numpy.polynomial, numpy.random, numpy.ma  # noqa: F401,E401
    import onoff
    import searching
    folder = orders["block"]
    rec = json.loads(open(os.path.join(folder, "block.json"), encoding="utf-8").read())
    heads = rec["headers"]
    raws, flats = [], []
    for j in range(6):
        a = np.load(os.path.join(folder, f"look{j}.npy")).astype(np.float32)
        h = heads[j]
        n_f, first, per = a.shape[1], int(h.get("first_channel") or 0), int(h.get("coarse_channel") or 0)
        centre = per // 2 - first if per else -1        # the receiver's spike, blanked as seti.blank_dc does
        if 0 < centre < n_f - 1:
            a[:, centre] = (a[:, centre - 1] + a[:, centre + 1]) / 2
        a.setflags(write=False)
        raws.append(a)
        f = searching.flatten(a.astype(np.float64)).astype(np.float32)
        f.setflags(write=False)
        flats.append(f)
    plain_hits = rec["hits"]
    shape = raws[0].shape

    def judged(hits_by_look, flats_by_look, order, tstarts, cut):
        """The cadence test's candidates at `cut`, look order[pos] at position pos with start time tstarts[pos]."""
        return [e for e in onoff.judge(
            [onoff.Look([dict(x, shadow=x["snr"] < cut) for x in hits_by_look[j]], t, heads[j]["fch1"],
                        heads[j]["foff"], heads[j]["tsamp"], flats_by_look[j], pos)
             for pos, (j, t) in enumerate(zip(order, tstarts))]) if e["label"] == "candidate"]

    true_ts = [heads[j]["tstart"] for j in range(6)]
    plain_cands = {}        # the plain looks' candidates at each cut, made at the first trial (about 40 s a cut on a
                            # crowded block): a worker that only detects never needs them

    def plain_at(c):
        if c not in plain_cands:
            plain_cands[c] = [e["frequency_mhz"] for e in judged(plain_hits, flats, range(6), true_ts, c)]
        return plain_cands[c]
    _hide()
    codes = {}
    for role, fn in (("signal", "plant"), ("detector", "detect"), ("measure", "measure")):
        if not orders.get(role):
            continue
        try:
            codes[role] = (compile(orders[role], f"{role}.py", "exec"), fn)
        except BaseException as e:
            _reply(out, {"error": f"the {role} does not compile: {type(e).__name__}: {str(e)[:1000]}"})
            return
    _reply(out, {"ready": True, "shape": list(shape)})
    timeout_s, mem = float(orders.get("timeout_s", 120)), int(orders.get("mem_gb", 6) * 1024 ** 3)

    def looks_for(order, tstarts, arrays):
        return [{"spectra": arrays[j], "fch1": heads[j]["fch1"], "foff": heads[j]["foff"], "tsamp": heads[j]["tsamp"],
                 "tstart": float(t), "position": pos, "on": pos % 2 == 0} for pos, (j, t) in enumerate(zip(order, tstarts))]

    def call(role, arg):
        if role not in codes:
            raise NameError(f"no {role} was given")
        code, fn = codes[role]
        namespace = {"__name__": role}
        exec(code, namespace)
        f = namespace.get(fn)
        if not callable(f):
            raise NameError(f"the {role} defines no {fn}")
        return f(*arg)

    def detect(arrays, order, tstarts):
        def body(w):
            got = call("detector", (looks_for(order, tstarts, arrays),))
            if not isinstance(got, (list, tuple)):
                raise TypeError("detect must return a list of detections")
            clean = []
            for d in list(got)[:MAX_DETECTIONS]:
                if isinstance(d, dict):
                    f, s = _number(d.get("frequency_mhz")), _number(d.get("score"))
                    if f is not None and s is not None:
                        clean.append({"frequency_mhz": f, "score": s})
            msg = json.dumps({"detections": clean}).encode()
            _write_all(w, struct.pack("<Q", len(msg)) + msg)
        data, err, cost = _run_child(body, timeout_s, mem)
        if err:
            return None, err, cost
        head, _ = _framed(data)
        return head.get("detections"), head.get("error"), cost

    def plant(strength, seed):
        tstarts = [h["tstart"] for h in heads]

        def body(w):
            arrays = [a.copy() for a in raws]
            looks = looks_for(range(6), tstarts, arrays)
            truth = call("signal", (looks, np.random.default_rng(seed), strength))
            changed = [j for j in range(6) if looks[j]["spectra"] is not arrays[j]
                       or not np.array_equal(looks[j]["spectra"], raws[j])]
            body_bytes = []
            for j in changed:
                a = np.asarray(looks[j]["spectra"], dtype=np.float32)
                if a.shape != shape:
                    raise ValueError(f"look {j} came back {a.shape}, not {shape}")
                body_bytes.append(np.ascontiguousarray(a).tobytes())
            msg = json.dumps({"truth": truth, "changed": changed}, default=float).encode()
            _write_all(w, struct.pack("<Q", len(msg)) + msg)
            for b in body_bytes:
                _write_all(w, b)
        data, err, cost = _run_child(body, timeout_s, mem)
        if err:
            return None, None, err, cost
        head, rest = _framed(data)
        if "error" in head:
            return None, None, head["error"], cost
        size = shape[0] * shape[1] * 4
        changed = [int(j) for j in head.get("changed", [])]
        if len(rest) != size * len(changed) or any(not 0 <= j < 6 for j in changed):
            return None, None, "the planted looks did not come back whole", cost
        arrays = list(raws)
        for i, j in enumerate(changed):
            a = np.frombuffer(rest[i * size:(i + 1) * size], dtype=np.float32).reshape(shape)
            if not np.all(np.isfinite(a)):
                return None, None, f"look {j} came back with values that are not finite", cost
            arrays[j] = a
        return arrays, (changed, head.get("truth")), None, cost

    def bands(truth):
        """Each planted signal as [lo, hi] MHz, from what the signal said; None if it said nothing usable."""
        if not isinstance(truth, list) or not truth or len(truth) > MAX_TRUTH:
            return None
        out_ = []
        for t in truth:
            if not isinstance(t, dict):
                return None
            band = t.get("band")
            if isinstance(band, (list, tuple)) and len(band) == 2:
                lo, hi = sorted((_number(band[0]), _number(band[1])), key=lambda x: (x is None, x))
                if lo is None or hi is None:
                    return None
            else:
                f = _number(t.get("frequency_mhz"))
                if f is None:
                    return None
                lo, hi = f, f
            if hi - lo > MAX_BAND_MHZ:
                return None
            out_.append((lo - TOL_MHZ, hi + TOL_MHZ))
        return out_

    def conventional(arrays, changed):
        """The production search on every changed look and the cadence test on the six, in true order, at each
        cut: {cut: candidates}."""
        hits, fl = list(plain_hits), list(flats)
        for j in changed:
            h, details = heads[j], {}
            hits[j] = searching.search(arrays[j].astype(np.float64), h["foff"], h["tsamp"], h["fch1"],
                                       details=details)
            fl[j] = details["flat"]
        return {c: judged(hits, fl, range(6), true_ts, c) for c in CUTS}

    for line in sys.stdin:
        if not line.strip():
            continue
        req = json.loads(line)
        t0 = time.monotonic()
        if req.get("op") == "trial":
            arrays, planted, err, cost = plant(float(req["strength"]), int(req["seed"]))
            if err:
                _reply(out, {"error": f"plant: {err}", "cost": {"plant": cost}})
                continue
            changed, truth = planted
            where = bands(truth)
            if where is None:
                _reply(out, {"error": "plant said nothing usable about where it put the signal "
                                      f"(a list of 1-{MAX_TRUTH} items, each a frequency_mhz or a band of at most "
                                      f"{MAX_BAND_MHZ * 1e3:g} kHz)", "cost": {"plant": cost}})
                continue
            t1 = time.monotonic()
            found = conventional(arrays, changed)
            search_s = round(time.monotonic() - t1, 2)
            conv_at = {str(c): [any(lo <= e["frequency_mhz"] <= hi for e in found[c])  # a candidate the plain
                                and not any(lo <= f <= hi for f in plain_at(c))     # looks had at that cut
                                for lo, hi in where] for c in CUTS}                    # is not a recovery
            dets, derr, dcost = detect(arrays, list(range(6)), [h["tstart"] for h in heads])
            if derr:
                _reply(out, {"error": f"detect: {derr}", "cost": {"plant": cost, "detect": dcost}})
                continue
            best = [max((d["score"] for d in dets if lo <= d["frequency_mhz"] <= hi), default=None) for lo, hi in where]
            _reply(out, {"signals": len(where), "bands": where, "changed": changed,
                         "conventional": conv_at[str(CUT)], "conventional_at": conv_at,
                         "detector_best": best,
                         "cost": {"plant": cost, "detect": dcost, "search_s": search_s,
                                  "wall_s": round(time.monotonic() - t0, 2)}})
        elif req.get("op") == "measure":
            order = [int(j) for j in req["order"]]
            tstarts = [float(t) for t in req["tstarts"]]

            def body(w):
                v = _number(call("measure", (looks_for(order, tstarts, raws),)))
                if v is None:
                    raise TypeError("measure must return one finite number")
                msg = json.dumps({"value": v}).encode()
                _write_all(w, struct.pack("<Q", len(msg)) + msg)
            data, err, mcost = _run_child(body, timeout_s, mem)
            head = _framed(data)[0] if not err else {}
            err = err or head.get("error")
            _reply(out, {"error": f"measure: {err}", "cost": {"measure": mcost}} if err else
                   {"value": head["value"], "cost": {"measure": mcost}})
        elif req.get("op") == "detect":
            order = [int(j) for j in req["order"]]
            dets, derr, dcost = detect(raws, order, [float(t) for t in req["tstarts"]])
            if derr:
                _reply(out, {"error": f"detect: {derr}", "cost": {"detect": dcost}})
                continue
            dets.sort(key=lambda d: -d["score"])
            _reply(out, {"detections": dets, "max_score": dets[0]["score"] if dets else None,
                         "cost": {"detect": dcost}})
        elif req.get("op") == "pipeline":
            order = [int(j) for j in req["order"]]
            tstarts = [float(t) for t in req["tstarts"]]
            _reply(out, {"candidates": {str(c): len(judged(plain_hits, flats, order, tstarts, c)) for c in CUTS}})
        else:
            _reply(out, {"error": f"unknown op {req.get('op')!r}"})


if __name__ == "__main__":
    main()
