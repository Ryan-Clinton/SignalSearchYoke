"""A proposal's call time, measured before it is tested, for both research domains (research_domain.py, R5, and
research_domain_r4.py, R4), through their feasible().

x0055 (29 December 2026) and x0070 (31 December) each failed a whole hypothesis by one call over CALL_S, after
several blocks had passed: a proposer is told the limit but never runs its code, so it cannot see how close it is.
The hub decided on 31 December 2026 to time the code before the test, with what the engine already has. A worker
on a synthetic block (never a test block: the engine's feasible() rule) runs the proposal's detector (or, for an
observation, its measure) once, and the CPU seconds of that call (the judged child's cpu_s) are read. Code over
HALF of CALL_S is refused, with the seconds, the limit and the block's size in the reason, so the model's second
ask sees them. The engine asks feasible() once per version of the code.

The synthetic blocks are made here, from a fixed seed, once, and kept beside the real ones but outside every
listing. Each is as large as a real block and as crowded as the busiest one (R5: HIP 17147 block 60, the slowest
block of live27b's crowded stage, 2,000 search hits in every look; R4: the 13 beams' noise and band shape as read
on 31 December 2026 from the slowest block of x0005). Nothing in them comes from a block's data: only its size,
its noise level and how many lines it holds.
"""
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np

HALF = 0.5                  # code over this share of CALL_S is refused: real blocks vary, and plantings cost more
SEED = 20261231


def _module_of(engine):
    return sys.modules[type(engine).__module__]


def measured(engine, record, sources, block):
    """(role, cpu seconds or None, over the limit): the proposal's detector, or its measure, once on `block`.
    None when there is nothing to time, or the call could not be timed for a reason that is not its own time (the
    worker did not start, the code failed on the block): the test then says what it says."""
    role = "detector" if "detector" in sources else "measure" if "measure" in sources else None
    if role is None:
        return None
    op = "detect" if role == "detector" else "measure"
    mod = _module_of(engine)
    failed, contended = getattr(mod, "Failed", RuntimeError), getattr(mod, "Contended", ())
    try:
        w = engine.worker({role: sources[role]}, str(block), record)
    except Exception as e:                      # the infrastructure, not the proposal
        engine.say(f"  call time not measured: the worker did not start ({str(e)[:200]})")
        return None
    try:
        got = w.ask({"op": op})
    except contended:                           # it had under half its CPU when the limit came: not its own time
        return op, None, False
    except failed as e:
        if "over its time" in str(e):
            return op, None, True
        return None                             # an error of the code's own: the test reports it
    finally:
        w.close()
    cpu = ((got.get("cost") or {}).get(op) or {}).get("cpu_s")
    return op, (float(cpu) if cpu is not None else None), False


def too_slow(engine, record, sources, block, size):
    """None, or why the proposal is refused: its call took more than HALF of CALL_S on the synthetic block, whose
    size and crowding are described by `size`."""
    got = measured(engine, record, sources, block)
    if got is None:
        return None
    op, cpu, over = got
    limit = float(engine.d.CALL_S)
    if over:
        took = f"went over its time ({limit:g} s of CPU)"
    elif cpu is not None and cpu > HALF * limit:
        took = f"took {cpu:.0f} s of CPU"
    else:
        return None
    return (f"{op} {took} on one call on a synthetic block {size}. Each call has {limit:g} s, and code over half of "
            f"that ({HALF * limit:g} s) on this block is refused before it is tested: real blocks vary, the test calls "
            "it again on every planted and independent version, and one call over the limit fails the whole "
            "hypothesis. Make it faster.")


def _band(n):
    """A band shape like the instruments': flat through the middle, falling to about half at each end."""
    x = np.linspace(-1.0, 1.0, n)
    return (1.0 - 0.5 * np.clip((np.abs(x) - 0.9) / 0.1, 0.0, 1.0) ** 2).astype(np.float64)


