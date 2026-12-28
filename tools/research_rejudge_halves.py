"""What the stricter half's threshold changes in the stored stages (AIResearchYoke 1de7d1c, 28 December 2026).

Under CONTROL_SPLIT "block" the threshold and cut used to come from the even blocks' control runs alone, and the blocks
are in a fixed order, so the odd blocks never entered any hypothesis's threshold. From 1de7d1c the threshold and cut in
use are the stricter of the even and odd halves'; the held-out false rates are still judged at the even half's, so no
false-rate verdict moves. SungrazerYoke's tools/research_rejudge_halves.py is the pattern.

This reads the stored stages only (no worker, no model). For every stage it recomputes, with that engine's own
functions (split, stricter_half, shares, gap):
- the even half's threshold and cut (checked against those recorded), and the stricter half's;
- the gap at each, and whether it changes;
- which half is the harder.
A stage whose threshold was given (taken from an earlier stage), or that was recorded under another split (the
"arrangement" split of the stages before 14 December 2026), is left as it is: the change does not touch it.

Run inside WSL, with SSY_RESEARCH_OUT naming the results folder:
    python tools/research_rejudge_halves.py ENGINE_DIR DOMAIN [--out FILE]
"""
import argparse
import json
import sys
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("engine_dir", help="the engine's research folder at 1de7d1c or later")
    ap.add_argument("domain")
    ap.add_argument("--out", help="where to write the rows (JSON); default OUT/rejudge-halves.json")
    a = ap.parse_args()
    sys.path.insert(0, a.engine_dir)
    import engine  # noqa: E402  (the engine's own folder, named above)
    import stats  # noqa: E402
    e = engine.Engine(a.domain)
    if not hasattr(e, "stricter_half"):
        sys.exit(f"{a.engine_dir} has no stricter_half: it predates 1de7d1c")
    cal_rate = e.d.CAL_RATE or e.d.RATE
    rows, skipped = [], []
    for res in sorted((e.d.out / "hypotheses").glob("*/result.json")):
        r = json.loads(res.read_text(encoding="utf-8"))
        for stage, st in (r.get("stages") or {}).items():
            if not isinstance(st, dict) or "by_strength" not in st or not st.get("blocks"):
                continue
            hid = res.parent.name
            if st.get("threshold_given"):
                skipped.append([hid, stage, "threshold given"])
                continue
            unit = (st.get("false_rate") or {}).get("unit", "")
            if not unit.startswith(("block", "crossed")):
                skipped.append([hid, stage, f"recorded under another split ({unit.split(':')[0] or 'none named'})"])
                continue
            by_block = {}
            for f in (res.parent / "stages" / stage).glob("*.json"):
                try:
                    b = json.loads(f.read_text(encoding="utf-8"))["result"]
                    by_block[b["block"]] = b
                except (ValueError, KeyError):
                    continue
            done = [by_block.get(b) for b in st["blocks"]]
            if any(d is None for d in done):
                skipped.append([hid, stage, "stored blocks missing"])
                continue
            try:
                t0 = stats.threshold(e.split(done, "controls")[0], cal_rate)
                c0 = stats.threshold(e.split(done, "baseline_controls")[0], cal_rate)
                t1 = e.stricter_half(done, "controls", t0, cal_rate)
                c1 = e.stricter_half(done, "baseline_controls", c0, cal_rate)
                g0, g1 = e.gap(e.shares(done, t0, c0)), e.gap(e.shares(done, t1, c1))
            except (KeyError, TypeError, ValueError, IndexError) as err:
                skipped.append([hid, stage, f"older stored form: {type(err).__name__} {err}"[:120]])
                continue
            rec_t = st.get("threshold")
            rows.append({"hypothesis": hid, "stage": stage, "blocks": len(done), "outcome": (r.get("outcome") or "")[:80],
                         "threshold_recorded": rec_t, "threshold_even": t0, "threshold_stricter": t1,
                         "cut_recorded": st.get("baseline_cut"), "cut_even": c0, "cut_stricter": c1,
                         "matches_recorded": rec_t is not None and abs(rec_t - t0) < 1e-6,
                         "harder_half": "odd" if t1 > t0 else "even", "gap_recorded": st.get("gap"),
                         "gap_even": g0, "gap_stricter": g1, "gap_changes": g0 != g1})
    out = Path(a.out) if a.out else e.d.out / "rejudge-halves.json"
    out.write_text(json.dumps({"engine_dir": a.engine_dir, "domain": a.domain, "rows": rows, "skipped": skipped},
                              indent=1, default=float), encoding="utf-8")
    odd = sum(x["harder_half"] == "odd" for x in rows)
    match = sum(x["matches_recorded"] for x in rows)
    print(f"{e.d.out}: {len(rows)} stages rejudged, {len(skipped)} left; odd half harder in {odd}; "
          f"recomputed even threshold equals the recorded one in {match}")
    for x in rows:
        if x["gap_changes"]:
            print(f"  {x['hypothesis']:24s} {x['stage']:10s} gap {x['gap_even']} -> {x['gap_stricter']}  "
                  f"t {x['threshold_even']:.2f} -> {x['threshold_stricter']:.2f}  c {x['cut_even']:.3f} -> "
                  f"{x['cut_stricter']:.3f}")
    print(f"written {out}")


if __name__ == "__main__":
    main()
