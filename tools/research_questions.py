"""The unexplained observations this project gives common's research engine (its domain's questions()): the
same question the old engine queued (explore.one_look_events), in the engine's form {"qid", "text", "trigger"}.

Standalone (sqlite3 and numpy only), so the domain can call it inside WSL without the Windows-side modules.
"""
import json
import sqlite3
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "data" / "ssy.sqlite"
SESSION = "AGBT17A_999_68"
QID = f"one-look-events:{SESSION}"


def one_look_events(store=STORE):
    """The store's KIC 8462852 run's unconfirmed events (a hit in some ON looks, not all, none in the OFF looks),
    summarised as one unexplained observation: (text, summary), or None without the store or events."""
    if not Path(store).exists():
        return None
    con = sqlite3.connect(f"file:{Path(store).as_posix()}?mode=ro", uri=True)
    try:
        rows = con.execute("SELECT session, block_idx, f_start_mhz, drift_hz_s, snr, off_snr_max, looks FROM events "
                           "WHERE label = 'unconfirmed' AND superseded_run IS NULL AND session = ?", (SESSION,)
                           ).fetchall()
    finally:
        con.close()
    if not rows:
        return None
    ev = []
    for session, blk, f, drift, snr, off, looks in rows:
        seen = [x["position"] for x in json.loads(looks) if x.get("on") and x.get("seen")]
        ev.append({"block": blk, "frequency_mhz": round(f, 6), "drift_hz_s": drift, "snr": snr,
                   "off_snr_max": off, "on_looks_seen": seen})
    f = np.array([e["frequency_mhz"] for e in ev])
    hist = {f"{int(lo)}-{int(lo) + 100} MHz": int(((f >= lo) & (f < lo + 100)).sum())
            for lo in range(int(f.min() // 100 * 100), int(f.max()) + 1, 100)}

    def q(key):
        return [round(float(x), 3) for x in np.percentile([e[key] or 0 for e in ev], [5, 25, 50, 75, 95])]
    summary = {"events": len(ev), "session": "AGBT17A_999_68 (KIC 8462852, 2017)",
               "seen_in_one_on_look": sum(len(e["on_looks_seen"]) == 1 for e in ev),
               "seen_in_two_on_looks": sum(len(e["on_looks_seen"]) == 2 for e in ev),
               "by_frequency": {k: v for k, v in hist.items() if v},
               "drift_hz_s_percentiles_5_25_50_75_95": q("drift_hz_s"), "snr_percentiles": q("snr"),
               "off_snr_max_percentiles": q("off_snr_max"),
               "strongest_40": sorted(ev, key=lambda e: -e["snr"])[:40]}
    text = ("This project's search found these events in the KIC 8462852 session: a narrowband hit at the cut "
            "(S/N 10) in one or two of the three ON looks, nothing in the OFF looks, and no track in the other "
            "ON look(s), so the cadence test calls them unconfirmed rather than candidates or interference. "
            "Nothing has explained them. Summary:\n\n" + json.dumps(summary, indent=1)
            + "\n\nPropose a hypothesis that would explain some of them (instrumental, astrophysical, "
            "technological, or a property of the search), as something the engine can test.")
    return text, summary


def questions(store=STORE):
    """For the domain: every unexplained observation, in the engine's form."""
    got = one_look_events(store)
    return [] if got is None else [{"qid": QID, "text": got[0], "trigger": got[1]}]
