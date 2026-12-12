"""Keeps from later proposers any lessons written from a cut-off result.

The engine pinned at d33376b shows a proposer only the first 12,000 characters of its result when it asks for the
lessons (fixed in common at b45523e). This adds a note to the register for each such hypothesis, saying its lessons
are withheld; the engine then leaves them out of every memory it fixes afterwards. The lessons themselves stay in the
register. Each run does it before it starts (research_when_memory.sh). Remove it when the pin passes b45523e.

usage: research_withhold_cut_lessons.py OUT ENGINE_DIR
"""
import json
import sys
from pathlib import Path

SHOWN = 12000
FIELDS = ("outcome", "measures", "stages", "failed_stage", "error")     # what the engine's lessons request holds


def cut_lessons(lines):
    """{id: characters of its result} for lessons still shown that were written from a result over SHOWN."""
    rows, cut = {}, {}
    for r in lines:
        if "update_of" not in r:
            rows[r["id"]] = r
        elif "numbers_match" in r:
            hid, row = r["update_of"], rows.get(r["update_of"], {})
            size = len(json.dumps({k: row.get(k) for k in FIELDS}, indent=1))
            cut.pop(hid, None)
            if r["numbers_match"] and size > SHOWN:
                cut[hid] = size
    return cut


def main(out, engine_dir):
    register = Path(out) / "register.jsonl"
    if not register.exists():
        return
    sys.path.insert(0, str(engine_dir))
    import engine
    import models
    lines = [json.loads(x) for x in register.read_text(encoding="utf-8").splitlines() if x.strip()]
    for hid, size in cut_lessons(lines).items():
        models.append(register, {
            "update_of": hid, "utc": engine._now(), "numbers_match": False,
            "numbers_mismatch": f"withheld: written from the first {SHOWN} of the result's {size} characters; "
                                "the numbers it stated did match"})
        print(f"{hid}: lessons withheld, written from {SHOWN} of {size} characters", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
