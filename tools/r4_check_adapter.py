"""R4's adapter checked outside the engine on one block, as the engine's docs/reference/adapter.md "Checking an
adapter before the engine runs it" does (its script, with the reference planting and timings added). Run in WSL on
R4's interpreter, from the project folder:

    ~/.venvs/ssy-r4/bin/python tools/r4_check_adapter.py data/multibeam_blocks/upper/NAME [STRENGTH ...]

Trusted code only: it runs outside the sandbox."""
import importlib.util
import json
import pickle
import sys

import numpy as np


import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
_ref = importlib.util.spec_from_file_location("r4_reference", ROOT / "tools" / "research_r4_reference" / "signal.py")
_mod = importlib.util.module_from_spec(_ref)
_ref.loader.exec_module(_mod)
plant = _mod.plant


def shape_of(x):
    """What a detector could see of a view apart from its values."""
    if isinstance(x, np.ndarray):
        return ("array", x.shape, str(x.dtype), x.flags.writeable, x.flags.c_contiguous)
    if isinstance(x, dict):
        return {k: shape_of(v) for k, v in sorted(x.items())}
    if isinstance(x, (list, tuple)):
        return [shape_of(v) for v in x]
    return type(x).__name__


def main(adapter_path, block, strengths=(30.0, 300.0)):
    spec = importlib.util.spec_from_file_location("adapter_under_test", adapter_path)
    ad = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ad)

    state = ad.load(str(block))
    plain = [np.asarray(a) for a in ad.arrays(state)]
    for a in plain:
        a.setflags(write=False)                     # as the worker does
    keys = list(ad.controls(state))
    assert len(keys) >= 2, "at least two control arrangements"
    json.dumps(keys)

    views = [pickle.loads(pickle.dumps(ad.view(state, plain, k), protocol=pickle.HIGHEST_PROTOCOL))
             for k in [None] + keys]
    def bare(x):
        """shape_of without the writeable flag: a view as recorded pickles read-only, a turned one as a fresh copy.
        That tells a detector a view is unturned, which is no news of which view is the true one: the true
        arrangement is any of the four, alike (research_adapter_r4.py)."""
        if isinstance(x, tuple) and x and x[0] == "array":
            return x[:3] + x[4:]
        if isinstance(x, dict):
            return {k: bare(v) for k, v in x.items()}
        if isinstance(x, list):
            return [bare(v) for v in x]
        return x
    first = bare(shape_of(views[0]))
    for k, v in zip(keys, views[1:]):
        assert bare(shape_of(v)) == first, f"control {k!r} differs from the true arrangement: {shape_of(v)} vs {first}"
    flags = {k: shape_of(v)["beams"][1][3] for k, v in zip([None] + keys, views)}
    print(f"writeable after pickling, by arrangement: {flags} (says unturned, not true)", flush=True)

    for k in [None] + keys:
        t0 = time.time()
        dets = ad.baseline(state, plain, k, [])
        print(f"baseline, arrangement {k}: {len(dets)} passes, {time.time() - t0:.0f} s", flush=True)
        assert isinstance(dets, (list, tuple)) and len(dets) <= 1000, "baseline: a list of at most 1000"
        assert all(isinstance(d.get("score"), (int, float)) for d in dets), "baseline: each needs a numeric score"

    for strength in strengths:
        trial(ad, state, plain, strength)


def trial(ad, state, plain, strength):
    arrays = [a.copy() for a in plain]
    obj = ad.view(state, arrays, None)
    said = json.loads(json.dumps(plant(obj, np.random.default_rng(0), strength), default=float))
    after = [np.asarray(a) for a in ad.planted(obj)]
    assert len(after) == len(plain) and all(a.shape == p.shape for a, p in zip(after, plain))
    assert any(not np.array_equal(a.astype(p.dtype), p) for a, p in zip(after, plain)), "the planting changed nothing"
    items = ad.truth(said)
    assert not isinstance(items, str), items
    assert 1 <= len(items) <= 50
    wrong = ad.verify(state, plain, after, items) if hasattr(ad, "verify") else None
    assert not wrong, wrong
    changed = [j for j, (a, p) in enumerate(zip(after, plain)) if not np.array_equal(a, p)]
    t0 = time.time()
    base = ad.baseline(state, after, None, changed)
    found = sum(any(ad.hit(it, d) for d in base) for it in items)
    print(f"ok: {len(items)} planted, the baseline has {found} of them at strength {strength} ({time.time() - t0:.0f} s)",
          flush=True)


if __name__ == "__main__":
    main(str(ROOT / "tools" / "research_adapter_r4.py"), sys.argv[1], [float(x) for x in sys.argv[2:]] or (30.0, 300.0))
