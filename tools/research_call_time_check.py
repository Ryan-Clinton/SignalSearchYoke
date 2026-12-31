"""Time saved hypotheses' detectors on R5's synthetic block, one worker, one at a time: the calibration of the
call-time check (tools/research_call_time.py), asked by the hub on 31 December 2026, to see whether its line (half of
CALL_S) separates x0055 and x0070, which each failed by one call over, from x0068, which passed.

Run inside WSL on the judge's Python, with the engine's folder first:

    ~/.venvs/ssy-judge/bin/python tools/research_call_time_check.py ~/AIResearchYoke-c05dcfe/research \\
        data/explore_contention_retry/hypotheses/x0055_mutate data/explore_common_pass2/hypotheses/x0070_new \\
        data/explore_common_pass2/hypotheses/x0068_new

It builds the synthetic block if it is missing, prints one JSON line a hypothesis (its cpu seconds, or that it went
over its time) and writes them all to data/explore_common_pass2/call_time_check.json.
"""
import json
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def main(common, folders):
    os.environ.setdefault("SSY_RESEARCH_OUT", str(ROOT / "data" / "explore_common_pass2"))
    os.environ.setdefault("RESEARCH_STATE", tempfile.mkdtemp(prefix="ssy-call-time-", dir=str(ROOT / "data")))
    sys.path[:0] = [common, str(HERE)]
    import engine
    import research_call_time as ct
    import research_domain as dom
    e = engine.Engine(str(HERE / "research_domain.py"), say=lambda *a, **k: print(*a, flush=True))
    block = ct.make_r5(dom.SYNTHETIC, ROOT)
    rows = []
    for f in folders:
        f = Path(f)
        got = ct.measured(e, "recovery", {"detector": (f / "detector.py").read_text(encoding="utf-8")}, block)
        row = {"hypothesis": f.name, "call_s": e.d.CALL_S}
        if got is None:
            row["result"] = "not timed (the worker did not start, or the code failed on the block)"
        else:
            _, cpu, over = got
            row.update(cpu_s=cpu, over_its_time=over, refused=over or (cpu is not None and cpu > ct.HALF * e.d.CALL_S))
        print(json.dumps(row), flush=True)
        rows.append(row)
    out = ROOT / "data" / "explore_common_pass2" / "call_time_check.json"
    out.write_text(json.dumps({"block": str(block), "half_of_call_s": ct.HALF * e.d.CALL_S, "rows": rows}, indent=1),
                   encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
