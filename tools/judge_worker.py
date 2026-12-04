"""A candidate cadence test run where it can reach nothing but one set of
looks: started by tools/discovery.py inside WSL, in its own user, mount,
network and process namespaces (`unshare`), it

1. reads its orders (the staging folder of one set of looks, plain or
   planted, never both; the candidate's source) and loads them;
2. hides every other file: empty file systems over /mnt (the Windows disks,
   where the planted signals' record and the sealed blocks are), /home,
   /root, /run, /tmp, /srv and /opt; a /proc of its own; no network;
3. answers each request (an arrangement of the looks, their start times,
   the cut) in a child forked for that request alone, so nothing a candidate
   keeps survives from one call to the next. The candidate's module is run
   in that child too, under its limits: the worker only compiles it. The
   child has a memory and CPU limit and is killed past its time.

What goes back is only each event's label, frequency, drift, seed position
and matches, as plain numbers: the scorer counts and checks them itself.

    python judge_worker.py      (the scorer starts it; one JSON request a line on stdin, one answer a line on stdout)
"""
import json
import os
import resource
import select
import signal
import subprocess
import sys
import time

HIDE = ("/mnt", "/home", "/root", "/run", "/tmp", "/srv", "/opt")
MAX_EVENTS = 20000
MAX_ANSWER = 64 * 1024 * 1024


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


def _int_or_none(x):
    if x is None:
        return None
    if isinstance(x, bool):
        raise TypeError("a match is a hit index or None")
    return int(x)


def _number(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v and abs(v) != float("inf") else None


def _clean(events):
    """Only what the scorer reads, as plain JSON numbers."""
    if not isinstance(events, (list, tuple)):
        raise TypeError("judge must return a list of events")
    if len(events) > MAX_EVENTS:
        raise ValueError(f"more than {MAX_EVENTS} events")
    out = []
    for e in events:
        label = e.get("label")
        out.append({"label": label if isinstance(label, str) else None,
                    "frequency_mhz": _number(e.get("frequency_mhz")), "drift_hz_s": _number(e.get("drift_hz_s")),
                    "seed_position": _int_or_none(e.get("seed_position")),
                    "matches": [_int_or_none(m) for m in list(e.get("matches") or [])][:6]})
    return out


def _child(w, code, looks_of, req, mem_bytes, cpu_s):
    resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s + 1))
    try:
        looks = looks_of(req)
        del req
        namespace = {"__name__": "candidate"}
        exec(code, namespace)
        if not callable(namespace.get("judge")):
            raise NameError("the candidate defines no judge(looks)")
        got = {"events": _clean(namespace["judge"](looks))}
    except BaseException as e:      # the candidate's own failure, reported, never the worker's
        got = {"error": f"{type(e).__name__}: {str(e)[:1000]}"}
    data = json.dumps(got).encode()[:MAX_ANSWER]
    view = memoryview(data)
    while view:
        view = view[os.write(w, view):]
    os._exit(0)


def _one(code, looks_of, req, timeout_s, mem_bytes):
    r, w = os.pipe()
    t0 = time.monotonic()
    pid = os.fork()
    if pid == 0:
        os.close(r)
        _child(w, code, looks_of, req, mem_bytes, int(timeout_s) + 1)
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
            b = os.read(r, 1 << 20)
            if not b:
                break
            chunks.append(b)
    os.close(r)
    _, status, ru = os.wait4(pid, 0)
    cost = {"wall_s": round(time.monotonic() - t0, 4), "cpu_s": round(ru.ru_utime + ru.ru_stime, 4),
            "max_rss_mb": round(ru.ru_maxrss / 1024, 1)}
    if killed:
        return {"error": f"over its time ({timeout_s} s)", "cost": cost}
    try:
        got = json.loads(b"".join(chunks).decode())
    except ValueError:
        got = {"error": f"no answer (exit status {status}: killed by its memory limit, or it ended itself)"}
    got["cost"] = cost
    return got


def main():
    out = sys.stdout
    orders = json.loads(sys.stdin.readline())
    sys.path.insert(0, orders["project"])
    import math  # noqa: F401  the imports a candidate may use, loaded before the files are hidden
    import bisect, collections, dataclasses, functools, heapq, itertools, statistics, typing  # noqa: F401,E401
    import numpy as np
    import numpy.fft, numpy.linalg, numpy.polynomial, numpy.random, numpy.ma  # noqa: F401,E401
    import onoff
    import searching  # noqa: F401
    stage = orders["staging"]
    meta = json.loads(open(os.path.join(stage, "looks.json"), encoding="utf-8").read())
    flats = []
    for j in range(6):
        a = np.load(os.path.join(stage, f"look{j}.npy"))
        a.setflags(write=False)
        flats.append(a)
    hits = meta["hits"]
    source = orders["candidate"]
    _hide()
    try:
        code = compile(source, "candidate.py", "exec")      # compiled only: it is run in each call's child
    except BaseException as e:
        _reply(out, {"error": f"the candidate does not compile: {type(e).__name__}: {str(e)[:1000]}"})
        return
    _reply(out, {"ready": True})

    def looks_of(req):
        cut = req["cut"]
        looks = []
        for pos, (j, t) in enumerate(zip(req["order"], req["tstarts"])):
            h = meta["headers"][j]
            lk = onoff.Look([dict(x, shadow=x["snr"] < cut) for x in hits[j]], t, h["fch1"], h["foff"], h["tsamp"],
                            flats[j], pos)
            looks.append(lk)
        return looks

    timeout_s, mem = float(orders.get("timeout_s", 120)), int(orders.get("mem_gb", 6) * 1024 ** 3)
    for line in sys.stdin:
        if not line.strip():
            continue
        _reply(out, _one(code, looks_of, json.loads(line), timeout_s, mem))


if __name__ == "__main__":
    main()
