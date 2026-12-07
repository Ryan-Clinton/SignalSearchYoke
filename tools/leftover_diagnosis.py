"""The candidates the checks leave unexplained, looked at again from hits already searched (docs/next-work.md,
section 2, step 1): is there anything about them the ten checks do not use? Nothing is read from the archive and
no verdict, check or threshold is changed: this describes, it decides nothing.

The candidates:
- control B's nine at S/N 10 and over that version 6 of the checks leaves unexplained (data/controls);
- control C's at S/N 30 and over that version 6 leaves unexplained (data/controls_c);
- the 2016 session's draw 2: the three at S/N 30 and over left unexplained, each from a wrong choice of ON looks
  (data/analysis/end_to_end/checks/draw2, hits in the project's own store).

For each, from its store:
- every hit of the block's six looks within 50 kHz, by look, and those at its drift (within DRIFT_TOL);
- the spacings between the hits at its drift in each look, as they are (whether they repeat more than chance
  would is step 2's measurement, with a chance rate, not judged here);
- what the OFF looks gave along the track (the event's own off_snr_max, the cadence test's measure);
- the same place (within 50 kHz) in every other session of the same store: how many sessions, how many hits,
  how many at its drift;
- the ten checks' results, as recorded.

    python tools/leftover_diagnosis.py        data/analysis/leftover_diagnosis.json
"""
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import yoke  # noqa: E402

OUT = yoke.DATA / "analysis" / "leftover_diagnosis.json"
WINDOW_MHZ = 0.05
DRIFT_TOL = 0.0306      # Hz/s: three drift steps of a 16-spectrum look of 18.25 s and 2.79 Hz channels
CUTS = {"b": 10, "c": 30}
SESSIONS = {"HIP17147": "AGBT16A_999_192", "KIC8462852": "AGBT17A_999_68"}
DRAW2 = yoke.DATA / "analysis" / "end_to_end" / "checks" / "draw2"


def _db(path):
    return sqlite3.connect(f"file:{Path(path).as_posix()}?mode=ro", uri=True)


def _version_6(db, control, cut):
    import negative_controls as nc
    import vetting
    events = nc.candidate_verdicts(db, vetting.VERSION_BANDS_AS_CONTEXT, vetting.N_CHECKS)
    return [e for e in events if e["snr"] >= cut and nc.verdict_class(e["verdict"]).startswith("unexplained")]


def _checks(db, event_id):
    import vetting
    rows = db.execute("SELECT name, result, strength FROM checks WHERE event_id=? AND version=? ORDER BY name",
                      (event_id, vetting.VERSION_BANDS_AS_CONTEXT)).fetchall()
    return [{"name": n, "result": r, "strength": s} for n, r, s in rows]


def _event(db, event_id):
    cols = ("off_snr_max", "on_snr_min", "drift_spread_steps", "seed_position", "looks")
    row = db.execute(f"SELECT {', '.join(cols)} FROM events WHERE event_id=?", (event_id,)).fetchone()
    return dict(zip(cols, row))


def _spacings(freqs_mhz):
    f = sorted(freqs_mhz)
    return [round((b - a) * 1e6, 1) for a, b in zip(f, f[1:])]



def describe(db, session, block, f_mhz, drift):
    """The block's hits near (f_mhz, drift), by look, and the same place in the store's other sessions."""
    looks = {}
    for pos, hf, hd, snr in db.execute(
            "SELECT f.cadence_position, h.f_start_mhz, h.drift_hz_s, h.snr FROM hits h JOIN files f "
            "ON f.file_id = h.file_id WHERE h.session=? AND h.block_idx=? AND h.superseded_run IS NULL "
            "AND h.f_start_mhz BETWEEN ? AND ?", (session, block, f_mhz - WINDOW_MHZ, f_mhz + WINDOW_MHZ)):
        lk = looks.setdefault(int(pos), {"hits": 0, "at_its_drift": [], "brightest_snr": 0.0})
        lk["hits"] += 1
        lk["brightest_snr"] = max(lk["brightest_snr"], round(snr, 2))
        if abs(hd - drift) <= DRIFT_TOL:
            lk["at_its_drift"].append(hf)
    by_look = {}
    for pos in sorted(looks):
        lk = looks[pos]
        sp = _spacings(lk["at_its_drift"])
        by_look[str(pos)] = {"hits": lk["hits"], "at_its_drift": len(lk["at_its_drift"]),
                             "brightest_snr": lk["brightest_snr"], "spacings_hz": sp[:50]}
    elsewhere = Counter()
    same_drift = Counter()
    for s, hd in db.execute("SELECT session, drift_hz_s FROM hits WHERE session != ? AND superseded_run IS NULL "
                            "AND f_start_mhz BETWEEN ? AND ?", (session, f_mhz - WINDOW_MHZ, f_mhz + WINDOW_MHZ)):
        elsewhere[s] += 1
        same_drift[s] += abs(hd - drift) <= DRIFT_TOL
    return {"by_look": by_look,
            "other_sessions": {"sessions": len(elsewhere), "of": db.execute(
                "SELECT count(DISTINCT session) FROM hits WHERE session != ?", (session,)).fetchone()[0],
                "hits": sum(elsewhere.values()), "at_its_drift": sum(same_drift.values()),
                "sessions_with_its_drift": sum(1 for v in same_drift.values() if v)}}


