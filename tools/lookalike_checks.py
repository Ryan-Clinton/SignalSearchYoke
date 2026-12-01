"""Check 7's measured chance and hits it counts twice (docs/method-audits.md M01-R08); supplementary, reads the
stores and records only and changes no verdict.

    python tools/lookalike_checks.py

occupancy.lookalikes adds a block's OFF hits near the candidate's drift over frequency to those near its mirror.
From one to two drift steps the two windows overlap and a hit in both is counted twice, while the candidate's own
look-alikes (vetting.py) are counted once. Drifts are whole steps, so this is a candidate at two steps and hits
of zero drift. For each candidate of the stores (the sweeps', control B's and C's) there, and each left unexplained
by draw 2's diagnostic, the chance as recorded, as occupancy.py gives it now, and with every hit counted once.
Not covered: planted signals, the wrong choices' candidates of the matched runs, and draw 2's below S/N 30.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import occupancy  # noqa: E402
import store  # noqa: E402
import vetting  # noqa: E402
import yoke  # noqa: E402

OUT = yoke.DATA / "analysis" / "lookalike_checks.json"
STORES = {"sweeps": "ssy.sqlite", "control B": "controls/ssy.sqlite", "control C": "controls_c/ssy.sqlite"}
SESSION = {"HIP17147": "AGBT16A_999_192", "KIC8462852": "AGBT17A_999_68"}      # draw 2's targets


def overlaps(drift, step):
    """Whether check 7's two windows (the drift's and its mirror's) share any drift."""
    return step <= abs(drift) <= 2 * step


def counted_once(occ, f_mhz, drift, step, observed, block=None):
    """occupancy.lookalikes' chance with a hit in both windows counted once, as vetting.py counts the candidate's."""
    nu, tol = drift / (f_mhz * 1e6), 2 * step / (f_mhz * 1e6)
    counts = []
    for k, arr in occ["nu_by_block"].items():
        if k == block:
            continue
        near = np.abs(arr - nu) <= tol
        if abs(drift) >= step:
            near |= np.abs(arr + nu) <= tol
        counts.append(int(near.sum()))
    over = int(np.sum(np.array(counts) >= observed)) if counts else 0
    return max(over, 1) / len(counts) if counts else 1.0


def _both(occ, f, drift, step, in_off):
    block = occupancy.block_of(occ, f)
    return (occupancy.lookalikes(occ, f, drift, step, in_off, block)["chance"],
            counted_once(occ, f, drift, step, in_off, block))


def _crosses(now, once, in_off):
    return bool(in_off) and (now < vetting.CHANCE_SMALL) != (once < vetting.CHANCE_SMALL)


def steps(db):
    """Each session's drift step, as check.py makes it."""
    out = {}
    for (session,) in db.execute("SELECT DISTINCT session FROM events WHERE label='candidate'").fetchall():
        f = store.cadence_rows(db, session)[0]
        out[session] = abs(f["foff_mhz"]) * 1e6 / (max((f["n_spectra"] or 16) - 1, 1) * f["tsamp_s"])
    return out


def of_store(db):
    at = steps(db)
    rows = [dict(r) for r in db.execute(
        "SELECT event_id, session, block_idx, snr, f_start_mhz, drift_hz_s FROM events WHERE label='candidate' AND"
        " superseded_run IS NULL ORDER BY session, event_id").fetchall()]
    affected = [r for r in rows if overlaps(r["drift_hz_s"], at[r["session"]])]
    out = []
    for r in affected:
        checks = db.execute("SELECT * FROM checks WHERE event_id=? AND name LIKE '7.%' ORDER BY checked_utc",
                            (r["event_id"],)).fetchall()
        verdicts = {c["version"][:11]: c["result"] for c in db.execute(
            "SELECT version, result FROM checks WHERE event_id=? AND name LIKE '10.%' ORDER BY checked_utc",
            (r["event_id"],)).fetchall()}
        e = json.loads(checks[-1]["evidence"])
        now, once = _both(occupancy.load(db, r["session"]), r["f_start_mhz"], r["drift_hz_s"], at[r["session"]],
                          e["in_off"])
        out.append(dict(r, in_off=e["in_off"], recorded=e["chance"], now=now, once=once,
                        same_as_recorded=abs(now - e["chance"]) < 1e-12, crosses=_crosses(now, once, e["in_off"]),
                        verdicts=verdicts))
    return {"candidates": len(rows), "at_two_steps": len(affected),
            "same_as_recorded": sum(x["same_as_recorded"] for x in out),
            "crossing": [x for x in out if x["crosses"]], "all": out}


def of_draw2(db):
    """The candidates draw 2's diagnostic kept as unexplained at S/N 30 or more, whichever pipeline's."""
    at, out, n = steps(db), [], 0
    for p in sorted((yoke.DATA / "analysis" / "end_to_end" / "checks" / "draw2").glob("*_*.json")):
        rec = json.loads(p.read_text(encoding="utf-8"))
        session = SESSION[rec["target"]]
        for h in rec["high"]:
            n += 1
            e = h["event"]
            if not overlaps(e["drift_hz_s"], at[session]):
                continue
            c7 = next(c for c in h["checks"] if c["n"] == 7)
            in_off = int(re.search(r"(\d+) in OFF looks", c7["result"]).group(1))
            now, once = _both(occupancy.load(db, session), e["frequency_mhz"], e["drift_hz_s"], at[session], in_off)
            out.append({"block": rec["block"], "target": rec["target"], "pipeline": h["pipeline"], "cut": h["cut"],
                        "frequency_mhz": e["frequency_mhz"], "drift_hz_s": e["drift_hz_s"], "snr": e["snr"],
                        "in_off": in_off, "now": now, "once": once, "crosses": _crosses(now, once, in_off)})
    return {"candidates": n, "at_two_steps": len(out), "all": out}


def main(say=print):
    out = {"stores": {}, "kind": "measured"}
    for name, where in STORES.items():
        db = store.connect_readonly(yoke.DATA / where)
        got = out["stores"][name] = of_store(db)
        say(f"{name}: {got['at_two_steps']} of {got['candidates']} candidates at two steps, "
            f"{got['same_as_recorded']} as recorded, {len(got['crossing'])} would cross {vetting.CHANCE_SMALL:g}")
        for x in got["crossing"]:
            say(f"  {x['session']} {x['f_start_mhz']:.6f} MHz S/N {x['snr']:g}: {x['now']:.4f} -> {x['once']:.4f}")
        if name == "sweeps":
            out["draw2_unexplained_at_30"] = of_draw2(db)
        db.close()
    d = out["draw2_unexplained_at_30"]
    say(f"draw 2, left unexplained at S/N 30 or more: {d['at_two_steps']} of {d['candidates']} records at two steps")
    for x in d["all"]:
        say(f"  block {x['block']} {x['frequency_mhz']:.6f} MHz: {x['now']:.4f} -> {x['once']:.4f}")
    yoke.write(OUT, out, stamp=True)
    return out


if __name__ == "__main__":
    main()
