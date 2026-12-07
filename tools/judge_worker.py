"""A candidate cadence test run where it can reach nothing but the looks of one call: started by tools/discovery.py
inside WSL with an empty environment, in its own user, mount, network and process namespaces (`unshare`), it

1. reads its orders (the staging folder of one set of looks, plain or planted, never both; the candidate's
   source) and loads the modules a candidate may use;
2. forks its judge before any look is read: a process holding the candidate's compiled source and those modules,
   nothing of the block. The judge hides every file (empty file systems over /mnt, where the planted signals'
   record and the sealed blocks are, /home, /root, /run, /tmp, /srv, /opt, /var/tmp and /dev/shm, in a mount
   namespace of its own), clears its environment and locks that in: a nested user and mount namespace (where
   those mounts cannot be undone), an unprivileged id, no capabilities and no way to gain any, and no process
   can read it through /proc;
3. reads the looks, then hides and locks itself the same way;
4. answers each request (an arrangement of the looks, their start times, the cut): it builds that call's looks
   and sends them, pickled, through a pipe made for the call alone to a child the judge forks for it. The child
   is given only those looks, never the request, the order, the other looks or an earlier call's answer: stdin
   and stdout are /dev/null (a print cannot forge an answer), every descriptor but its own two pipes is closed,
   it can write no file and fork nothing, and it runs under a memory and CPU limit and is killed past its time.
   Its answer goes straight back to this process; the judge reports only its cost, or that it failed.

What goes back is only each event's label, frequency, drift, seed position and matches, as plain numbers: the
scorer counts and checks them itself.

    python judge_worker.py      (the scorer starts it; one JSON request a line on stdin, one answer a line on stdout)
"""
import json
import os
import pickle
import resource
import select
import signal
import socket
import struct
import subprocess
import sys
import time

HIDE = ("/mnt", "/home", "/root", "/run", "/tmp", "/srv", "/opt", "/var/tmp", "/dev/shm")
MAX_EVENTS = 20000
MAX_ANSWER = 64 * 1024 * 1024
CLONE_NEWNS, CLONE_NEWUSER = 0x00020000, 0x10000000
PR_SET_NO_NEW_PRIVS = 38
PR_SET_DUMPABLE = 4
INNER_UID = 1000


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


def _lock():
    """After _hide: a nested user and mount namespace, which locks every mount made so far (one made in a more
    privileged namespace cannot be unmounted from a less privileged one), then an unprivileged id there, no
    capabilities and no way to gain any, and not dumpable. Code run after this cannot undo the hiding even if it
    reaches libc."""
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    uid, gid = os.getuid(), os.getgid()
    if libc.unshare(CLONE_NEWUSER | CLONE_NEWNS) != 0:
        raise OSError(ctypes.get_errno(), "unshare of the nested namespace failed")
    for name, text in (("setgroups", "deny"), ("uid_map", f"{INNER_UID} {uid} 1"), ("gid_map", f"{INNER_UID} {gid} 1")):
        with open(f"/proc/self/{name}", "w") as f:
            f.write(text)

    class Header(ctypes.Structure):
        _fields_ = [("version", ctypes.c_uint32), ("pid", ctypes.c_int)]

    class Data(ctypes.Structure):
        _fields_ = [("effective", ctypes.c_uint32), ("permitted", ctypes.c_uint32), ("inheritable", ctypes.c_uint32)]
    if libc.capset(ctypes.byref(Header(0x20080522, 0)), (Data * 2)()) != 0:       # every capability set empty
        raise OSError(ctypes.get_errno(), "capset failed")
    if libc.prctl(PR_SET_NO_NEW_PRIVS, 1, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), "PR_SET_NO_NEW_PRIVS failed")
    if libc.prctl(PR_SET_DUMPABLE, 0, 0, 0, 0) != 0:
        raise OSError(ctypes.get_errno(), "PR_SET_DUMPABLE failed")