def _draw2():
    out = []
    for path in sorted(DRAW2.glob("*.json")):
        rec = json.loads(path.read_text(encoding="utf-8"))
        for e in rec.get("high", []):
            if e["pipeline"] == "ours" and e["cut"] == "30" and e["verdict"].startswith("unexplained"):
                out.append((rec, e))
    return out


def price():
    """Of the planted signals the checks kept in controls B and C (each control's own injection records), how many
    the search hit in only one ON look at the cut: what a rule asking for two would cost. By control, version of
    the checks (control C's records keep version 6's verdict beside the one in force), cut and block class."""
    out = {}
    for control, folder, versions in (("b", "negative_controls", {"in force": "verdict"}),
                                      ("c", "negative_controls_c", {"in force": "verdict",
                                                                     "version 6": "verdict_context"})):
        for name, key in versions.items():
            for cut in ("30", "10"):
                by = {}
                for path in sorted((yoke.DATA / "analysis" / folder / "injection").glob("*_*.json")):
                    rec = json.loads(path.read_text(encoding="utf-8"))
                    for t in rec.get("tones", []):
                        a = t["at"].get(cut)
                        if a and a["candidate"] and not a["already_in_the_block"] and                                 str(a.get(key, "")).startswith("unexplained"):
                            c = by.setdefault(rec["class"], Counter())
                            c[str(a["hit_looks"])] += 1
                total = sum((c for c in by.values()), Counter())
                out[f"control {control.upper()}, {name}, S/N {cut}"] = {
                    "kept_by_on_looks_hit": {k: dict(sorted(v.items())) for k, v in sorted(by.items())},
                    "kept": sum(total.values()), "one_look": total["1"],
                    "one_look_share": round(total["1"] / max(sum(total.values()), 1), 4)}
    return out


def brightest_other_drift(db, session, block, f_mhz, drift):
    """The brightest hit of the block's six looks within WINDOW_MHZ of f_mhz at a drift more than DRIFT_TOL from
    `drift`: emission beside it that is not it (0.0 if none)."""
    got = db.execute("SELECT max(snr) FROM hits WHERE session=? AND block_idx=? AND superseded_run IS NULL "
                     "AND f_start_mhz BETWEEN ? AND ? AND abs(drift_hz_s - ?) > ?",
                     (session, block, f_mhz - WINDOW_MHZ, f_mhz + WINDOW_MHZ, drift, DRIFT_TOL)).fetchone()[0]
    return round(got or 0.0, 2)


NEIGHBOUR_LEVELS = (20, 50, 100, 1000)


def neighbour_price():
    """For the planted signals the checks kept at S/N 10 (control B in force, control C version 6), the brightest
    emission at another drift within WINDOW_MHZ in the unplanted block (from the control's store), as the share at
    or over each of NEIGHBOUR_LEVELS. A planted signal's MHz is the block's first channel (its top: the band runs
    down) plus x0 channels; its drift moves it under 2 kHz over a cadence, well inside the window."""
    out = {}
    for control, folder, key in (("b", "negative_controls", "verdict"), ("c", "negative_controls_c", "verdict_context")):
        db = _db(yoke.DATA / ("controls" if control == "b" else f"controls_{control}") / "ssy.sqlite")
        try:
            values = []
            for path in sorted((yoke.DATA / "analysis" / folder / "injection").glob("*_*.json")):
                rec = json.loads(path.read_text(encoding="utf-8"))
                lo, hi = db.execute("SELECT f_lo_mhz, f_hi_mhz FROM blocks WHERE session=? AND block_idx=?",
                                    (rec["session"], rec["block"])).fetchone()
                foff = db.execute("SELECT foff_mhz FROM files WHERE session=? LIMIT 1", (rec["session"],)).fetchone()[0]
                top = hi if foff < 0 else lo
                for t in rec.get("tones", []):
                    a = t["at"].get("10")
                    if a and a["candidate"] and not a["already_in_the_block"] and                             str(a.get(key, "")).startswith("unexplained"):
                        f = top + t["x0"] * foff
                        if not lo - 1e-3 <= f <= hi + 1e-3:
                            raise ValueError(f"{path.name}: a planted signal at {f} MHz, outside its block")
                        values.append(brightest_other_drift(db, rec["session"], rec["block"], f, t["drift"]))
        finally:
            db.close()
        out[f"control {control.upper()}, {'in force' if key == 'verdict' else 'version 6'}, S/N 10"] = {
            "kept": len(values), **{f"at_or_over_{x}": sum(v >= x for v in values) for x in NEIGHBOUR_LEVELS}}
    return out


