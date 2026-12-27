"""The R4 arrangement check (docs/research/r4-domain-plan.md, "Controls: the arrangements"): the baseline's pass rate on
each development block as recorded, against its rate on the same blocks reversed in time, mirrored in frequency, or
both. Development blocks only, before any held-out scan is fetched.

It uses the engine's own stored baselines (OUT/baseline), and makes those it lacks with the engine's own worker and the
project's trusted code, so they are the ones every hypothesis is scored against. Each block's four arrangements are its
plain run (its hidden arrangement) and its three controls; the adapter's `hidden` turns them back into "as recorded",
"time", "frequency" and "both". A block passes in an arrangement when the baseline makes any detection there (the rule's
own limit of 2, as multibeam.md counted 21 of 62 scans).

The blocks are paired, so each transform is compared with "as recorded" by an exact McNemar test on the blocks that
pass in one and not the other. The result goes to arrangement_check.json in the blocks folder, which ready() asks for.

Run inside WSL, where the engine runs:
    SSY_RESEARCH_OUT=... python tools/r4_arrangement_check.py ENGINE_DIR [--threads 3]
"""
import argparse
import json
import math
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOMAIN = HERE / "research_domain_r4.py"
SOURCES = "seed_rule_itself"            # any seed's folder does: a baseline never runs its detector or planting
NAMES = ("as recorded", "time", "frequency", "both")


def mcnemar(b, c):
    """Two-sided exact McNemar p: b blocks pass only in one arrangement, c only in the other."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def arrangements(adapter, block, base):
    """{name: [scores]} for the block's four arrangements, from its stored baseline."""
    name = Path(block).name
    t0, f0 = adapter.hidden(name)
    out = {}
    runs = [((t0, f0), [d["score"] for d in base["plain"]])]
    for key, scores in zip(adapter.KEYS, base["control_scores"]):
        t, f = adapter.KEYS[key]
        runs.append(((t0 != t, f0 != f), list(scores)))
    for (t, f), scores in runs:
        out[NAMES[adapter.TRANSFORMS.index((t, f))]] = sorted(scores, reverse=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("engine_dir", help="the engine's research folder (the pinned worktree)")
    ap.add_argument("--threads", type=int, default=3)
    a = ap.parse_args()
    sys.path.insert(0, a.engine_dir)
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, str(HERE.parent))                   # the adapter's searching, onoff, multibeam_rule
    import engine as eng                                    # noqa: E402  (the engine's own folder, named above)
    import research_adapter_r4 as adapter                   # noqa: E402
    e = eng.Engine(str(DOMAIN))
    d = e.d
    mod = d.mod
    sources = e.read_sources(d.out / "hypotheses" / SOURCES, "recovery")

    def one(block):
        base = e.stored_baseline(block)
        made = False
        if base is None:
            t = time.monotonic()
            w = e.worker(sources, block)
            try:
                bp = w.ask({"op": "baseline", "full": True})
                bc = [w.ask({"op": "baseline", "control": i}) for i in range(w.controls)]
            finally:
                w.close()
            base = {"plain": bp["detections"], "control_scores": [r["scores"] for r in bc]}
            e._keep_baseline(block, base)
            made = True
            print(f"  {Path(block).name}: baseline made, {time.monotonic() - t:.0f} s", flush=True)
        return block, base, made

    rows, summary = [], {}
    with e.busy():
        for cls in mod.CLASSES:
            got = mod.blocks(cls)[:mod.TEST_BLOCKS]
            with ThreadPoolExecutor(a.threads) as pool:
                done = list(pool.map(one, got))
            passes = {n: [] for n in NAMES}
            for block, base, made in done:
                arr = arrangements(adapter, block, base)
                rows.append({"class": cls, "block": Path(block).name, "made_here": made,
                             "scores": arr, "passes": {n: bool(arr[n]) for n in NAMES}})
                for n in NAMES:
                    passes[n].append(bool(arr[n]))
            rec = passes["as recorded"]
            s = {"blocks": len(got), "pass": {n: sum(v) for n, v in passes.items()}, "against_as_recorded": {}}
            for n in NAMES[1:]:
                only_rec = sum(r and not x for r, x in zip(rec, passes[n]))
                only_n = sum(x and not r for r, x in zip(rec, passes[n]))
                s["against_as_recorded"][n] = {"only_as_recorded": only_rec, "only_this": only_n,
                                               "mcnemar_p": round(mcnemar(only_rec, only_n), 4)}
            summary[cls] = s
            print(cls, json.dumps(s), flush=True)
    worst = min(v["mcnemar_p"] for s in summary.values() for v in s["against_as_recorded"].values())
    result = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "engine": e.commit,
              "code": d.code_shas(), "rule": "a block passes in an arrangement when the baseline makes any detection",
              "test": "exact McNemar, each transform against as recorded, blocks paired",
              "smallest_p": worst, "differ": worst < 0.05, "classes": summary, "blocks": rows}
    path = Path(mod.BLOCKS) / "arrangement_check.json"
    path.write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(f"written {path}; smallest p {worst}; {'they differ' if worst < 0.05 else 'no difference shown'}")


if __name__ == "__main__":
    main()