def _own_mounts():
    """The judge's own mount namespace, so its hiding does not hide the looks' files from the worker."""
    import ctypes
    if ctypes.CDLL(None, use_errno=True).unshare(CLONE_NEWNS) != 0:
        raise OSError(ctypes.get_errno(), "unshare of the judge's mount namespace failed")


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


def _write_all(fd, data):
    view = memoryview(data)
    while view:
        view = view[os.write(fd, view):]


def _read_exact(fd, n):
    chunks, got = [], 0
    while got < n:
        b = os.read(fd, min(n - got, 1 << 22))
        if not b:
            raise EOFError("the pipe closed")
        chunks.append(b)
        got += len(b)
    return b"".join(chunks)


def _read_all(fd):
    chunks = []
    while True:
        b = os.read(fd, 1 << 22)
        if not b:
            return b"".join(chunks)
        chunks.append(b)


def _send(fd, obj):
    msg = json.dumps(obj).encode()
    _write_all(fd, struct.pack("<Q", len(msg)) + msg)


def _recv(fd):
    return json.loads(_read_exact(fd, struct.unpack("<Q", _read_exact(fd, 8))[0]).decode())


def _shut_in(*keep):
    """In the child about to run the candidate: stdin and stdout /dev/null, every descriptor but `keep` closed, no
    file written (RLIMIT_FSIZE 0), no process forked (RLIMIT_NPROC 0)."""
    null = os.open(os.devnull, os.O_RDWR)
    for fd in (0, 1, 2):
        os.dup2(null, fd)
    top = resource.getrlimit(resource.RLIMIT_NOFILE)[0]
    top = top if 0 < top < 1 << 20 else 4096
    low = 3
    for k in sorted(keep):
        os.closerange(low, k)
        low = k + 1
    os.closerange(low, top)
    resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))
    resource.setrlimit(resource.RLIMIT_NPROC, (0, 0))


def _child(code, req, ans, mem_bytes, cpu_s):
    """The candidate on one call's looks, read from `req`; its answer, as JSON, written to `ans`."""
    try:
        _shut_in(req, ans)
        resource.setrlimit(resource.RLIMIT_AS, (mem_bytes, mem_bytes))
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s + 1))
        n = struct.unpack("<Q", _read_exact(req, 8))[0]
        looks = pickle.loads(_read_exact(req, n))
        os.close(req)
        for lk in looks:
            lk.flat.setflags(write=False)
        namespace = {"__name__": "candidate"}
        exec(code, namespace)
        if not callable(namespace.get("judge")):
            raise NameError("the candidate defines no judge(looks)")
        got = {"events": _clean(namespace["judge"](looks))}
    except BaseException as e:      # the candidate's own failure, reported, never the worker's
        got = {"error": f"{type(e).__name__}: {str(e)[:1000]}"}
    try:
        _write_all(ans, json.dumps(got).encode()[:MAX_ANSWER])
    except BaseException:
        pass
    os._exit(0)


def _judge(sock, code, timeout_s, mem_bytes):
    """The judge: forked before any look is read. For each call the worker sends two pipe ends (the looks in, the
    answer out); a child forked for that call alone reads the one and writes the other. The judge reads neither:
    it reports only the child's cost, or that it ran out of time."""
    _own_mounts()
    _hide()
    _lock()
    while True:
        try:
            _, fds, _, _ = socket.recv_fds(sock, 16, 2)
        except OSError:
            os._exit(0)
        if len(fds) != 2:
            os._exit(0)
        req, ans = fds
        t0 = time.monotonic()
        pid = os.fork()
        if pid == 0:
            sock.close()
            _child(code, req, ans, mem_bytes, int(timeout_s) + 1)
        os.close(req)
        os.close(ans)
        killed = False
        while True:         # the child waited for at most timeout_s, then killed
            left = timeout_s - (time.monotonic() - t0)
            done, status, ru = os.wait4(pid, os.WNOHANG)
            if done:
                break
            if left <= 0:
                os.kill(pid, signal.SIGKILL)
                _, status, ru = os.wait4(pid, 0)
                killed = True
                break
            time.sleep(min(0.01, left))
        cost = {"wall_s": round(time.monotonic() - t0, 4), "cpu_s": round(ru.ru_utime + ru.ru_stime, 4),
                "max_rss_mb": round(ru.ru_maxrss / 1024, 1)}
        _send(sock.fileno(), {"killed": killed, "status": status, "cost": cost})