def run(say=print):
    found = []
    for control, cut in CUTS.items():
        store = yoke.DATA / ("controls" if control == "b" else f"controls_{control}") / "ssy.sqlite"
        db = _db(store)
        try:
            for e in _version_6(db, control, cut):
                found.append({"source": f"control {control.upper()}", "session": e["session"], "block": e["block"],
                              "frequency_mhz": e["frequency_mhz"], "drift_hz_s": e["drift_hz_s"], "snr": e["snr"],
                              "verdict": e["verdict"], "event": _event(db, e["event_id"]),
                              "checks": _checks(db, e["event_id"]),
                              "brightest_other_drift": brightest_other_drift(db, e["session"], e["block"],
                                                                             e["frequency_mhz"], e["drift_hz_s"]),
                              **describe(db, e["session"], e["block"], e["frequency_mhz"], e["drift_hz_s"])})
        finally:
            db.close()
    db = _db(yoke.DATA / "ssy.sqlite")
    try:
        for rec, e in _draw2():
            session = [SESSIONS[rec["target"]]]
            ev = e["event"]
            found.append({"source": "2016 draw 2, a wrong choice of ON looks " + e["as_on"], "session": session[0],
                          "block": rec["block"], "frequency_mhz": ev["frequency_mhz"], "drift_hz_s": ev["drift_hz_s"],
                          "snr": ev["snr"], "verdict": e["verdict"], "event": ev, "checks": e["checks"],
                          "brightest_other_drift": brightest_other_drift(db, session[0], rec["block"],
                                                                         ev["frequency_mhz"], ev["drift_hz_s"]),
                          **describe(db, session[0], rec["block"], ev["frequency_mhz"], ev["drift_hz_s"])})
    finally:
        db.close()
    rec = {"kind": "measured", "window_mhz": WINDOW_MHZ, "drift_tol_hz_s": DRIFT_TOL, "candidates": found,
           "price_of_one_on_look": price(), "price_of_a_bright_neighbour": neighbour_price()}
    yoke.write(OUT, rec, indent=1, stamp=True)
    for c in found:
        looks = c["by_look"]
        say(f"{c['source']}: {c['session']} block {c['block']} {c['frequency_mhz']:.6f} MHz {c['drift_hz_s']:+.4f} "
            f"Hz/s S/N {c['snr']}")
        say("  looks (hits / at its drift / brightest): " + ", ".join(
            f"{p}: {v['hits']}/{v['at_its_drift']}/{v['brightest_snr']}" for p, v in looks.items()))
        o = c["other_sessions"]
        say(f"  elsewhere: {o['hits']} hits in {o['sessions']} of {o['of']} other sessions, {o['at_its_drift']} at "
            f"its drift in {o['sessions_with_its_drift']}; OFF track S/N {c['event'].get('off_snr_max')}")
    say("brightest at another drift within 50 kHz, the leftovers: "
        + ", ".join(str(c["brightest_other_drift"]) for c in found))
    for k, v in rec["price_of_a_bright_neighbour"].items():
        say(f"{k}: of {v['kept']} kept planted signals, " + ", ".join(
            f"{v[f'at_or_over_{x}']} beside S/N {x}+" for x in NEIGHBOUR_LEVELS))
    for k, v in rec["price_of_one_on_look"].items():
        say(f"{k}: {v['one_look']} of {v['kept']} kept planted signals hit in one ON look ({v['one_look_share']})")
    return rec


if __name__ == "__main__":
    run()