def _lines(rng, a, base, sigma, n_lines, rate_max, width_max, snr_min, rows=None):
    """Drifting lines of heavy-tailed strength added to the spectra `a` (time x channel)."""
    n_t, n_f = a.shape
    for _ in range(n_lines):
        snr = min(snr_min * (1.0 + rng.pareto(1.5)), 2000.0)
        w = int(rng.integers(1, width_max + 1))
        rate = rng.uniform(-rate_max, rate_max) if rng.random() < 0.8 else 0.0
        c0 = rng.uniform(n_f // 100, n_f - n_f // 100 - w)
        amp = snr * sigma / (np.sqrt(n_t) * np.sqrt(w))
        for t in (range(n_t) if rows is None else rows):
            c = int(c0 + rate * t)
            if 0 <= c < n_f - w:
                a[t, c:c + w] += amp * base[c:c + w]


def _crowd(rng, shared, a, base, sigma, lines, spikes, bursts, rate_max):
    """Lines (most of them the same in every look or beam, as interference is), single bright pixels and short
    broadband bursts."""
    n_t, n_f = a.shape
    _lines(np.random.default_rng(shared), a, base, sigma, int(lines * 0.7), rate_max, 11, 7.0)
    _lines(rng, a, base, sigma, lines - int(lines * 0.7), rate_max, 11, 7.0)
    k = int(spikes * n_t * n_f)
    t, c = rng.integers(0, n_t, k), rng.integers(0, n_f, k)
    a[t, c] += (rng.uniform(5.0, 50.0, k) * sigma * base[c]).astype(a.dtype)
    for _ in range(bursts):
        t, w = int(rng.integers(0, n_t)), int(rng.integers(n_f // 200, n_f // 10))
        c = int(rng.integers(0, n_f - w))
        a[t, c:c + w] += (rng.uniform(0.5, 2.0) * sigma * base[c:c + w]).astype(a.dtype)


def _publish(tmp, folder):
    if folder.exists():
        shutil.rmtree(tmp, ignore_errors=True)
    else:
        os.replace(tmp, folder)


def make_r5(folder, project_root, n_f=1048575):
    """R5's synthetic block (a folder like data/discovery/blocks/TARGET-NNN): six looks of 16 spectra x 1,048,575
    channels, the noise of a look's pixel (about 0.143 of its level), and the production search's hits on each look
    (searching.search, as the real blocks' cache holds them), at its cap of 2,000 a look."""
    folder = Path(folder)
    if (folder / "block.json").exists():
        return folder
    sys.path.insert(0, str(project_root))
    import searching
    tmp = folder.with_name(folder.name + ".making")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    n_t, sigma, level = 16, 0.143, 8.2e9
    scale = n_f / 1048575              # a smaller block (the tests) keeps the crowding a channel
    foff, tsamp, fch1 = -2.835503418452676e-06, 17.986224128, 1500.0
    base = _band(n_f) * level
    heads, hits = [], []
    for j in range(6):
        rng = np.random.default_rng([SEED, 5, j])
        k = 1.0 / sigma ** 2
        a = (rng.gamma(k, 1.0 / k, (n_t, n_f)) * base).astype(np.float32)
        _crowd(rng, [SEED, 5], a, base, sigma, lines=max(1, int(2500 * scale)), spikes=0.0016, bursts=8,
               rate_max=4.0 * tsamp / (abs(foff) * 1e6))
        np.save(tmp / f"look{j}.npy", a)
        heads.append({"fch1": fch1, "foff": foff, "tsamp": tsamp, "tstart": 57523.8 + 0.00365 * j,
                      "first_channel": 0, "coarse_channel": 0, "target": "synthetic"})
        found = searching.search(a.astype(np.float64), foff, tsamp, fch1)
        hits.append(json.loads(json.dumps(found, default=float)))
        del a
    (tmp / "block.json").write_text(json.dumps({
        "target": "synthetic", "block": 0, "class": "crowded", "headers": heads, "hits": hits,
        "synthetic": {"seed": SEED, "made_by": "tools/research_call_time.py make_r5",
                      "why": "timing a proposal's call before its test; never a test block"}}), encoding="utf-8")
    _publish(tmp, folder)
    return folder


def make_r4(folder, n_f=1048576):
    """R4's synthetic block (a folder like ~/ssy-r4-blocks/CLASS/NAME): 13 beams of 19 spectra x 1,048,576 channels,
    the noise of a beam's pixel (about 0.10 of its level), most lines in every beam, as interference is."""
    folder = Path(folder)
    if (folder / "block.json").exists():
        return folder
    tmp = folder.with_name(folder.name + ".making")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir(parents=True)
    n_t, sigma = 19, 0.10
    scale = n_f / 1048576
    foff, tsamp = -3.337860107421875e-06, 15.279250285714514
    base = _band(n_f)
    for b in range(1, 14):
        rng = np.random.default_rng([SEED, 4, b])
        k = 1.0 / sigma ** 2
        a = (rng.gamma(k, 1.0 / k, (n_t, n_f)) * base).astype(np.float32)
        _crowd(rng, [SEED, 4], a, base, sigma, lines=max(1, int(1500 * scale)), spikes=2e-5, bursts=4,
               rate_max=4.0 * tsamp / (abs(foff) * 1e6))
        np.save(tmp / f"beam{b:02d}.npy", a)
        del a
    (tmp / "block.json").write_text(json.dumps({
        "class": "synthetic", "name": folder.name, "fch1_mhz": 1499.75, "foff_mhz": foff, "tsamp_s": tsamp,
        "tstart_mjd": 58354.13, "synthetic": {"seed": SEED, "made_by": "tools/research_call_time.py make_r4",
                                              "why": "timing a proposal's call before its test; never a test block"}}),
        encoding="utf-8")
    _publish(tmp, folder)
    return folder