def main():
    for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[k] = "1"     # numpy's thread pool would make the nested namespace impossible (one thread only)
    out = sys.stdout
    os.chdir("/")               # a directory kept open would reach under the hiding mounts
    orders = json.loads(sys.stdin.readline())
    sys.path.insert(0, orders["project"])
    import math  # noqa: F401  the imports a candidate may use, loaded before the files are hidden
    import bisect, collections, dataclasses, functools, heapq, itertools, statistics, typing  # noqa: F401,E401
    import numpy as np
    import numpy.fft, numpy.linalg, numpy.polynomial, numpy.random, numpy.ma  # noqa: F401,E401
    import onoff
    import searching  # noqa: F401
    stage, source = orders["staging"], orders["candidate"]
    timeout_s, mem = float(orders.get("timeout_s", 120)), int(orders.get("mem_gb", 6) * 1024 ** 3)
    del orders
    try:
        code = compile(source, "candidate.py", "exec")      # compiled only: it is run in each call's child
    except BaseException as e:
        _reply(out, {"error": f"the candidate does not compile: {type(e).__name__}: {str(e)[:1000]}"})
        return
    del source
    mine, theirs = socket.socketpair(socket.AF_UNIX, socket.SOCK_STREAM)
    if os.fork() == 0:          # the judge, before any look is read
        mine.close()
        null = os.open(os.devnull, os.O_RDWR)
        os.dup2(null, 0)
        os.dup2(null, 1)
        _judge(theirs, code, timeout_s, mem)
        os._exit(0)
    theirs.close()
    del code
    meta = json.loads(open(os.path.join(stage, "looks.json"), encoding="utf-8").read())
    flats = []
    for j in range(6):
        a = np.load(os.path.join(stage, f"look{j}.npy"))
        a.setflags(write=False)
        flats.append(a)
    hits = meta["hits"]
    _hide()
    _lock()
    _reply(out, {"ready": True})

    def looks_of(req):
        cut = req["cut"]
        looks = []
        for pos, (j, t) in enumerate(zip(req["order"], req["tstarts"])):
            h = meta["headers"][j]
            looks.append(onoff.Look([dict(x, shadow=x["snr"] < cut) for x in hits[j]], t, h["fch1"], h["foff"],
                                    h["tsamp"], flats[j], pos))
        return looks

    def one(req):
        blob = pickle.dumps(looks_of(req), protocol=pickle.HIGHEST_PROTOCOL)
        req_r, req_w = os.pipe()
        ans_r, ans_w = os.pipe()
        socket.send_fds(mine, [b"c"], [req_r, ans_w])
        os.close(req_r)
        os.close(ans_w)
        try:
            _write_all(req_w, struct.pack("<Q", len(blob)) + blob)
        except BrokenPipeError:     # the child ended before reading it all: its answer says why
            pass
        os.close(req_w)
        data = _read_all(ans_r)     # to its end: the child's exit, or the judge killing it past its time
        os.close(ans_r)
        head = _recv(mine.fileno())
        if head["killed"]:
            return {"error": f"over its time ({timeout_s} s)", "cost": head["cost"]}
        try:
            got = json.loads(data.decode())
        except ValueError:
            got = {"error": f"no answer (exit status {head['status']}: killed by its memory limit, or it ended itself)"}
        if not isinstance(got, dict):
            got = {"error": "no answer"}
        got["cost"] = head["cost"]
        return got

    for line in sys.stdin:
        if not line.strip():
            continue
        _reply(out, one(json.loads(line)))


if __name__ == "__main__":
    main()
