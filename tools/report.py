"""Write the report (docs/publishing.md) from the result records:
docs/report/report.md. Every number comes from a record; the prose around
the numbers is fixed here. The experiment's definition (signals a block,
the strength grid, the drift bins, the tolerances, the wrong choices, the
pipelines' versions) is read from the per-block records, the summary
record and the environment as run (method()), and the report is refused if
the records disagree with one another. The records it reads are listed at
the end of the report with their creation times and the commit that made
them.

    python tools/report.py
"""
import json
import math
import os
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("SSY_DATA") or ROOT / "data")
OUT = ROOT / "docs" / "report" / "report.md"

VERSION = "1.14"
DATE = "2026-12-08"
DOI, DOI_VERSION = "10.5281/zenodo.24709150", "1.13"   # the latest version deposited on Zenodo
REVISIONS = (("0.1", "2026-11-18", "first draft."),
             ("1.0", "2026-11-19", "first release: the signals BLISS finds and this search misses traced stage by "
                         "stage, and the detector's misses measured."),
             ("1.1", "2026-11-19", "the code's repository, now public, linked."),
             ("1.2", "2026-11-19", "the third session, chosen and fixed in advance (NGC 6946 at C band): every "
                           "criterion held."),
             ("1.3", "2026-11-19", "recovery at every tested cut for all three sessions, with the paired difference "
                           "and blocks resampled in runs; step 12 described as meeting its criteria at the point "
                           "estimate; what the injections, the false-candidate control and the comparison of "
                           "whole pipelines do and do not measure."),
             ("1.4", "2026-11-19", "recovery weighted to each session's share of crowded and clean blocks beside the "
                           "sample's; the neighbouring-block check made over consecutive blocks of the session; "
                           "the matched cut by one rule throughout; the blocks of each session stated."),
             ("1.5", "2026-11-19", "checks of the planted signals: a tone in the voltages, finer sampling, the DC "
                                   "bin and a fixed flux, none of which moves recovery."),
             ("1.6", "2026-11-20", "what the code audits found, stated where it bears on the results: the 2016 "
                           "reads' DC bins, the false-candidate count and its intervals, turboSETI's zero drift and "
                           "fast-drift reporting, how BLISS was run; the planted signals counted per session; the "
                           "injection checks' small differences stated as such; references completed."),
             ("1.7", "2026-11-24", "a false-candidate control on four real cadences of other targets, chosen by a "
                           "rule fixed beforehand and searched whole, with the checks' verdicts on its candidates; and "
                           "signals planted in those cadences, to show how many real-looking signals the checks keep."),
             ("1.8", "2026-11-25", "the same signals planted by an independent injector (setigen); this search's recovery "
                           "scored at the middle of the look; what each check costs, with the band check's cost "
                           "stated as a hypothesis under test."),
             ("1.9", "2026-11-25", "a second draw of blocks for the independent injector, fixed before it ran; turboSETI's "
                           "recovery scored at the middle of the look beside this search's, with paired intervals by "
                           "session; the test for chance matches under each scoring."),
             ("1.10", "2026-11-25", "a third draw for the independent injector, from the 2016 session, fixed before it ran "
                            "and given beside the two 2017 draws at both cuts; the same-hit control on BLISS's "
                            "hits described for all ten of its blocks."),
             ("1.11", "2026-11-26", "control C: four more real cadences by the same rule, their false candidates, signals "
                            "planted in them, and the version of the checks that treats a listed band as context "
                            "adopted by the rule fixed before they were read."),
             ("1.12", "2026-11-27", "control C's counts all from its records and its records checked as one experiment; "
                            "its decision made again from its package alone; the two versions of the checks at S/N "
                            "10 and the exact Poisson limit beside the rule's interval."),
             ("1.13", "2026-12-01", "both pipelines' candidates through the same checks: a first run set aside for "
                                    "faults in its tool, the same blocks again, and a new draw that decides."),
             ("1.14", DATE, "both pipelines through the same checks at Parkes: a compatibility gate on a development "
                            "cadence, two validation cadences drawn by a seed fixed and committed beforehand, the real "
                            "cadences' false candidates (step 1), and both pipelines through checks version 6 under "
                            "protocol 2, with the result by cadence; and why step 12's rule passed over Parkes "
                            "(it named the files by a pattern Breakthrough Listen's Parkes files do not have), stated."))


def control_reading(inj):
    """Where the planted signals show the checks keep a real signal: (kinds of block where they do, where not)."""
    c = inj["cuts"]["30"]
    kinds = (("complete blocks", c["complete"]), ("blocks at the hit limit", c["capped"]))
    return ([k for k, x in kinds if x["reading"].startswith("the checks kept")],
            [k for k, x in kinds if not x["reading"].startswith("the checks kept")])


def control_summary(ctab, csum, inj):
    """One paragraph for the report's summary."""
    a30 = csum["groups"]["all four"]["at_30"]
    kept, lost = control_reading(inj)
    return (f"Four real cadences of other targets, chosen by a rule fixed beforehand and searched whole, gave "
            f"{min(r['rate_30'] for r in ctab['sessions']):.2g} to {max(r['rate_30'] for r in ctab['sessions']):.2g} "
            f"false candidates a block at S/N 30 ({a30['rate']:.3g} over all four, bunched in "
            f"{a30['blocks_with_any']} of {n(a30['blocks'])} blocks), and the checks left none unexplained. "
            "Signals planted in the same cadences show "
            + (f"the checks keeping most real-looking signals in {' and '.join(kept)}" if kept else "the checks not "
               "shown to keep real-looking signals in either complete blocks or blocks at the hit limit")
            + (f", but not in {' and '.join(lost)}, which lie mostly in listed interference bands" if kept and lost
               else "") + ".")


def control_section(ctab, csum, inj, replay, recheck, checks_left_out=None):
    """The report's lines on control B and the signals planted in its cadences, from their records."""
    L = []
    w = L.append
    groups, rows = csum["groups"], {s["target"]: s for s in csum["sessions"]}
    a30, l30, s30 = groups["all four"]["at_30"], groups["L band"]["at_30"], groups["S band"]["at_30"]
    wrong = csum["one_wrong_choice_on_the_project_sessions"]
    w("## A false-candidate control on four real cadences")
    w("")
    w("The false-candidate counts above judge each block with the 19 wrong choices of three ON looks, which "
      "stand in for cadences with no signal. To see what real cadences give, four cadences of other targets, "
      "never read by this project, were chosen by a rule fixed before any of their data was read (the first "
      "four Green Bank sessions, in the order of Breakthrough Listen's target list, in the layout the search was "
      "validated on). Each was searched whole by the search as frozen, in its own time order. No candidate in "
      "them is taken to be a signal, so what they give is a false-alarm count on real cadences.")
    w("")
    w("| cadence | band | blocks | candidates at S/N 30 | a block | at S/N 10 | left unexplained by the checks |")
    w("|---|---|---|---|---|---|---|")
    for r in ctab["sessions"]:
        s = rows[r["target"]]
        w(f"| {r['target']} | {s['band']} | {n(r['blocks'])} | {n(r['candidates_30'])} | {r['rate_30']:.3g} | "
          f"{n(r['candidates_10'])} | {s['at_10']['unexplained']} |")
    run16 = a30["bootstrap_consecutive_blocks"]["16"]
    w(f"| all four | | {n(a30['blocks'])} | {n(a30['candidates'])} | {a30['rate']:.3g} | "
      f"{n(groups['all four']['at_10']['candidates'])} | {groups['all four']['at_10']['unexplained']} |")
    w("")
    w(f"The rate depends on the cadence: at S/N 30, {min(r['rate_30'] for r in ctab['sessions']):.2g} to "
      f"{max(r['rate_30'] for r in ctab['sessions']):.2g} a block. Over all four it is {a30['rate']:.3g}, and drawing "
      f"runs of 16 consecutive blocks again within each cadence gives {iv(run16, 2)}; that describes these four "
      "observations only, and four are too few to say how much the rate varies between sessions. The candidates "
      f"are bunched: all {n(a30['candidates'])} at S/N 30 lie in {a30['blocks_with_any']} of the {n(a30['blocks'])} "
      f"blocks, {a30['in_the_busiest_block']} of them in one. {a30['candidates_in_capped_blocks']} are in the "
      f"{a30['blocks_capped']} blocks where a look reached the search's limit on hits, which are the crowded "
      "ones; that the limit itself makes them is not shown.")
    w("")
    w(f"On the three L-band cadences the rate at S/N 30 is {l30['rate']:.2g} a block; one wrong choice of ON looks, "
      f"weighted as the published rates are, gives {wrong['2016']['rate_30']:.3g} on the 2016 session and "
      f"{wrong['2017']['rate_30']:.2g} on the 2017 one. So 2016's level of false candidates is not what these "
      "L-band cadences give in their real order, but the stand-in is not a steady guide either; different "
      "sessions are compared, so this cannot separate the method from the sessions' own interference. The "
      f"S-band cadence gives {s30['rate']:.2g}.")
    w("")
    by = groups["all four"]["at_10"]["by_verdict"]
    w(f"The checks called every one of the {n(groups['all four']['at_10']['candidates'])} candidates at S/N 10 and "
      f"over interference ({n(by['interference'])} shown, {n(by['likely interference'])} likely), and left none "
      "unexplained. Most of those verdicts rest on signs short of proof, chiefly zero or very low drift, "
      "look-alikes in the cadence and crowding. The tables and verdict counts were made again from the "
      f"packaged records alone ({'identical' if replay['tables_same'] and replay['summary_same'] else 'not identical'}), "
      f"and the checks run again from nothing changed {recheck['verdicts_differing']} of "
      f"{n(recheck['candidates'])} verdicts; both on the same computer, so not an independent verification.")
    w("")
    if inj:
        c = inj["cuts"]["30"]
        al, cp, co = c["all"], c["capped"], c["complete"]
        w("**Would the checks keep a real signal?** A zero means little if they would also explain away a "
          f"signal. Following a protocol fixed beforehand, {n(inj['signals'])} signals were planted in the ON "
          f"looks of {inj['blocks']} blocks of these cadences, half the blocks at the hit limit and half complete, "
          "drawn by their completeness alone, and put through the search, the cadence test and the checks as "
          "they are:")
        w("")
        w("| blocks | signals counted | a hit in an ON look at S/N 30 | candidates | left unexplained | "
          "unexplained among candidates (95% over blocks) |")
        w("|---|---|---|---|---|---|")
        for name, x in (("complete", co), ("at the hit limit", cp), ("all", al)):
            share, ivc = x["unexplained_of_candidates"], x["unexplained_of_candidates_interval"]
            shown = "—" if share is None else f"{share:.2f}" + (f" ({ivc[0]:.2f} to {ivc[1]:.2f})" if ivc else "")
            w(f"| {name} | {n(x['counted'])} | {n(x['hit_in_any_on_look'])} | {n(x['candidates'])} | "
              f"{n(x['unexplained'])} | {shown} |")
        w("")
        kept, lost = control_reading(inj)
        cited = list(c["what_the_checks_cited_against_kept_signals"].items())
        if cited:
            w(f"Against the planted candidates they did not keep, the check cited most was {cited[0][0]} "
              f"({n(cited[0][1])} times), then " + ", ".join(f"{k} ({n(v)})" for k, v in cited[1:4]) + ". A signal "
              "in a listed interference band is marked likely interference whatever it is, and the crowded blocks "
              "lie mostly in those bands; so there the checks cannot keep a real signal, by design.")
            w("")
        w("By the reading fixed in the protocol (informative where the lower end of the interval for unexplained "
          "among candidates is at least 0.5), "
          + (f"the checks kept planted signals in {' and '.join(kept)}" if kept else "the checks were not shown to "
             "keep planted signals in either kind of block")
          + (f", and were not shown to keep them in {' and '.join(lost)}" if kept and lost else "")
          + ". " + ("So control B's zero is informative in " + " and ".join(kept) + (
              ", and says little in " + " and ".join(lost) if lost else "") + "." if kept else
                    "So control B's zero says little about whether a real signal there would be kept.")
          + " Planted tones are clean and do not behave like every real transmitter.")
        w("")
        wt = inj.get("weighted_to_control_b", {}).get("30")
        if wt:
            u = wt["unexplained_of_candidates"]
            w(f"The sample takes as many capped blocks as complete ones; control B's own blocks are "
              f"{100 * wt['share_of_blocks_capped']:.0f}% capped. Reweighted to that mix, the checks leave "
              f"{u[0]:.2f} ({u[1]:.2f} to {u[2]:.2f}) of planted candidates unexplained at S/N 30.")
            w("")
    if checks_left_out:
        lo = checks_left_out["cuts"]["30"]
        band = lo.get("known interference bands")
        if band:
            kept = band["planted_kept_without_it"]
            others = sorted(((k, v) for k, v in lo.items() if k != "known interference bands"),
                            key=lambda kv: -sum(kv[1]["planted_kept_without_it"].values()))
            w("**What each check costs.** Each check was left out in turn, from the verdicts already recorded. At "
              f"S/N 30, the known-band check is the only check standing against {n(sum(kept.values()))} of the "
              f"planted candidates the checks did not keep ({n(kept['complete'])} in complete blocks, "
              f"{n(kept['capped'])} capped), and the only one against {band['control_b_unexplained_without_it']} "
              f"of control B's {n(groups['all four']['at_30']['candidates'])} candidates. The next most costly is "
              f"{others[0][0]} ({n(sum(others[0][1]['planted_kept_without_it'].values()))}). So on these blocks the "
              "band check loses the most real-looking signals and removes almost nothing the other checks do not. "
              "This was found on control B, so it was a hypothesis there, not a result: a version of the "
              "checks with a band as context rather than a sign was fixed beforehand and tested on four new "
              "cadences, below.")
            w("")
    return L


def _count(k, one, many):
    return f"{WORDS_SMALL.get(k, n(k))} {one if k == 1 else many}"


WORDS_SMALL = {0: "no", 1: "one", 2: "two", 3: "three"}


CONTROL_C_PLANTED = (32, 3520)       # blocks and signals, fixed in docs/control-c.md


def control_c_problems(ttab, tsum, tinj, tver, treplay, tctx, control_b_tab):
    """Why control C's records are not the one experiment its protocol describes, judged as the rule fixed it."""
    out = []
    sessions = [r["session"] for r in ttab["sessions"]]
    if len(sessions) != 4 or len(set(sessions)) != 4:
        out.append(f"control C has sessions {sessions}, not four distinct ones")
    if set(sessions) & {r["session"] for r in control_b_tab["sessions"]}:
        out.append("control C shares a session with control B")
    if (tinj["blocks"], tinj["signals"]) != CONTROL_C_PLANTED:
        out.append(f"control C's planting is {tinj['blocks']} blocks of {tinj['signals']} signals, not "
                   f"{CONTROL_C_PLANTED[0]} of {CONTROL_C_PLANTED[1]}")
    for cut in CUTS_REPORTED:
        for k in ("capped", "complete", "all"):
            if tinj["cuts"][cut][k]["candidates"] != tinj["cuts_bands_as_context"][cut][k]["candidates"]:
                out.append(f"control C's planted candidates at {cut} ({k}) differ between the two versions")
        a, b = tctx["in_force"]["all four"][f"at_{cut}"], tctx["bands_as_context"]["all four"][f"at_{cut}"]
        if a["candidates"] != b["candidates"] or a["candidates"] != tsum["groups"]["all four"][f"at_{cut}"]["candidates"]:
            out.append(f"control C's real candidates at {cut} differ between the versions or the summary")
    if tver["real_unexplained_by_version_6"]["unexplained"] != tctx["bands_as_context"]["all four"]["at_30"]["unexplained"]:
        out.append("the verdict's real candidates left unexplained by version 6 are not the context record's")
    pc, pw, r, lim = (tver["planted_capped"], tver["planted_weighted"], tver["real_unexplained_by_version_6"],
                      tver["limits"])
    keeps = pc["interval"][0] > 0 and pw["interval"][0] > 0
    clean = r["rate"] <= lim["rate"] and r["interval"][1] <= lim["upper"]
    if (tver["keeps_more_real_signals"], tver["lets_no_more_interference_through"], tver["adopted"]) != \
            (keeps, clean, keeps and clean):
        out.append("control C's verdict does not follow from its own measures by the rule")
    if not (treplay["tables_same"] and treplay["summary_same"]):
        out.append("control C's package replay did not give the same tables and summary")
    return out


def control_c_summary(tsum, tver):
    """One sentence for the summary on control C, every count from its records."""
    a30 = tsum["groups"]["all four"]["at_30"]
    r = tver["real_unexplained_by_version_6"]
    left5 = a30["unexplained"]
    return (f"Four more cadences chosen by the same rule (control C) gave {a30['rate']:.2g} false candidates a block at "
            f"S/N 30, {'none' if left5 == 0 else n(left5)} left unexplained by the checks in force; there a version of the "
            "checks that treats a listed interference band as context, not a sign, "
            + (f"kept more of the planted signals and left {_count(r['unexplained'], 'real candidate', 'real candidates')}"
               f" unexplained in {n(r['blocks'])} blocks, and is adopted by the rule fixed before control C was read."
               if tver["adopted"] else "did not meet the rule fixed before control C was read, so the checks in "
               "force stay."))


def control_c_section(ttab, tsum, tinj, tver, treplay, control_b_rate, tctx):
    """The report's lines on control C and the version of the checks tested on it, from their records."""
    L = []
    w = L.append
    g = tsum["groups"]["all four"]
    a30, a10 = g["at_30"], g["at_10"]
    w("## Control C: four more cadences, and the checks with a band as context")
    w("")
    w("Control B suggested that the known-band check costs real-looking signals and removes almost nothing the "
      "others do not. A version of the checks that treats a listed interference band as context rather than a "
      "sign of interference (version 6), and a rule for adopting it, were fixed before four more cadences, chosen "
      "by control B's rule and never read by this project, were read (docs/control-c.md in the repository). Each "
      "was searched whole by the search as frozen, its candidates were judged by both versions, and signals were "
      f"planted in {tinj['blocks']} of its blocks as above, half at the hit limit and half complete.")
    w("")
    w("| cadence | blocks | candidates at S/N 30 | a block | at S/N 10 |")
    w("|---|---|---|---|---|")
    for r in ttab["sessions"]:
        w(f"| {r['target']} | {n(r['blocks'])} | {n(r['candidates_30'])} | {r['rate_30']:.3g} | {n(r['candidates_10'])} |")
    w(f"| all four | {n(a30['blocks'])} | {n(a30['candidates'])} | {a30['rate']:.3g} | {n(a10['candidates'])} |")
    w("")
    run16 = a30["bootstrap_consecutive_blocks"]["16"]
    w(f"Over all four the rate at S/N 30 is {a30['rate']:.2g} a block ({iv(run16, 2)} drawing runs of 16 consecutive "
      f"blocks again), against control B's {control_b_rate:.3g}; {a30['candidates_in_capped_blocks']} of the {n(a30['candidates'])} lie in "
      f"the {a30['blocks_capped']} blocks at the hit limit. The checks in force left {a30['unexplained']} unexplained "
      f"at S/N 30 and {a10['unexplained']} at S/N 10. The tables and verdict counts made again from the packaged "
      f"records alone were {'identical' if treplay['tables_same'] and treplay['summary_same'] else 'not identical'}, "
      "on the same computer.")
    w("")
    v5, v6 = tinj["cuts"]["30"], tinj["cuts_bands_as_context"]["30"]
    w("Planted candidates at S/N 30 left unexplained, by version:")
    w("")
    w("| blocks | candidates | the checks in force (5) | with a band as context (6) |")
    w("|---|---|---|---|")
    for name, k in (("complete", "complete"), ("at the hit limit", "capped"), ("all", "all")):
        w(f"| {name} | {n(v5[k]['candidates'])} | {n(v5[k]['unexplained'])} | {n(v6[k]['unexplained'])} |")
    w("")
    pc, pw, r = tver["planted_capped"], tver["planted_weighted"], tver["real_unexplained_by_version_6"]
    lim = tver["limits"]
    w("The rule, fixed before control C was read, adopts version 6 only if, at S/N 30:")
    w("")
    w("| criterion | required | measured |")
    w("|---|---|---|")
    w(f"| planted candidates left unexplained, version 6 less 5, in blocks at the hit limit | lower end above 0 | "
      f"{pc['difference']:+.3f} ({pc['interval'][0]:.3f} to {pc['interval'][1]:.3f}) |")
    w(f"| the same, weighted to control C's mix ({100 * tver['share_of_blocks_capped']:.0f}% of blocks at the limit) | "
      f"lower end above 0 | {pw['difference']:+.3f} ({pw['interval'][0]:.3f} to {pw['interval'][1]:.3f}) |")
    w(f"| control C's real candidates left unexplained by version 6 | at most {lim['rate']:g} a block, upper end at "
      f"most {lim['upper']:g} | {r['unexplained']} in {n(r['blocks'])} blocks, {r['rate']:.4f} a block "
      f"({r['interval'][0]:.4f} to {r['interval'][1]:.4f}) |")
    w("")
    w(f"The interval for real candidates resamples runs of {lim['run']} consecutive blocks within each cadence, the "
      f"rule's measure. An exact Poisson upper limit, which takes blocks as independent (they are not: interference "
      f"bunches), is {r['poisson_upper_95']:.4f} a block, also under the limit.")
    w("")
    c10, p5, p6 = tctx["bands_as_context"]["all four"]["at_10"], tinj["cuts"]["10"]["all"], \
        tinj["cuts_bands_as_context"]["10"]["all"]
    f10 = tctx["in_force"]["all four"]["at_10"]
    w("The rule was set at S/N 30. At S/N 10, supplementary and not part of it:")
    w("")
    w("| at S/N 10 | candidates | left unexplained, version 5 | version 6 |")
    w("|---|---|---|---|")
    w(f"| control C's real candidates | {n(f10['candidates'])} | {n(f10['unexplained'])} | {n(c10['unexplained'])} |")
    w(f"| planted candidates | {n(p5['candidates'])} | {n(p5['unexplained'])} | {n(p6['unexplained'])} |")
    w("")
    w("So at the lower cut version 6 also keeps more of the planted signals, and leaves more of the real "
      f"candidates unexplained ({n(c10['unexplained'])} against {n(f10['unexplained'])}, "
      f"{(lambda k: 'none' if k == 0 else n(k))(c10['by_verdict'].get('unexplained, strong', 0))} of them strong); a search at S/N 10 would have more of "
      "them to look into.")
    w("")
    w(("Both hold, so **version 6 is adopted** as the checks' next version: adopted by the rule, and in "
       "force since 27 November 2026. " if tver["adopted"] else
       "**Version 6 is not adopted**: the checks in force stay. ")
      + "Every candidate and verdict elsewhere in this report was judged by version 5 and is unchanged, except in "
      "this section and where both pipelines go through the same checks, which say which version they use. These are four more cadences from one telescope, and the "
      "planted signals are this project's own planting.")
    w("")
    return L


CUTS_REPORTED = ("10", "30")
KEYS = ("published", "mid", "mid_scaled")
SESSIONS = ("KIC8462852", "HIP17147", "NGC6946")
SIGNALS_A_BLOCK = 110


def published_totals(target):
    """Each cut's planted signals found by both pipelines in the matched records, counted as the matched tables
    count them: this search in all three ON looks, turboSETI in all three and three ON hits."""
    folder = next(f for f in (DATA / "matched").glob(f"{target}-*") if f.is_dir())
    got = {c: {"signals": 0, "ours": 0, "turboseti": 0} for c in CUTS_REPORTED}
    for p in folder.glob("block_*.json"):
        for w_ in json.loads(p.read_text(encoding="utf-8"))["tones"]:
            for c in CUTS_REPORTED:
                got[c]["signals"] += 1
                got[c]["ours"] += w_["ours"][c]["three_looks"] == "recovered"
                got[c]["turboseti"] += (w_["turboseti"][c]["three_looks"] == "recovered"
                                        and w_["turboseti_on_hits"][c] == 3)
    return got


def rescoring_problems(mid, tt, ac):
    """Why the mid-look tables cannot be reported: the sessions, the blocks, the signals, each pipeline's published
    totals against the matched records', and this search's totals the same in both tables."""
    out = []
    for name, d in (("mid-look", mid), ("turboSETI's mid-look", tt), ("chance matches", ac)):
        if tuple(sorted(d["sessions"])) != tuple(sorted(SESSIONS)):
            out.append(f"{name}: sessions {sorted(d['sessions'])}")
    if out:
        return out
    for t in SESSIONS:
        m, x = mid["sessions"][t], tt["sessions"][t]
        if m["blocks"] != m["of"] or m["not_reproduced"] or x["blocks"] != x["of"] or x["blocks"] != m["blocks"]:
            out.append(f"{t}: blocks {m['blocks']} of {m['of']}, turboSETI's {x['blocks']} of {x['of']}")
            continue
        pub = published_totals(t)
        for c in CUTS_REPORTED:
            a, b = m[f"at_{c}"]["all"], x[f"at_{c}"]["all"]
            if not a["signals"] == b["signals"] == pub[c]["signals"] == SIGNALS_A_BLOCK * m["blocks"]:
                out.append(f"{t} at {c}: signals {a['signals']}, {b['signals']}, matched {pub[c]['signals']}")
            if (a["published"], b["ours_published"], b["turboseti_published"]) != (
                    pub[c]["ours"], pub[c]["ours"], pub[c]["turboseti"]):
                out.append(f"{t} at {c}: published totals differ from the matched records'")
            if any(a[k] != b[f"ours_{k}"] for k in KEYS):
                out.append(f"{t} at {c}: this search's totals differ between the two tables")
            if not x[f"at_{c}"].get("paired"):
                out.append(f"{t} at {c}: no paired intervals")
            for k in KEYS:
                if ac["sessions"][t][c][k]["at_signal"][1] != pub[c]["signals"]:
                    out.append(f"{t} at {c}: the chance-match test covers {ac['sessions'][t][c][k]['at_signal'][1]} "
                               "signals")
    return out


BLISS_CROWDED = (35, 129)     # the same-hit control's first two blocks, chosen for their false candidates
DRIFT_LABELS = ("0 to 0.15", "0.15 to 0.5", "0.5 to 1", "1 to 2", "2 to 4")


def injector_summary(ii, ii2=None, ii3=None):
    """One sentence for the summary on the independent injector."""
    c = ii["cuts"]["10"]
    d = c["own_minus_setigen_advantage"]
    return (f"Planted instead by setigen, an injector this project did not write, the same {n(ii['signals'])} signals "
            f"in {ii['blocks']} blocks of the 2017 session were found {n(c['setigen']['ours'])} times by this search and "
            f"{n(c['setigen']['turboseti'])} by turboSETI at S/N 10, against {n(c['own']['ours'])} and "
            f"{n(c['own']['turboseti'])} with this project's planting. The gap between them in share found was "
            + (f"{-d['difference']:.3f} wider with setigen's planting ({-d['interval'][1]:.3f} to "
               f"{-d['interval'][0]:.3f}), " if d["difference"] < 0 else
               f"{d['difference']:.3f} narrower with setigen's planting ({d['interval'][0]:.3f} to "
               f"{d['interval'][1]:.3f}), ")
            + ("so this project's planting favours this search." if c["reading"].startswith("the project") else
               "so it is not shown that this project's planting favours this search.")
            + (_second_draw_sentence(ii2) if ii2 else "")
            + (_third_draw_sentence(ii3) if ii3 else ""))


def _second_draw_sentence(ii2):
    d = ii2["cuts"]["10"]["own_minus_setigen_advantage"]
    if d["difference"] < 0:
        return (f" A second draw of {ii2['blocks']} other blocks, fixed before it ran, gave a gap "
                f"{-d['difference']:.3f} wider ({-d['interval'][1]:.3f} to {-d['interval'][0]:.3f}).")
    return (f" A second draw of {ii2['blocks']} other blocks, fixed before it ran, gave a gap "
            f"{d['difference']:.3f} narrower ({d['interval'][0]:.3f} to {d['interval'][1]:.3f}).")


def _third_draw_sentence(ii3):
    d = ii3["cuts"]["10"]["own_minus_setigen_advantage"]
    if d["difference"] < 0:
        return (f" A third, of {ii3['blocks']} blocks of the 2016 session, gave a gap "
                f"{-d['difference']:.3f} wider ({-d['interval'][1]:.3f} to {-d['interval'][0]:.3f}).")
    return (f" A third, of {ii3['blocks']} blocks of the 2016 session, gave a gap "
            f"{d['difference']:.3f} narrower ({d['interval'][0]:.3f} to {d['interval'][1]:.3f}).")


def injector_section(ii, first, second, third):
    L = []
    w = L.append
    w("## An independent injector")
    w("")
    w("Every recovery figure above comes from signals planted by this project's own method. To see whether that "
      "method suits this search better than turboSETI, the same signals (the same places, drifts and strengths) "
      f"were planted by setigen 2.7.0 in {ii['blocks']} blocks of the 2017 session (half crowded, half clean, drawn "
      "by class alone), by a protocol fixed beforehand, and both pipelines were run and scored exactly as above. "
      "setigen sets each signal's strength from its own estimate of the noise, so absolute recovery can differ "
      "between the two; the question is the gap between the pipelines. setigen plants with its Doppler smearing, "
      "its model of a tone integrated over a spectrum; a first run without it is described after the tables.")
    w("")
    w("| planting | S/N | this search | turboSETI | of |")
    w("|---|---|---|---|---|")
    for c in ("10", "30"):
        for how, name in (("own", "this project's"), ("setigen", "setigen's")):
            x = ii["cuts"][c][how]
            w(f"| {name} | {c} | {n(x['ours'])} | {n(x['turboseti'])} | {n(x['signals'])} |")
    w("")
    c = ii["cuts"]["10"]
    d = c["own_minus_setigen_advantage"]
    w(f"At S/N 10, this search's share found minus turboSETI's, with this project's planting less the same with "
      f"setigen's, is {d['difference']:+.3f} ({d['interval'][0]:+.3f} to {d['interval'][1]:+.3f}, blocks "
      "resampled). By the "
      "reading fixed beforehand, "
      + ("**this project's planting favours this search**, and the recovery comparison above overstates its lead "
         "by about that much on these blocks." if c["reading"].startswith("the project") else
         "it is not shown that this project's planting favours this search."
         + (" The gap is wider with setigen's planting, though the ratio is smaller "
            f"({c['setigen']['ratio']:g} against {c['own']['ratio']:g}): setigen's signals were found more often by "
            "both pipelines, which is expected, since its S/N is set from its own estimate of the noise."
            if d["interval"][1] < 0 else ""))
      + " By drift range (S/N 10; this search and turboSETI, this project's planting then setigen's):")
    w("")
    w("| drift (Hz/s) | this project's planting | setigen's |")
    w("|---|---|---|")
    for b, x in c["by_drift_bin"].items():
        w(f"| {DRIFT_LABELS[int(b)]} | {n(x['own']['ours'])} and {n(x['own']['turboseti'])} | "
          f"{n(x['setigen']['ours'])} and {n(x['setigen']['turboseti'])} |")
    w("")
    f10 = first["cuts"]["10"]
    fd, fast = f10["own_minus_setigen_advantage"], f10["by_drift_bin"]
    w("A first run of the same 16 blocks used setigen's default, which puts each spectrum's tone where it is at the "
      "spectrum's start rather than spreading it over the channels it crosses. Both pipelines are scored against "
      "the middle of the spectrum, within 6 Hz, so setigen's fast signals sat outside the tolerance: from 1 to 4 "
      f"Hz/s this search found {n(fast['3']['setigen']['ours'] + fast['4']['setigen']['ours'])} and turboSETI "
      f"{n(fast['3']['setigen']['turboseti'] + fast['4']['setigen']['turboseti'])}, against "
      f"{n(fast['3']['own']['ours'] + fast['4']['own']['ours'])} and "
      f"{n(fast['3']['own']['turboseti'] + fast['4']['own']['turboseti'])} with this project's planting. That run gave "
      f"a difference of {fd['difference']:+.3f} ({fd['interval'][0]:+.3f} to {fd['interval'][1]:+.3f}). The cause "
      "was measured on synthetic data, the change and the first run's records are logged in the protocol "
      "(docs/independent-injection.md), and nothing else was changed.")
    w("")
    d2 = second["cuts"]["10"]["own_minus_setigen_advantage"]
    w(f"Because that change was made after the first run had been seen, a second draw of {second['blocks']} other "
      "blocks (again half crowded, half clean, none of the first draw's) was fixed in the protocol, with its seed, "
      "before it ran, and planted with the same setting. Both draws come from one observation, the 2017 session: they "
      f"are separate blocks, not separate observations. So a third draw, of {third['blocks']} blocks of the 2016 "
      "session (HIP 17147), whose band is crowded with satellite signals, was also fixed in the protocol before it "
      "ran, with the same setting. The three draws, side by side and not pooled:")
    w("")
    w("| S/N | draw | blocks | planting | this search | turboSETI | of | difference (95% interval) |")
    w("|---|---|---|---|---|---|---|---|")
    for cut in CUTS_REPORTED:
        for name, t in (("first, 2017", ii), ("second, 2017", second), ("third, 2016", third)):
            cc = t["cuts"][cut]
            dd = cc["own_minus_setigen_advantage"]
            for how, label in (("own", "this project's"), ("setigen", "setigen's")):
                x = cc[how]
                last = (f"{dd['difference']:+.3f} ({dd['interval'][0]:+.3f} to {dd['interval'][1]:+.3f})"
                        if how == "own" else "")
                w(f"| {cut} | {name} | {t['blocks']} | {label} | {n(x['ours'])} | {n(x['turboseti'])} | "
                  f"{n(x['signals'])} | {last} |")
    w("")
    d3 = third["cuts"]["10"]["own_minus_setigen_advantage"]
    w("By the same reading at S/N 10, the second draw "
      + ("shows that **this project's planting favours this search**"
         if second["cuts"]["10"]["reading"].startswith("the project") else
         "does not show that this project's planting favours this search"
         + (", and the gap is again wider with setigen's planting" if d2["interval"][1] < 0 else ""))
      + "; the third draw "
      + ("shows that **this project's planting favours this search**."
         if third["cuts"]["10"]["reading"].startswith("the project") else
         "does not show it either"
         + (", and its gap is also wider with setigen's planting." if d3["interval"][1] < 0 else "."))
      + (" At S/N 30 every draw's interval also lies below 0." if all(
          t["cuts"]["30"]["own_minus_setigen_advantage"]["interval"][1] < 0 for t in (ii, second, third)) else
         " At S/N 30 not every draw's interval lies below 0."))
    w("")
    return L


def midlook_section(ml, tt, ac):
    L = []
    w = L.append
    w("## Scoring at the middle of the look")
    w("")
    w("A fast drifting signal's frequency is measured where the search's track fits it best, near the middle of a "
      "look, so a small error in drift moves the frequency at the look's start by that error times half the look. "
      "The published scoring compares at the start, and counts some detected signals as missed. The matched blocks "
      "were read and planted again with the same signals; a block counts only if it reproduces its published "
      "result exactly. This search's recovery at S/N 10, three ON looks:")
    w("")
    w("| session | blocks | as published | at mid-look | at mid-look, tolerances growing with drift |")
    w("|---|---|---|---|---|")
    for t, s in ml["sessions"].items():
        a = s["at_10"]["all"]
        w(f"| {t} | {s['blocks'] - len(s['not_reproduced'])} of {s['of']} | {n(a['published'])} | {n(a['mid'])} | "
          f"{n(a['mid_scaled'])} |")
    w("")
    fast = {t: s["at_10"]["by_drift_bin"].get("4") for t, s in ml["sessions"].items()}
    parts = [f"{t} {n(x['published'])} to {n(x['mid_scaled'])} of {n(x['signals'])}" for t, x in fast.items() if x]
    if parts:
        w("Most of the difference is at 2 to 4 Hz/s (" + "; ".join(parts) + "). The growing tolerances are "
          "±max(6 Hz, 10 s × drift) and ±max(0.05, 0.08 × drift) Hz/s. No frozen verdict uses these scorings.")
        w("")
    at_sig = [sum(ac["sessions"][t][c][k]["at_signal"][i] for t in ac["sessions"] for c in CUTS_REPORTED for k in KEYS)
              for i in (0, 1)]
    shifted = [sum(ac["sessions"][t][c][k]["shifted"][i] for t in ac["sessions"] for c in CUTS_REPORTED for k in KEYS)
               for i in (0, 1)]
    pairs = sum(ac["sessions"][t][c][k]["close_pairs"] for t in ac["sessions"] for c in CUTS_REPORTED for k in KEYS)
    w("Wider tolerances could credit a signal with an event that was there anyway. Each signal's place was tested "
      "against the unplanted block's own events, under all three scorings at S/N 10 and 30, at the signal and at "
      "eight places shifted by 1.5 to 12 kHz (the signals are about 26 kHz apart): "
      f"{n(at_sig[0])} matches in {n(at_sig[1])} tests at the signals and {n(shifted[0])} in {n(shifted[1])} shifted. "
      f"{'No' if pairs == 0 else n(pairs)} two signals of a block lie within twice the widest tolerances of each "
      "other, so no event can be credited to two. The test does find a match where there is one: a signal placed on "
      "an unplanted event matched it in 150 of 243 cases, the rest being events whose looks disagree in drift by more "
      "than the tolerance. Its limits: it is of this search's events, not turboSETI's; it tests the unplanted "
      "background, not an event a planted signal itself creates beside the true one; and its reach is these 306 "
      "blocks (docs/audits.md in the repository has the errors behind it).")
    w("")
    w("turboSETI's hits on the same blocks were scored the same three ways. It reports each hit's frequency at the "
      "start of its look, so half a look's drift is added to compare at the middle. Recovery at S/N 10, this search "
      "then turboSETI:")
    w("")
    w("| session | blocks | of | as published | at mid-look | at mid-look, tolerances growing with drift |")
    w("|---|---|---|---|---|---|")
    keys = ("published", "mid", "mid_scaled")
    for t, s in tt["sessions"].items():
        a = s["at_10"]["all"]
        w(f"| {t} | {s['blocks']} | {n(a['signals'])} | "
          + " | ".join(f"{n(a['ours_' + k])} and {n(a['turboseti_' + k])}" for k in keys) + " |")
    w("")
    tot = {f"{who}_{k}": sum(s["at_10"]["all"][f"{who}_{k}"] for s in tt["sessions"].values())
           for who in ("ours", "turboseti") for k in keys}
    ratio = {k: tot[f"ours_{k}"] / max(tot[f"turboseti_{k}"], 1) for k in keys}
    w("Paired by block, this search's share found minus turboSETI's, and how far that moved from the published "
      "scoring (95% intervals from the session's blocks drawn again):")
    w("")
    w("| session | as published | at mid-look | change | mid-look, growing tolerances | change |")
    w("|---|---|---|---|---|---|")
    for t, s in tt["sessions"].items():
        pr = s["at_10"]["paired"]
        ch = pr["change_from_published"]
        cell = lambda x: f"{x['difference']:+.3f} ({x['interval'][0]:+.3f} to {x['interval'][1]:+.3f})"  # noqa: E731
        w(f"| {t} | {cell(pr['published'])} | {cell(pr['mid'])} | {cell(ch['mid'])} | {cell(pr['mid_scaled'])} | "
          f"{cell(ch['mid_scaled'])} |")
    w("")
    w(f"Over the three sessions this search found {ratio['published']:.2f} times as many signals as turboSETI under "
      f"the published scoring, {ratio['mid']:.2f} times at mid-look and {ratio['mid_scaled']:.2f} times with the "
      "growing tolerances. These are counts of planted signals recovered under these conditions, not sensitivities: "
      f"{ratio['mid_scaled']:.2f} times as many found does not mean signals {ratio['mid_scaled']:.2f} times weaker "
      "are found. "
      + ("Scoring at the middle of the look does not narrow the gap between the pipelines: it gains this search "
         "more than turboSETI." if ratio["mid_scaled"] >= ratio["published"] else
         "Scoring at the middle of the look narrows the gap between the pipelines, so the published comparison "
         "overstates it."))
    w("")
    return L


def end_to_end_problems(tabs, blocks):
    """Why the end-to-end tables are not what their block records give, [] when they are: each run's session tables
    made again from its records ({run: {session: [records]}}) and compared whole (found, kept, left, matched cuts,
    paired difference and interval, reading)."""
    import end_to_end
    out = []
    if set(tabs) != set(blocks):
        return [f"end-to-end: tables of {sorted(tabs)}, records of {sorted(blocks)}"]
    for d, t in tabs.items():
        if set(t["sessions"]) != set(blocks[d]):
            out.append(f"end-to-end {d}: its sessions are not the records'")
            continue
        for s, recs in blocks[d].items():
            v = t["sessions"][s]
            if (len(recs) != v["blocks"] or any(r["target"] != s for r in recs)
                    or len({r["block"] for r in recs}) != len(recs)):
                out.append(f"end-to-end {d}, {s}: the records are not {v['blocks']} blocks of it")
                continue
            got = json.loads(json.dumps(end_to_end.session_tables(recs)))
            out += [f"end-to-end {d}, {s}: the records do not give the table's {k}"
                    for k in sorted(set(got) | set(v)) if got.get(k) != v.get(k)]
    return out


# The end-to-end comparison's blocks as drawn, fixed here: (crowded, clean) by session. The first run's are draw 1's.
E2E_DRAWN = {
    "draw1": {"KIC8462852": ((43, 52, 56, 104, 148, 172, 198, 272), (60, 68, 135, 140, 179, 184, 240, 253)),
              "HIP17147": ((41, 141, 166, 172, 189, 203, 207, 225), (125, 156, 230, 231, 248, 255, 290, 300))},
    "draw2": {"KIC8462852": ((6, 51, 70, 98, 129, 144, 203, 209), (162, 168, 173, 225, 265, 274, 280, 289)),
              "HIP17147": ((3, 63, 98, 140, 142, 161, 192, 202), (82, 123, 157, 190, 191, 237, 277, 301))}}
E2E_DRAWN["first"] = E2E_DRAWN["draw1"]
E2E_SIGNALS = 110                                              # planted in each block


def end_to_end_frozen_problems(tabs, blocks):
    """Why a run's records or tables are not of the blocks drawn for it with every planted signal, [] when they are:
    each session's blocks and their classes as drawn (E2E_DRAWN), E2E_SIGNALS in each, and the table's totals."""
    out = []
    if set(tabs) != set(E2E_DRAWN) or set(blocks) != set(E2E_DRAWN):
        return [f"end-to-end: runs {sorted(set(tabs) | set(blocks))}, not {sorted(E2E_DRAWN)}"]
    for d, by in E2E_DRAWN.items():
        if set(tabs[d]["sessions"]) != set(by) or set(blocks[d]) != set(by):
            out.append(f"end-to-end {d}: its sessions are not {sorted(by)}")
            continue
        for s, (crowded, clean) in by.items():
            want = sorted([(b, "crowded") for b in crowded] + [(b, "clean") for b in clean])
            recs, v = blocks[d][s], tabs[d]["sessions"][s]
            if sorted((r["block"], r["class"]) for r in recs) != want:
                out.append(f"end-to-end {d}, {s}: the blocks are not those drawn for it")
            out += [f"end-to-end {d}, {s} block {r['block']}: {len(r['signals'])} signals, not {E2E_SIGNALS}"
                    for r in recs if len(r["signals"]) != E2E_SIGNALS]
            if (v["blocks"], v["signals"]) != (len(want), len(want) * E2E_SIGNALS):
                out.append(f"end-to-end {d}, {s}: the table is of {v['blocks']} blocks and {v['signals']} signals, not "
                           f"{len(want)} and {len(want) * E2E_SIGNALS}")
    return out


def end_to_end_checks_problems(tot, recs, kept):
    """Why the diagnostic's totals are not what its block records give, or a record is not a whole one of its block
    that reproduced the kept record (`kept`, the draw's block records by session), [] when they are."""
    import end_to_end_checks
    out = []
    for s in sorted(set(recs) | set(kept)):
        by = {r["block"]: r for r in kept.get(s, [])}
        if sorted(r["block"] for r in recs.get(s, [])) != sorted(by):
            out.append(f"end-to-end checks, {s}: the records are not of the draw's blocks")
            continue
        for r in recs[s]:
            k = by[r["block"]]
            out += end_to_end_checks.record_problems(r, s, k["block"], k["class"], k)
    got = json.loads(json.dumps({s: end_to_end_checks.session_totals(v) for s, v in recs.items()}))
    return out + [f"end-to-end checks, {s}: the records do not give the totals"
                  for s in sorted(set(got) | set(tot["sessions"])) if got.get(s) != tot["sessions"].get(s)]


E2E_SESSIONS = (("KIC8462852", "2017"), ("HIP17147", "2016"))
E2E_NAMES = (("ours", "this search"), ("turbo", "turboSETI"))


def _pd(d):
    return f"{d['difference']:+.3f} ({d['interval'][0]:.3f} to {d['interval'][1]:.3f})" if d else "-"


def end_to_end_summary(tabs):
    """The summary's sentences on both pipelines through the same checks."""
    parts = []
    for s, y in E2E_SESSIONS:
        v = tabs["draw2"]["sessions"][s]
        parts.append(f"in the {y} session, {v['reading']}"
                     + (f", {_pd(v['paired_difference'])} of the planted signals" if v["paired_difference"] else ""))
    return ("Both pipelines' candidates were put through the same checks (version 6) on blocks drawn for it, each "
            "pipeline at the cut where the checks leave at most 0.1 false candidates a block: " + "; ".join(parts)
            + ". That rate is a target for each pipeline's measured rate, not evidence that the two underlying rates "
            "are equal. A first run had faults in its tool and supports no conclusion; the draw given here was fixed after "
            "they were found and before it ran. The checks, and the hits they read, are this project's.")


def left_bound(v, p):
    """A pipeline's matched cut, the false candidates left there, and their exact two-sided 95% Poisson interval a
    block; None where it has no matched cut."""
    import measure
    q = v["pipelines"][p]
    c = q["matched_cut"]
    if c is None:
        return None
    k = round(q["left_curve"][c]["per_block"] * v["blocks"])
    lo, hi = measure.poisson_interval(k)
    return c, k, lo / v["blocks"], hi / v["blocks"]


def end_to_end_uncertainty(tabs):
    rows, below = [], []
    for s, y in E2E_SESSIONS:
        v = tabs["draw2"]["sessions"][s]
        for p, name in E2E_NAMES:
            b = left_bound(v, p)
            if b:
                rows.append(f"{y}, {name} at S/N {b[0]}: {b[1]} left in {v['blocks']} blocks, {b[2]:.3f} to {b[3]:.2f} "
                            "a block")
                below.append(b[3] < 0.1)
    said = ("So these blocks do not show either pipeline's rate below 0.1 with 95% confidence in either session. "
            if not any(below) else "")
    return ["**What a matched cut does and does not show.** The 0.1 a block is a target for each pipeline's measured "
            "rate (a point estimate), not evidence that the two pipelines' underlying rates are equal. Where none is "
            "left, the interval over blocks drawn again is 0 to 0, which says nothing about how large the rate could "
            "be. As a supplement that decides nothing, the exact two-sided 95% Poisson intervals at draw 2's matched "
            "cuts are: " + "; ".join(rows) + ". " + said + "These intervals assume that candidates are independent and "
            "that every block has one rate. Candidates bunch in crowded blocks, so the true uncertainty is larger. "
            "Each cut is also chosen on the counts it is then given for, which tends to make the rate there look low. "
            "The readings above are by the rule fixed beforehand and do not change.", ""]


def end_to_end_diagnostic(tot, tabs):
    """What the comparison's counts depend on, from the diagnostic's totals."""
    L = ["**What the counts depend on.** Draw 2's 32 blocks were run again with bookkeeping added "
         "(tools/end_to_end_checks.py). Every block gave its kept counts again, and the readings do not change.", ""]
    for s, y in E2E_SESSIONS:
        t = tot["sessions"][s]
        tw, own = t["member_hits_by_twins"], t["wrong_choice_candidates_with_own_hits_in_the_store"]

        def none_of(kind):
            by = [tw.get(f"turbo {kind} {k}", 0) for k in ("0", "1", "several")]
            return f"{n(by[0])} of {n(sum(by))}"

        def both(p, k):
            return sum(tw.get(f"{p} {kind} {k}", 0) for kind in ("planted", "plain"))
        order = {p: {k.split()[1]: m for k, m in t["planted_depending_on_order"].items() if k.startswith(p + " ")}
                 for p in ("ours", "turbo")}
        cut = tabs["draw2"]["sessions"][s]["pipelines"]["ours"]["matched_cut"]
        at = f" ({order['ours'].get(cut, 0)} at its matched cut, S/N {cut})" if cut else ""
        L += [f"- **{y} session.**",
              f"  - *Cut-short searches:* {n(len(t['incomplete_blocks']))} of {t['blocks']} blocks have a look whose "
              "search was cut short, which the verdicts did not carry. It can only turn \"unexplained, strong\" into "
              "\"unexplained, weak\", and both count the same.",
              f"  - *Own hits:* {n(own['ours'] + own['turbo'])} wrong-choice candidates have hits of their own in the "
              f"store. Leaving those out changed {n(sum(t['verdicts_changed_own_out'].values()))} verdicts, and the "
              f"left counts of {n(len(t['blocks_with_left_changed_own_out']))} blocks.",
              f"  - *Twins:* in the common evidence, turboSETI's member hits had no twin for {none_of('planted')} of "
              f"its planted and {none_of('plain')} of its wrong-choice ones, and several for {n(both('turbo', 'several'))}. "
              f"This search's had none for {n(both('ours', '0'))} and several for {n(both('ours', 'several'))}.",
              "  - *Match order:* where several candidates match a planted signal, the first is taken. That decides at "
              f"most {n(max(order['ours'].values(), default=0))} of this search's signals at any cut{at} and "
              f"{n(max(order['turbo'].values(), default=0))} of turboSETI's."]
        for c in t["left_at_30_and_over"]:
            by = "; ".join(f"check {x['check']} ({x['name']}): {x['strength']}" for x in c["cited"]) or "no check cites anything"
            L.append(f"  - *Left at S/N 30 or over:* block {c['block']}, "
                     f"{'this search' if c['pipeline'] == 'ours' else 'turboSETI'}, up to S/N {c['highest_cut']}: "
                     f"{c['frequency_mhz']:.6f} MHz, {c['drift_hz_s']:+.3f} Hz/s, S/N {c['snr']:.0f}, {c['verdict']}; {by}.")
    L += ["", "A turboSETI hit without a twin goes into the evidence as it is. Whether that changes its verdict was not "
          "measured, so equal treatment has a limit there. Each rerun compared its signals and wrong-choice counts with "
          "the kept ones as it ran and recorded only whether they matched; only the left counts can be compared again "
          "from the records. No rule was changed for the candidates left: they are "
          "examples, and a change to the checks would have to be tested on other blocks.", ""]
    return L


def end_to_end_section(tabs, blocks, tot):
    from injection_checks import _drift_bin
    first = "; ".join(f"{y}: {_pd(tabs['first']['sessions'][s]['paired_difference'])}" for s, y in E2E_SESSIONS)
    L = ["## Both pipelines through the same checks", "",
         "The comparison above is of whole pipelines up to their candidates; only this search's then go through the "
         "checks. Here every candidate of this search and of turboSETI goes through the same checks (version 6), by a "
         "protocol fixed beforehand (docs/end-to-end.md in the repository): 16 blocks a session, half crowded and "
         "half clean, 110 planted signals a block. A signal is kept if it is found in all three ON looks and the "
         "checks leave its candidate unexplained. A false candidate is one from the 19 wrong choices of ON looks "
         "that they leave unexplained. Each pipeline's matched cut is the lowest at which those are at most 0.1 a "
         "block, there and at every higher cut.", "",
         f"**A first run, set aside.** It read that turboSETI keeps more in both sessions ({first}). Looking into "
         "that result showed that its tool did not do what the protocol says: verdicts were reused at other cuts and "
         "in other blocks, the checks read each pipeline's own hits and not the same ones, and a candidate's own "
         "hits were left out by their place in a list. It supports no conclusion, for or against either pipeline, "
         "and its records are kept. How much each fault caused was not measured. Both pipelines are now judged "
         "against this search's hits at S/N 10. The signals, tolerances, cuts and reading did not change. The same "
         "32 blocks were run again (draw 1), and a new draw (draw 2), fixed before it ran, decides.", "",
         "| Draw | Session | This search's matched cut | turboSETI's | Kept by this search | Kept by turboSETI | "
         "Paired difference | Reading |", "|" + "---|" * 8]
    for d, name in (("draw2", "2 (decides)"), ("draw1", "1 (seen before)")):
        for s, y in E2E_SESSIONS:
            v = tabs[d]["sessions"][s]
            o, t = v["pipelines"]["ours"], v["pipelines"]["turbo"]
            k = [n(q["at_matched_cut"]["kept"]) if q["matched_cut"] else "-" for q in (o, t)]
            L.append(f"| {name} | {y} | {o['matched_cut'] or 'none'} | {t['matched_cut'] or 'none'} | {k[0]} | "
                     f"{k[1]} | {_pd(v['paired_difference'])} | {v['reading']} |")
    L += ["", "Draw 2 at every cut, with the signals kept by drift range (Hz/s):", ""]
    for s, y in E2E_SESSIONS:
        v = tabs["draw2"]["sessions"][s]
        sigs = [x for r in blocks[s] for x in r["signals"]]
        bins = sorted({_drift_bin(x["drift"]) for x in sigs}, key=lambda b: float(b.split("-")[0]))
        L += [f"**{y} session,** {n(len(sigs))} planted signals.", "",
              "| Pipeline | Cut | Left a block (95% interval) | Found | Kept | "
              + " | ".join(f"Kept, {b}" for b in bins) + " |", "|" + "---|" * (5 + len(bins))]
        for p, name in E2E_NAMES:
            q = v["pipelines"][p]
            for c in q["kept"]:
                lc = q["left_curve"][c]
                by = [sum(x["at"][c][p]["kept"] for x in sigs if _drift_bin(x["drift"]) == b) for b in bins]
                L.append(f"| {name} | {c} | {lc['per_block']:.4g} ({lc['interval'][0]:.2g} to "
                         f"{lc['interval'][1]:.2g}) | {n(q['found'][c])} | {n(q['kept'][c])} | "
                         + " | ".join(n(x) for x in by) + " |")
        called = []
        for p, name in E2E_NAMES:
            c = v["pipelines"][p]["matched_cut"] or "10"
            cnt = Counter(str(x["at"][c][p]["verdict"]).split(" (")[0] for x in sigs
                          if x["at"][c][p]["found"] and not x["at"][c][p]["kept"])
            called.append(f"{name} at S/N {c}, " + (", ".join(f"{k} {n(m)}" for k, m in sorted(cnt.items())) or "none"))
        L += ["", "Found and not kept, by what the checks called it, at the matched cut (S/N 10 where there is none): "
              + "; ".join(called) + ".", ""]
    L += end_to_end_uncertainty(tabs)
    L += end_to_end_diagnostic(tot, tabs)
    L += ["**Limits.** Sixteen blocks a session make the rates rough: one false candidate left is 0.0625 a block, and "
          "the two draws disagree on this search's 2016 rate. The checks were built around this search and the hits "
          "they read are this search's, so this is equal treatment, not a neutral judge. Two sessions from one "
          "telescope, and this project's own planted signals.", ""]
    return L

# The Parkes evaluation (docs/parkes-comparison.md): its records, by path. The comparison's own store is
# data/parkes_val, not data/'s; the gate and the cadences' selection were made in data/'s.
PARKES = (("gate", "analysis/parkes_gate.json"),
          ("selection", "analysis/parkes_selection/draw.json"),
          ("false", "parkes_val/analysis/parkes_false.json"),
          ("blocks", "parkes_val/analysis/parkes_comparison/draw.json"),
          ("tables", "parkes_val/analysis/parkes_comparison/tables.json"))
PARKES_PROTOCOL = ("docs/parkes-comparison.md", 2, 20261207)    # the protocol, end_to_end's protocol, the seed
PARKES_SIGNALS = 110                                             # planted in each block
PARKES_RATE = 0.1                                                # "left" a block that a matched cut may not pass


def parkes_records():
    """The Parkes records by name, refused when one is missing or was made from a tree with changes."""
    out = {}
    for name, rel in PARKES:
        p = DATA / rel
        if not p.exists():
            refuse(f"version {VERSION} reports the Parkes evaluation, and {p} is missing")
        r = json.loads(p.read_text(encoding="utf-8"))
        for pv in (r.get("provenance"), (r.get("provenance") or {}).get("code_changed_while_running")):
            if pv is None:
                continue
            if not pv.get("git_commit"):
                refuse(f"data/{rel} names no commit")
            if pv.get("uncommitted_changes") is not False:
                refuse(f"data/{rel} was made from a tree with uncommitted changes")
        if not r.get("provenance"):
            refuse(f"data/{rel} has no provenance")
        out[name] = r
    return out


def _cut_key(c):
    return float(c)


def parkes_problems(pk):
    """Why the Parkes records are not one experiment as its protocol fixes it, [] when they are: the same two
    cadences in the selection, step 1, the block draw and the tables; the gate passed; each cadence's blocks as
    drawn with every planted signal; each matched cut, count at it, left count and reading what the record's own
    curves and the protocol's rules give."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import end_to_end
    import matched_tables
    import measure
    g, sel, fa, dr, t = (pk[k] for k, _ in PARKES)
    out = []
    gate = g.get("gate", {})
    if not gate.get("passed") or gate.get("share", 0) < gate.get("needed", 1):
        out.append("Parkes: the compatibility gate did not pass")
    if (t.get("protocol"), t.get("protocol_version"), t.get("seed")) != PARKES_PROTOCOL:
        out.append(f"Parkes: the tables are not of {PARKES_PROTOCOL}")
    stars = [c["star"] for c in sel.get("chosen", [])]
    if g.get("cadence", {}).get("star") in stars:
        out.append("Parkes: the development cadence is one of the validation cadences")
    if (len(stars) != 2 or sorted(t["cadences"]) != sorted(stars) or sorted(dr["cadences"]) != sorted(stars)
            or sorted(v["target"] for v in fa["cadences"].values()) != sorted(stars)):
        return out + [f"Parkes: the records are not all of the two cadences selected, {stars}"]
    whole = {c["star"]: c["blocks"] for c in sel["chosen"]}
    for v in fa["cadences"].values():
        if v["blocks"] != whole[v["target"]]:
            out.append(f"Parkes step 1, {v['target']}: {v['blocks']} blocks, not the cadence's {whole[v['target']]}")
    per = dr.get("per_class")
    for s in stars:
        d, v = dr["cadences"][s], t["cadences"][s]
        got = Counter(d["blocks"].values())
        want_crowded = min(per, d["of"]["crowded"])
        if (got["crowded"], got["clean"]) != (want_crowded, 2 * per - want_crowded):
            out.append(f"Parkes {s}: the draw is not {want_crowded} crowded and {2 * per - want_crowded} clean")
        if (v["blocks"], v["signals"]) != (len(d["blocks"]), len(d["blocks"]) * PARKES_SIGNALS):
            out.append(f"Parkes {s}: the tables are of {v['blocks']} blocks and {v['signals']} signals, not the "
                       f"{len(d['blocks'])} drawn with {PARKES_SIGNALS} each")
        cuts = {}
        for p in ("ours", "turbo"):
            q = v["pipelines"][p]
            c = q["matched_cut"]
            cuts[p] = c
            if matched_tables._matched_cut(q["left_curve"])["cut"] != c:
                out.append(f"Parkes {s}, {p}: the matched cut is not what its curve of left candidates gives")
            if c is None:
                continue
            a, lm = q["at_matched_cut"], q["left_at_matched_cut"]
            if a["kept"] != q["kept"][c] or sum(a["kept_by_drift"].values()) != a["kept"]:
                out.append(f"Parkes {s}, {p}: the count kept at the matched cut differs between the tables")
            k = lm["left"]
            if (k != round(q["left_curve"][c]["per_block"] * v["blocks"]) or lm["blocks"] != v["blocks"]
                    or [round(x / v["blocks"], 3) for x in measure.poisson_interval(k)] != lm["poisson_interval"]):
                out.append(f"Parkes {s}, {p}: the left count at the matched cut or its Poisson interval differs")
        if v["reading"] != end_to_end.reading(v["paired_difference"], cuts["ours"], cuts["turbo"]):
            out.append(f"Parkes {s}: the reading is not what the protocol's rule gives")
        tw = v["turbo_without_twinless"]
        if tw["kept"] != v["pipelines"]["turbo"]["kept"]:
            out.append(f"Parkes {s}: turboSETI's count with members without a twin is not its count kept")
    return out


def _parkes_band(pk):
    """The validation cadences' band in MHz: their centre, and the blocks' width from the gate's layout."""
    geo = pk["gate"]["geometry"]
    width = geo["n_f"] * geo["foff"]
    spans = {(round(c["centre_mhz"] - c["blocks"] * width / 2), round(c["centre_mhz"] + c["blocks"] * width / 2))
             for c in pk["selection"]["chosen"]}
    if len(spans) != 1:
        refuse("the two Parkes cadences are not in one band")
    return spans.pop()


def _parkes_years(pk):
    import datetime
    ys = sorted({(datetime.date(1858, 11, 17) + datetime.timedelta(days=c["mjd"])).year for c in pk["selection"]["chosen"]})
    return " and ".join(str(y) for y in ys)


def parkes_summary(pk):
    """The summary's sentence on Parkes."""
    t = pk["tables"]["cadences"]
    lo, hi = _parkes_band(pk)
    stars = [c["star"] for c in pk["selection"]["chosen"]]
    reads = {t[s]["reading"] for s in stars}
    nb = sum(v["blocks"] for v in pk["false"]["cadences"].values())
    left = sum(v["cuts"]["10"]["unexplained"] for v in pk["false"]["cadences"].values())

    def by(s, first):
        d = t[s]["paired_difference"]
        return (f"{d['difference']:+.3f}{' of the planted signals' if first else ''} in {s} "
                f"({'95% interval ' if first else ''}{d['interval'][0]:.3f} to {d['interval'][1]:.3f})")
    return (f"At Parkes, in two cadences of {_parkes_years(pk)} at {lo / 1000:.1f} to {hi / 1000:.1f} GHz drawn by "
            "a seed fixed beforehand, both pipelines through the same checks by the same protocol read, in each "
            "cadence apart, "
            + (f"that {reads.pop()}: by {by(stars[0], True)} and {by(stars[1], False)}" if len(reads) == 1 else
               "; ".join(f"in {s}, {t[s]['reading']}" for s in stars))
            + ". " + (f"No candidate of either real cadence is left unexplained in their {n(nb)} blocks searched whole."
                      if left == 0 else f"{left} candidates of the real cadences are left unexplained in their "
                      f"{n(nb)} blocks searched whole."))


def parkes_section(pk, e2e):
    """The report's lines on the Parkes evaluation, from its records, by cadence and never pooled."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import vetting
    g, sel, fa, dr, tab = (pk[k] for k, _ in PARKES)
    gate, t = g["gate"], tab["cadences"]
    chosen = sel["chosen"]
    stars = [c["star"] for c in chosen]
    lo, hi = _parkes_band(pk)
    names = dict(E2E_NAMES)
    L = ["## Both pipelines through the same checks at Parkes", "",
         "Does the method carry to a second telescope's sky and band? The comparison above was run again on Parkes "
         "data, by a protocol written and committed before either validation cadence's spectra were read "
         "(docs/parkes-comparison.md in the repository): the same pipelines (this search, and turboSETI as above), "
         "the same cuts, the same checks (version 6) on every candidate of both, "
         f"and the same rules of reading, under protocol {tab['protocol_version']} of the end-to-end comparison. "
         "Nothing of the pipelines or of that protocol was changed for Parkes beyond adding the cadences. The common "
         "evidence the checks read, as the record gives it: " + tab["evidence"] + ".", ""]
    L += [f"**The gate.** Before any validation cadence was chosen, the search's file layout was tried on a "
          f"development cadence ({g['cadence']['star']}, never part of the result): {n(gate['recovered'])} of "
          f"{n(gate['of'])} planted signals ({gate['share']:.3f}) were recovered in all three ON looks at S/N 30, "
          f"against {gate['needed']:.3f} needed ({gate['needed'] / gate['green_bank']:.2g} of Green Bank's "
          f"{gate['green_bank']:.3f}). It {'passed' if gate['passed'] else 'did not pass'}.", ""]
    cads = []
    for c in chosen:
        d = dr["cadences"][c["star"]]
        got = Counter(d["blocks"].values())
        took = (f"{got['crowded']} of its {d['of']['crowded']} crowded blocks and {got['clean']} of its "
                f"{d['of']['clean']} clean" if got["crowded"] == dr["per_class"] else
                f"all {d['of']['crowded']} of its crowded blocks, as it has fewer than {dr['per_class']}, and "
                f"{got['clean']} of its {d['of']['clean']} clean to fill the {sum(got.values())}")
        cads.append((c, took))
    L += [f"**The cadences.** Two validation cadences were drawn with seed {sel['seed']} from a list of whole Parkes "
          f"runs committed before the draw (its SHA-256 begins {sel['list_sha256'][:16]}): "
          + " and ".join(f"{c['star']} (MJD {c['mjd']:.3f})" for c, _ in cads)
          + f", each six looks, source and reference in turn, of {n(chosen[0]['blocks'])} blocks from "
          f"{n(lo)} to {n(hi)} MHz. From each, {2 * dr['per_class']} blocks were drawn with seed {dr['seed']} by "
          "class alone (crowded: more than 20 hits at the cut, six looks together), and written down before any was "
          "run: " + "; ".join(f"from {c['star']}, {took}" for c, took in cads)
          + f". Each block had {PARKES_SIGNALS} planted signals, the same places, drifts and strengths for both "
          "pipelines. Their strength is in noise units only: no flux scale is known for Parkes here.", ""]
    fc = {v["target"]: v for v in fa["cadences"].values()}
    nb = sum(v["blocks"] for v in fc.values())

    def called(cut):
        return "; ".join(
            f"{s}, {n(fc[s]['cuts'][cut]['candidates'])}"
            + (" (" + ", ".join(f"{m} {k}" for k, m in sorted(fc[s]["cuts"][cut]["verdicts"].items())) + ")"
               if fc[s]["cuts"][cut]["verdicts"] else "") for s in stars)
    left = {s: fc[s]["cuts"]["10"]["unexplained"] + fc[s]["cuts"]["30"]["unexplained"] for s in stars}
    ivs = {tuple(round(x, 3) for x in fc[s]["cuts"]["10"]["interval_a_block"]) for s in stars}
    L += ["**Step 1: the real cadences.** Both cadences were first searched whole by the search as it is, and every "
          f"candidate judged by the checks. Candidates at S/N 10: {called('10')}; at S/N 30: {called('30')}. "
          + (f"No candidate of either real cadence is left unexplained in their {n(nb)} blocks: 0 a block in each, "
             "with an exact 95% interval of " + " and ".join(f"{a:.3g} to {b:.2g}" for a, b in sorted(ivs))
             + " a block." if not any(left.values()) else
             "Left unexplained: " + "; ".join(f"{s}, {left[s]}" for s in stars) + "."), ""]
    rows = (("This search's matched cut (95% interval over blocks)", lambda v: _cut(v, "ours")),
            ("turboSETI's matched cut", lambda v: _cut(v, "turbo")),
            ("Kept by this search at its cut", lambda v: _kept(v, "ours")),
            ("Kept by turboSETI at its cut", lambda v: _kept(v, "turbo")),
            ("**Paired difference, 95% interval over blocks**", lambda v: f"**{_pd(v['paired_difference'])}**"),
            ("**Reading**", lambda v: f"**{v['reading']}**"),
            ("Left a block at the matched cut, this search: count; exact Poisson 95%; resampled",
             lambda v: _left(v, "ours")),
            ("Left a block at the matched cut, turboSETI", lambda v: _left(v, "turbo")))
    L += ["**The result,** by cadence (never pooled). Each pipeline's matched cut is the lowest at which the "
          f"wrong-choice candidates the checks leave unexplained are at most {PARKES_RATE} a block, there and at "
          "every higher cut; a planted signal is kept if it is found in all three ON looks and the checks leave its "
          "candidate unexplained. The measure is this search's share kept less turboSETI's, paired by block, with "
          f"a 95% interval over blocks resampled ({n(tab['boot'])} draws). The Poisson interval and the resampled one "
          "of the left count are given beside it and decide nothing.", "",
          "| | " + " | ".join(stars) + " |", "|---|" + "---|" * len(stars),
          "| Planted signals | " + " | ".join(f"{n(t[s]['signals'])} ({t[s]['blocks']} blocks)" for s in stars) + " |"]
    L += [f"| {name} | " + " | ".join(f(t[s]) for s in stars) + " |" for name, f in rows]
    gb = e2e["draw2"]["sessions"]["KIC8462852"]
    reads = {t[s]["reading"] for s in stars}
    L += ["", ("In both cadences, " if len(reads) == 1 else "By cadence, ")
          + ("at each pipeline's own matched cut, this search keeps more planted signals than turboSETI"
             if reads == {"this search's lead survives the same checks"} else "the readings are as in the table")
          + f". At Green Bank, the deciding draw of the comparison above gave {_pd(gb['paired_difference'])} in the "
          "2017 session.", ""]
    bins = sorted(t[stars[0]]["pipelines"]["ours"]["at_matched_cut"]["kept_by_drift"], key=lambda b: float(b.split("-")[0]))
    per_bin = {s: {b: x["signals"] for b, x in t[s]["pipelines"]["ours"]["signals_at_every_cut"][
        t[s]["pipelines"]["ours"]["matched_cut"]]["by_drift"].items()} for s in stars}
    L += ["**Kept at the matched cut, by drift (Hz/s),** this search / turboSETI:", "",
          "| Drift | " + " | ".join(stars) + " |", "|---|" + "---|" * len(stars)]
    for b in bins:
        L.append(f"| {b.replace('-', ' to ')} | " + " | ".join(
            " / ".join(n(t[s]["pipelines"][p]["at_matched_cut"]["kept_by_drift"].get(b, 0)) for p in ("ours", "turbo"))
            for s in stars) + " |")
    sizes = {x for s in stars for x in per_bin[s].values()}
    fast = [b for b in bins if float(b.split("-")[0]) >= 0.5]
    share = []
    for s in stars:
        k = {p: t[s]["pipelines"][p]["at_matched_cut"]["kept_by_drift"] for p in ("ours", "turbo")}
        lead = sum(k["ours"].get(b, 0) - k["turbo"].get(b, 0) for b in bins)
        share.append(f"{100 * sum(k['ours'].get(b, 0) - k['turbo'].get(b, 0) for b in fast) / lead:.0f}% in {s}")
    over1 = [b for b in bins if float(b.split("-")[0]) >= 1]
    L += ["", (f"Each drift range has {n(sizes.pop())} signals. " if len(sizes) == 1 else "")
          + f"Of this search's lead in signals kept, {' and '.join(share)} is at drifts of 0.5 Hz/s and over; "
          f"above 1 Hz/s turboSETI keeps "
          + " and ".join(f"{n(sum(t[s]['pipelines']['turbo']['at_matched_cut']['kept_by_drift'].get(b, 0) for b in over1))} "
                         f"of {n(sum(per_bin[s][b] for b in over1))} in {s}" for s in stars)
          + ". Recovery by strength at every cut is in the record.", ""]

    def not_kept(s, p):
        a = t[s]["pipelines"][p]["at_matched_cut"]
        c = ", ".join(f"{n(m)} {k}" for k, m in sorted(a["found_not_kept_called"].items()))
        return f"{n(a['found'] - a['kept'])} of the {n(a['found'])} found in {s} ({c})"
    L += ["**Found but not kept.** At the matched cut the checks call some planted signals interference: "
          + "; ".join(f"for {names[p]}, " + " and ".join(not_kept(s, p) for s in stars) for p in ("ours", "turbo"))
          + ". **Wrong-choice candidates before the checks,** at the matched cut: "
          + "; ".join(f"{names[p]} " + " and ".join(
              f"{n(t[s]['pipelines'][p]['wrong_choice_candidates'][t[s]['pipelines'][p]['matched_cut']])} ({s})"
              for s in stars) for p in ("ours", "turbo"))
          + "; after the checks, the left rows above.", ""]
    tw = {s: t[s]["turbo_without_twinless"] for s in stars}
    ct = {s: t[s]["pipelines"]["turbo"]["matched_cut"] for s in stars}
    fewer = all(tw[s]["kept_without_twinless"][ct[s]] < tw[s]["kept"][ct[s]] for s in stars)
    L += ["**turboSETI's members with no twin.** Under the protocol, a turboSETI candidate is judged with its own hits "
          "where this search's hits have no twin of them. Many planted candidates rely on this: "
          + " and ".join(f"{n(tw[s]['with_twinless']['planted'])} of {n(tw[s]['candidates']['planted'])} in {s}"
                         for s in stars)
          + ", of which " + " and ".join(n(tw[s]["no_twin_at_all"]["planted"]) for s in stars)
          + " have no twin at all. Judged without those hits, turboSETI keeps "
          + " and ".join(f"{n(tw[s]['kept_without_twinless'][ct[s]])} rather than {n(tw[s]['kept'][ct[s]])} at "
                         f"cut {ct[s]} in {s}" for s in stars)
          + (". The reading above uses the larger count, the one more favourable to turboSETI." if fewer else
             ". The reading above uses the count with those hits."), ""]
    sec = {s: t[s]["seconds_a_block"] for s in stars}
    lanes = sorted({x for s in stars for x in sec[s]["lanes_beside"] if x is not None})
    trow = (("This search: search", "ours", "search"), ("This search: candidates and checks", "ours", "candidates_and_checks"),
            ("turboSETI: search (with its diagnostic runs, an upper bound)", "turbo", "search"),
            ("turboSETI: candidates and checks", "turbo", "candidates_and_checks"))
    say = {1: "one", 2: "two", 3: "three", 4: "four"}
    L += [f"**Time a block,** on this project's PC, with {say.get(lanes[0], lanes[0])} to "
          f"{say.get(lanes[-1], lanes[-1])} of the comparison's lanes running, its own included. Mean (median) "
          "seconds:", "", "| | " + " | ".join(stars) + " |", "|---|" + "---|" * len(stars)]
    L += [f"| {name} | " + " | ".join(f"{sec[s][p][k]['mean']:,.3g} ({sec[s][p][k]['median']:,.3g})" for s in stars)
          + " |" for name, p, k in trow]
    L.append("| Whole block, both pipelines | " + " | ".join(
        f"{sec[s]['block']['mean']:,.0f} ({sec[s]['block']['median']:,.0f})" for s in stars) + " |")
    top = max(h for _, h, _ in vetting.BANDS)
    L += ["", f"**Limits.** Two cadences, both from {_parkes_years(pk)} and in one band ({lo / 1000:.1f} to "
          f"{hi / 1000:.1f} GHz): they say whether the method carries to Parkes there, not across its bands or to "
          f"another receiver. The checks were built at Green Bank: check 3 lists no band above {top / 1000:.1f} GHz, "
          "and check 6 counts only the two cadences' files, which share one store. The planted signals are this "
          "project's own, as at Green Bank. The common evidence is this search's hits, so this is equal treatment, "
          "not a detector-neutral one. With "
          + " and ".join(sorted({str(t[s]["blocks"]) for s in stars})) + " blocks a cadence the left rates are rough: "
          f"one candidate left is {1 / max(t[s]['blocks'] for s in stars):.3g} a block. The per-block records and the protocol's log of the run are kept with the comparison's store.",
          ""]
    return L


def _cut(v, p):
    q = v["pipelines"][p]
    c = q["matched_cut"]
    if c is None:
        return "none"
    lowest = min(q["left_curve"], key=float)
    lo, hi = q["matched_cut_interval"]
    return f"{c}{', the lowest tried' if c == lowest else ''} ({lo or 'none'} to {hi or 'none'})"


def _kept(v, p):
    q = v["pipelines"][p]
    if q["matched_cut"] is None:
        return "-"
    k = q["at_matched_cut"]["kept"]
    return f"{n(k)} ({k / v['signals']:.3f})"


def _left(v, p):
    lm = v["pipelines"][p].get("left_at_matched_cut")
    if not lm:
        return "-"
    pi, ri = lm["poisson_interval"], lm["resampled_interval"]
    return (f"{lm['left']} in {lm['blocks']}; {lm['left'] / lm['blocks']:.3g} ({pi[0]:.3g} to {pi[1]:.3g}); "
            f"{ri[0]:.3g} to {ri[1]:.3g}")


def load(path):
    return json.loads((DATA / path).read_text(encoding="utf-8"))


def refuse(why):
    sys.exit(f"report.py: the records disagree, no report written: {why}")


def method(b):
    """The experiment as the records define it, checked across all of them:
    every judged block planted the same number of signals on the same grid
    and was judged under the same wrong choices, and the summary record's
    signal count and tolerances agree."""
    folder = DATA / "matched" / f"{b['target']}-{b['session']}"
    blocks = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(folder.glob("block_*.json"))]
    if not len(blocks) == b["blocks"] == b["judged_blocks"]:
        refuse(f"{len(blocks)} block records, the summary gives {b['blocks']} blocks, {b['judged_blocks']} judged")
    per_block = {len(r["tones"]) for r in blocks}
    strengths = {tuple(sorted({t["s_in"] for t in r["tones"]})) for r in blocks}
    bins = {tuple(sorted({t["bin"] for t in r["tones"]})) for r in blocks}
    wrong = {len(v) for r in blocks for v in r["ours"]["false"].values()}
    if len(per_block) != 1 or len(strengths) != 1 or len(bins) != 1 or len(wrong) != 1:
        refuse(f"blocks differ: signals a block {per_block}, grids {len(strengths)}, drift bins {len(bins)}, "
               f"wrong choices {wrong}")
    (per_block,), (strengths,), (bins,), (wrong,) = per_block, strengths, bins, wrong
    if per_block * len(blocks) != b["tones"]:
        refuse(f"{len(blocks)} blocks of {per_block} signals is not the {b['tones']} the summary gives")
    if wrong != 19:
        refuse(f"{wrong} wrong choices a block, not the 19 other ways of choosing three of six looks")
    tol = load("measurements/matched.json")["tolerances"]
    turbo = re.search(r"^turbo-seti==(\S+)", (ROOT / "docs" / "environments" / "turboseti-windows.txt")
                      .read_text(encoding="utf-8"), re.M)
    return {"per_block": per_block, "strengths": strengths, "bins": len(bins),
            "max_drift": max(abs(t["drift"]) for r in blocks for t in r["tones"]),
            "at_each_point": b["tones"] // (len(strengths) * len(bins)), "tol_hz": tol[0], "tol_drift": tol[1],
            "wrong": wrong, "turboseti": turbo.group(1) if turbo else refuse("no turboSETI version recorded")}


def iv(x, digits=3):
    return f"{x[0]:.{digits}g} to {x[1]:.{digits}g}"


WORDS = {5: "five", 8: "eight", 11: "eleven"}


def n(x):
    return f"{x:,}"


SERIES = (("ours", "this search", "#2a78d6", "circle"),
          ("bliss_ours", "BLISS's hits, this search's test", "#eb6834", "square"),
          ("turboseti", "turboSETI", "#1baf7a", "triangle"))


def figure(rows, path):
    """Share of planted signals found in all three ON looks at each matched
    cut, against S_in, one panel a drift bin: an SVG with no dependencies."""
    bins = []
    for r in rows:
        if tuple(r["drift_hz_s"]) not in bins:
            bins.append(tuple(r["drift_hz_s"]))
    s_ins = sorted({r["s_in"] for r in rows})
    pw, ph, ml, mt, gap = 168, 150, 46, 34, 14
    W, H = ml + len(bins) * (pw + gap), mt + ph + 92
    x = lambda i: i * (pw - 12) / (len(s_ins) - 1) + 6  # noqa: E731
    y = lambda v: ph - v * ph  # noqa: E731
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         'font-family="Helvetica, Arial, sans-serif" font-size="11">',
         f'<rect width="{W}" height="{H}" fill="#fcfcfb"/>']
    for b, rng in enumerate(bins):
        ox = ml + b * (pw + gap)
        o.append(f'<g transform="translate({ox},{mt})">')
        o.append(f'<text x="{pw / 2}" y="-12" text-anchor="middle" fill="#1f1f1e">drift {rng[0]:g} to {rng[1]:g} '
                 'Hz/s</text>')
        for v in (0, 0.5, 1):
            o.append(f'<line x1="0" x2="{pw}" y1="{y(v)}" y2="{y(v)}" stroke="#e4e3df" stroke-width="1"/>')
            if b == 0:
                o.append(f'<text x="-6" y="{y(v) + 4}" text-anchor="end" fill="#5f5e5a">{v:.0%}</text>')
        for i, si in enumerate(s_ins):
            if si in (10, 40, 120, 400):
                o.append(f'<text x="{x(i)}" y="{ph + 16}" text-anchor="middle" fill="#5f5e5a">{si}</text>')
        for key, _, col, mark in SERIES:
            pts = []
            for i, si in enumerate(s_ins):
                r = next(r for r in rows if tuple(r["drift_hz_s"]) == rng and r["s_in"] == si)
                pts.append((x(i), y(r[key]["recovered"] / r[key]["planted"])))
            o.append('<polyline fill="none" stroke="{}" stroke-width="2" points="{}"/>'.format(
                col, " ".join(f"{a:.1f},{c:.1f}" for a, c in pts)))
            for a, c in pts:
                if mark == "circle":
                    o.append(f'<circle cx="{a:.1f}" cy="{c:.1f}" r="4" fill="{col}" stroke="#fcfcfb" stroke-width="2"/>')
                elif mark == "square":
                    o.append(f'<rect x="{a - 4:.1f}" y="{c - 4:.1f}" width="8" height="8" rx="1" fill="{col}" '
                             'stroke="#fcfcfb" stroke-width="2"/>')
                else:
                    o.append(f'<path d="M{a:.1f},{c - 5:.1f} L{a + 5:.1f},{c + 4:.1f} L{a - 5:.1f},{c + 4:.1f} Z" '
                             f'fill="{col}" stroke="#fcfcfb" stroke-width="2"/>')
        o.append("</g>")
    o.append(f'<text x="{ml + (W - ml) / 2}" y="{mt + ph + 36}" text-anchor="middle" fill="#5f5e5a">'
             'signal strength S_in</text>')
    lx = ml
    for _, label, col, mark in SERIES:
        o.append(f'<line x1="{lx}" x2="{lx + 22}" y1="{H - 22}" y2="{H - 22}" stroke="{col}" stroke-width="2"/>')
        cx, cy = lx + 11, H - 22
        if mark == "circle":
            o.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="{col}" stroke="#fcfcfb" stroke-width="2"/>')
        elif mark == "square":
            o.append(f'<rect x="{cx - 4}" y="{cy - 4}" width="8" height="8" rx="1" fill="{col}" stroke="#fcfcfb" '
                     'stroke-width="2"/>')
        else:
            o.append(f'<path d="M{cx},{cy - 5} L{cx + 5},{cy + 4} L{cx - 5},{cy + 4} Z" fill="{col}" '
                     'stroke="#fcfcfb" stroke-width="2"/>')
        o.append(f'<text x="{lx + 28}" y="{H - 18}" fill="#1f1f1e">{label}</text>')
        lx += 28 + 7 * len(label) + 30
    o.append("</svg>")
    path.write_text("\n".join(o) + "\n", encoding="utf-8")


def detector_cause(sig, cut=10.0):
    """One reading of the detector's stages for a signal it gave no matching
    hit for, from its looks without one (tools/detector_misses.py): the hit
    cap, the blanking for other hits, the noise of its block, or the
    detector's own S/N under the cut where the cadence test's is over it."""
    miss = [lk for lk in sig["looks"] if lk["matching_hit_snr"] is None]
    if not miss:
        return "found"
    if any(any(c["matching_hit_snr"] is not None for c in lk.get("raised_caps", [])) for lk in miss):
        return "the hit cap"
    # A hit within a few channels and 0.2 Hz/s that blanked the track and is as bright: the signal itself,
    # found but measured outside +-6 Hz and +-0.05 Hz/s.
    if any(any(abs(h["df_channels"]) <= 10 and abs(h["drift_hz_s"] - sig["drift"]) <= 0.2 and h["snr"] >= cut
               for h in lk["blanked_by_others"]["hits"]) for lk in miss):
        return "found, but measured outside the tolerances"
    if any(lk["blanked_by_others"]["share"] >= 0.25 for lk in miss):
        return "blanked for a stronger hit"
    if any(lk["exact_track"]["snr"] < cut and lk["exact_track"]["block_noise_over_median"] >= 1.5 for lk in miss):
        return "interference raising its block's noise"
    if any(lk["exact_track"]["snr"] < cut for lk in miss):
        return "under the cut on the detector's own measure"
    return "over the cut but not picked"


def detector_sentence(det):
    causes = {(s["block"], s["tone"]): detector_cause(s) for s in det["signals"]}
    c = Counter(causes.values())
    parts = ", ".join(f"{v} {k}" for k, v in c.most_common())
    out = (f"The {len(det['signals'])} signals the detector gave no matching hit for were measured through its "
           f"stages, the detector unchanged; the first failure seen in each: {parts}.")
    capped = [x["matching_hit_snr"] for s in det["signals"] if causes[(s["block"], s["tone"])] == "the hit cap"
              for lk in s["looks"] for x in lk.get("raised_caps", []) if x["matching_hit_snr"] is not None]
    caps = [x["cap"] for s in det["signals"] if causes[(s["block"], s["tone"])] == "the hit cap"
            for lk in s["looks"] for x in lk.get("raised_caps", []) if x["matching_hit_snr"] is not None]
    if capped:
        out += (f" The hit cap is the 2,000 hits kept a look: in crowded looks the signal, at S/N {min(capped):g} "
                f"to {max(capped):g}, lies below that many stronger hits, and a cap of {min(caps):,} to "
                f"{max(caps):,} finds it.")
    off = [s for s in det["signals"] if causes[(s["block"], s["tone"])] == "found, but measured outside the tolerances"]
    if off:
        dd = [abs(h["drift_hz_s"] - s["drift"]) for s in off for lk in s["looks"] if lk["matching_hit_snr"] is None
              for h in lk["blanked_by_others"]["hits"][:1]]
        out += (" Those measured outside the tolerances drift fast ("
                + " and ".join(f"{abs(s['drift']):.1f}" for s in off)
                + " Hz/s); their measured drift was "
                + (f"{min(dd):.2f}" if f"{min(dd):.2f}" == f"{max(dd):.2f}" else f"{min(dd):.2f} to {max(dd):.2f}")
                + " Hz/s off, just outside the tolerance.")
    return out + " Neither is changed here: the detector stays as step 10 ran it."


# The records the report is written from, and what each must be (refused otherwise): the 2017 comparison,
# step 10's and step 12's verdicts under their frozen configs, and analysis records of those sessions.
SESSIONS = {"KIC8462852": "AGBT17A_999_68", "HIP17147": "AGBT16A_999_192", "NGC6946": "AGBT19B_999_104"}
FROZEN_CONFIG_SHA = {10: "0af3a6340e1abdf40555a7862f1d07cbd53e75665495ca697469fc5b7714f188",
                     12: "de7a5b9d9675a886c537c7d7a79366d48d95ab57de2841a898dc8c57fc53ee7d"}


def record_problems(b, s10, s12, ops):
    """What does not belong together in the records: [] when they do."""
    bad = []
    if (b.get("target"), b.get("session")) != ("KIC8462852", SESSIONS["KIC8462852"]):
        bad.append(f"the BLISS comparison is of {b.get('target')} {b.get('session')}, not the 2017 session")
    for step, r, target in ((10, s10, "HIP17147"), (12, s12, "NGC6946")):
        if r is None:
            continue
        if (r.get("target"), r.get("session")) != (target, SESSIONS[target]):
            bad.append(f"step {step}'s verdict is of {r.get('target')} {r.get('session')}")
        if r.get("config_sha256") != FROZEN_CONFIG_SHA[step]:
            bad.append(f"step {step}'s verdict was made under another config than the frozen one")
    for x in (ops or {}).get("sessions", []):
        if SESSIONS.get(x.get("target")) != x.get("session"):
            bad.append(f"the operating points name {x.get('target')} {x.get('session')}, not a session of the report")
    return bad


def control_problems(records):
    """The same-hit control's records that did not run BLISS as pinned: [] when all did."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import matched
    return [f"the same-hit control's block {c.get('block')}: {x}" for c in records
            for x in (matched.bliss_pins_problems(c["provenance"]) if c.get("provenance") else ["no provenance"])]


def main():
    if REVISIONS[-1][0] != VERSION:
        refuse(f"version {VERSION}, and the report's revisions end at {REVISIONS[-1][0]}")
    b = load("measurements/matched-bliss.json")
    s10 = load("measurements/step10.json")
    s12_path = DATA / "measurements" / "step12.json"
    s12 = json.loads(s12_path.read_text(encoding="utf-8")) if s12_path.exists() else None
    dev12_path = DATA / "step12" / "deviations.json"
    devs12 = json.loads(dev12_path.read_text(encoding="utf-8")) if dev12_path.exists() else []
    bliss12_path = DATA / "step12" / "bliss_status.json"
    bliss12 = json.loads(bliss12_path.read_text(encoding="utf-8")) if bliss12_path.exists() else None
    inj = {}
    for name in ("voltage", "substeps", "dc", "flux"):
        pth = DATA / "analysis" / f"injection_{name}.json"
        if pth.exists():
            inj[name] = json.loads(pth.read_text(encoding="utf-8"))
    ops_path = DATA / "analysis" / "operating_points.json"
    ops = json.loads(ops_path.read_text(encoding="utf-8")) if ops_path.exists() else None
    bad = record_problems(b, s10, s12, ops)
    if bad:
        refuse("; ".join(bad))
    control_dir = DATA / "matched" / f"{b['target']}-{b['session']}" / "bliss_control"
    control = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(control_dir.glob("block_*.json"))]
    bad = control_problems(control)
    if bad:
        refuse("; ".join(bad))
    trace_path = DATA / "analysis" / "bliss_only" / "trace_summary.json"
    trace = json.loads(trace_path.read_text(encoding="utf-8")) if trace_path.exists() else None
    off_null = load("measurements/off_null.json")
    det_path = DATA / "analysis" / "bliss_only" / "detector_misses.json"
    det = json.loads(det_path.read_text(encoding="utf-8")) if det_path.exists() else None
    nc = DATA / "analysis" / "negative_controls"
    for p in ("tables.json", "summary.json", "package_replay.json", "package_recheck.json", "injection.json"):
        if not (nc / p).exists():
            refuse(f"version {VERSION} reports control B, and {nc / p} is missing")
    ctab, csum, creplay, crecheck, cinj = (json.loads((nc / p).read_text(encoding="utf-8")) for p in
                                           ("tables.json", "summary.json", "package_replay.json",
                                            "package_recheck.json", "injection.json"))
    if ctab["over_all"]["blocks"] != csum["groups"]["all four"]["at_30"]["blocks"]:
        refuse("control B's tables and summary count different blocks")
    later = {"cleft": nc / "injection_checks.json", "indep": DATA / "analysis" / "independent_injection" / "tables.json",
             "indep_first": DATA / "analysis" / "independent_injection" / "unsmeared" / "tables.json",
             "indep_second": DATA / "analysis" / "independent_injection" / "second" / "tables.json",
             "indep_third": DATA / "analysis" / "independent_injection" / "hip17147" / "tables.json",
             "mid": DATA / "analysis" / "midlook" / "tables.json",
             "turbo_mid": DATA / "analysis" / "midlook" / "turbo_tables.json",
             "assoc": DATA / "analysis" / "midlook" / "association_checks.json"}
    for p in later.values():
        if not p.exists():
            refuse(f"version {VERSION} reports {p}, which is missing")
    cleft, indep, indep_first, indep_second, indep_third, mid, turbo_mid, assoc = (json.loads(p.read_text(encoding="utf-8")) for p in later.values())
    cc = DATA / "analysis" / "negative_controls_c"
    names_c = ("tables.json", "summary.json", "injection.json", "verdict.json", "package_replay.json",
               "checks_context.json")
    for p in names_c:
        if not (cc / p).exists():
            refuse(f"version {VERSION} reports control C, and {cc / p} is missing")
    ttab, tsum, tinj, tver, treplay, tctx = (json.loads((cc / p).read_text(encoding="utf-8")) for p in names_c)
    bad = control_c_problems(ttab, tsum, tinj, tver, treplay, tctx, ctab)
    if bad:
        refuse("; ".join(bad))
    ed = DATA / "analysis" / "end_to_end"
    e2e = {}
    for d, sub in (("first", "first_run"), ("draw1", "draw1"), ("draw2", "draw2")):
        if not (ed / sub / "tables.json").exists():
            refuse(f"version {VERSION} reports {ed / sub / 'tables.json'}, which is missing")
        e2e[d] = json.loads((ed / sub / "tables.json").read_text(encoding="utf-8"))
    e2e_blocks = {d: {s: [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ed / sub).glob(f"{s}_*.json"))]
                      for s, _ in E2E_SESSIONS}
                  for d, sub in (("first", "first_run"), ("draw1", "draw1"), ("draw2", "draw2"))}
    bad = end_to_end_frozen_problems(e2e, e2e_blocks) + end_to_end_problems(e2e, e2e_blocks)
    if not (ed / "checks" / "draw2_totals.json").exists():
        refuse(f"version {VERSION} reports {ed / 'checks' / 'draw2_totals.json'}, which is missing")
    e2e_checks = json.loads((ed / "checks" / "draw2_totals.json").read_text(encoding="utf-8"))
    bad += end_to_end_checks_problems(e2e_checks, {
        s: [json.loads(p.read_text(encoding="utf-8")) for p in sorted((ed / "checks" / "draw2").glob(f"{s}_*.json"))]
        for s, _ in E2E_SESSIONS}, e2e_blocks["draw2"])
    if bad:
        refuse("; ".join(bad))
    pk = parkes_records()
    bad = parkes_problems(pk)
    if bad:
        refuse("; ".join(bad))
    blocks_c = sum(r["blocks"] for r in ttab["sessions"])
    if (len(ttab["sessions"]) != 4 or tsum["groups"]["all four"]["at_30"]["blocks"] != blocks_c
            or tver["real_unexplained_by_version_6"]["blocks"] != blocks_c or tver["cut"] != 30):
        refuse("control C's tables, summary and verdict do not cover the same four cadences at S/N 30")
    if {r["target"] for r in ttab["sessions"]} & {r["target"] for r in ctab["sessions"]}:
        refuse("control C shares a cadence with control B")
    if indep.get("smearing") is not True or indep_first.get("smearing") is not False:
        refuse("the independent injector's tables are not the smeared run and the first run")
    if indep_second.get("smearing") is not True or indep_second.get("draw") != 2:
        refuse("the independent injector's second tables are not the second draw, smeared")
    if (indep_third.get("smearing") is not True or indep_third.get("draw") != 3
            or indep_third.get("target") != "HIP17147"):
        refuse("the independent injector's third tables are not the third draw, smeared, of HIP17147")
    for name, t in (("first", indep_first), ("smeared", indep), ("second", indep_second),
                    ("third", indep_third)):
        if (t["blocks"], t["signals"]) != (16, 16 * SIGNALS_A_BLOCK) or any(
                t["cuts"][c][h]["signals"] != t["signals"] for c in CUTS_REPORTED for h in ("own", "setigen")):
            refuse(f"the independent injector's {name} tables are not 16 blocks of {SIGNALS_A_BLOCK} signals")
    bad = rescoring_problems(mid, turbo_mid, assoc)
    if bad:
        refuse("; ".join(bad[:5]))
    if any(s["blocks"] != s["of"] for s in mid["sessions"].values()) or len(mid["sessions"]) != 3:
        refuse("the mid-look rescoring is not complete for all three sessions")

    fc, tot = b["false_curves"], b["totals_matched"]
    at = {p: f"{float(c):g}" for p, c in b["matched_at"].items()}
    planted = b["tones"]
    pair = b["pairs_matched"]["ours/bliss_ours"]
    ours_r = fc["ours"][at["ours"]]
    turbo_r = fc["turboseti"][at["turboseti"]]
    hyb_r = fc["bliss_ours"][at["bliss_ours"]]
    bl = fc["bliss"]
    bl_min = min(bl.values(), key=lambda v: v["per_block"])
    bl_min_cut = next(c for c, v in bl.items() if v is bl_min)
    fr, rec = s10["false_rate"], s10["recovery_three_looks"]
    p10 = s10["supplementary"]["paired_ours_turboseti"]
    curved = s10["supplementary"]["paired_pass_production_curved"]
    rate = b["rate_matched"]
    over = sum(r["interval"][1] > rate for r in (ours_r, turbo_r, hyb_r))
    dev_path = DATA / "step10" / "deviations.json"
    devs = json.loads(dev_path.read_text(encoding="utf-8")) if dev_path.exists() else []
    m = method(b)
    grid = m["strengths"]

    L = []
    w = L.append
    w("# Comparing radio-signal searches on Breakthrough Listen data")
    w("")
    w(f"Ryan Clinton. Version {VERSION}, {DATE}.")
    w("")
    w("## Summary")
    w("")
    w("**How this was made.** I am an experienced IT infrastructure engineer and independent software "
      "developer specialising in AI-assisted software engineering and research. I have conceived and "
      "directed the development of multiple complex software projects spanning automated astronomical "
      "imaging, radio-signal detection, astronomical discovery, cybersecurity and data analysis.")
    w("")
    w("My expertise lies in directing and coordinating AI systems to undertake complex technical work, "
      "establishing development and quality assurance frameworks, challenging outputs, conducting "
      "cross-model technical reviews and translating ambitious concepts into functioning software.")
    w("")
    w("Most of the work, including the code, analysis and report, was undertaken by AI tools (Claude and "
      "ChatGPT) under my direction. I retain responsibility for the project's objectives, strategic "
      "direction, development standards, quality assurance and publication decisions.")
    w("")
    w("Whilst I have extensive practical expertise in AI-assisted development, I am not a professionally "
      "trained astrophysicist and do not have the specialist expertise to independently assess the "
      "scientific methodology. This work has undergone extensive AI-assisted technical review and "
      "reproducibility testing but has not been formally peer reviewed.")
    w("")
    w(f"This report compares a narrowband radio-signal search (SignalSearchYoke) with two published "
      f"pipelines, turboSETI and BLISS, on recorded Breakthrough Listen observations from the Green Bank "
      f"Telescope, by planting synthetic signals in the data ({n(planted)} in the 2017 session, "
      f"{n(s10['recovery_three_looks']['ours']['of'])} in the 2016 one"
      + (f", {n(s12['recovery_three_looks']['ours']['of'])} in the 2019 one" if s12 else "")
      + ") and counting how many each pipeline found, and how many false candidates each raised, on the same "
      "blocks.")
    w("")
    w(f"On a 2017 session ({b['target']}), at the cut where each pipeline's measured false-candidate rate is "
      f"at most {rate} a block (a point estimate; {'each' if over == 3 else f'{over} of the three'} 95% "
      f"interval{'s' if over not in (1, 3) else ''} reach{'es' if over in (1, 3) else ''} above it, and the cuts were chosen "
      f"on the blocks they were judged on), this search found {n(tot['ours'])} of the {n(planted)} signals in all three ON looks, turboSETI "
      f"{n(tot['turboseti'])}. BLISS run as its own pipeline (its GPU hits and its event stage) never "
      f"reached that false-candidate rate at any cut tested. BLISS's own hits put through this search's ON/OFF test did reach it, and found "
      f"{n(tot['bliss_ours'])}.")
    w("")
    w(f"On a second session, fixed in advance ({s10['target']}, 2016), this search again found far more "
      f"than turboSETI ({n(rec['ours']['recovered'])} against {n(rec['turboseti']['recovered'])}), but both "
      f"pipelines **failed** the false-candidate limit set beforehand: {fr['ours']['per_block']:.3g} and "
      f"{fr['turboseti']['per_block']:.3g} a block against {s10['rate_limit']}, almost all of this search's "
      f"in known satellite bands. That failure is part of the result.")
    w("")
    if s12:
        f12, r12 = s12["false_rate"], s12["recovery_three_looks"]
        held = all(v.startswith("holds") for v in s12["criteria"].values())
        w(f"On a third session, chosen by a rule from the archive's metadata and fixed in advance "
          f"({s12['target']}, a galaxy, at C band in 2019), "
          f"{'every criterion fixed beforehand was met at its point estimate' if held else 'not every criterion held'}: "
          f"this search found {n(r12['ours']['recovered'])} of {n(r12['ours']['of'])} signals against turboSETI's "
          f"{n(r12['turboseti']['recovered'])}, and "
          + ("neither raised a false candidate" if f12['ours']['per_block'] == 0 == f12['turboseti']['per_block']
             else f"they raised {f12['ours']['per_block']:.3g} and {f12['turboseti']['per_block']:.3g} false "
                  "candidates a block")
          + ". That band was quiet "
          f"({s12['of']['crowded']} of {s12['blocks']} blocks crowded), and {s12['blocks']} blocks leave the "
          f"rates' intervals reaching {f12['ours']['interval'][1]:.2g}, above the limit.")
        w("")
        w("These are three sessions from one telescope. They do not show better sensitivity in general.")
        w("")
        w(end_to_end_summary(e2e))
        w("")
        w(parkes_summary(pk))
        w("")
        w(injector_summary(indep, indep_second, indep_third))
        w("")
        w(control_summary(ctab, csum, cinj) + " " + control_c_summary(tsum, tver))
    else:
        w("These are two sessions from one telescope. They do not show better sensitivity in general.")
    w("")
    w("## The question")
    w("")
    w("Searches for narrowband technosignatures look for a tone drifting steadily in frequency that appears "
      "when the telescope points at the target (ON) and disappears when it points away (OFF). Two things "
      "decide how good a search is: how many real signals it finds, and how many interference signals it "
      "wrongly keeps. A pipeline can always find more by keeping more, so the fair comparison is how many "
      "planted signals each finds at the same rate of false candidates.")
    w("")
    w("## Method")
    w("")
    third = (f"; in 2019 all of the session's {s12['blocks']}" if s12 else "")
    w("- **Data.** Breakthrough Listen's high-resolution spectra (about 2.8 Hz channels) of a whole ON-OFF "
      "cadence: three ON looks at the target, each followed by an OFF look elsewhere. In 2017 and 2016, "
      f"{b['blocks']} blocks of frequency of each session, {b['classes']['crowded']} crowded with interference "
      f"and {b['classes']['clean']} clean, chosen at random within each class{third}. The false-candidate rates "
      "weight each class by its share of the session's blocks; the recovery counts are of the blocks measured, "
      "and are also given weighted to the session below.")
    w(f"- **Planted signals.** {m['per_block']} a block, in the ON looks only, across {len(grid)} strengths "
      f"(S_in {grid[0]:g} to {grid[-1]:g}, the signal-to-noise a search would give collecting all its power in "
      f"ideal noise) and {WORDS.get(m['bins'], m['bins'])} drift bins up to {math.ceil(m['max_drift']):g} Hz/s. "
      "Each look's signal is scaled to that look's own measured noise, so a signal has the same S_in in every "
      "ON look: this measures recovery at a controlled signal-to-noise, not of a transmitter of fixed flux "
      "whose signal-to-noise would vary from look to look.")
    if len(inj) == 4:
        def moved(rec):
            ks = list(rec["totals"])
            a, b = rec["totals"][ks[0]], rec["totals"][ks[1]]
            return max(abs(a[k] - b[k]) for k in a if k != "signals"), a["signals"]
        mv = {k: moved(inj[k]) for k in ("voltage", "dc", "flux")}
        vt = inj["voltage"]["totals"]
        mv["voltage"] = (max(abs(vt["voltage, 51 FFTs"][k] - vt["power, 32 sub-steps (in use)"][k])
                             for k in vt["voltage, 51 FFTs"] if k != "signals"), vt["voltage, 51 FFTs"]["signals"])
        w("- **The planting, checked** (separately, both pipelines, recovery at SNR 10 and 30): a tone added "
          "to synthetic voltages before they are squared, as a receiver sees it, against power added to the "
          f"spectra (at most {mv['voltage'][0]} of {n(mv['voltage'][1])} signals apart); finer sampling of the "
          "drift within a spectrum (the same recoveries); signals crossing the DC bin planted before its "
          f"blanking, as the sky's would be, against after (at most {mv['dc'][0]} of {n(mv['dc'][1])}; only "
          f"{sum(c['crossing_dc_in_an_on_look'] for c in inj['dc']['census'].values())} planted signals in all "
          "three sessions cross a DC bin); and one flux in all three ON looks against one S_in, on real blocks "
          f"(at most {mv['flux'][0]} of {n(mv['flux'][1])}). The differences are a "
          "few signals at most and do not change one pipeline against the other. Flux in Jy Hz on the results pages is nominal, from an assumed SEFD of 10 Jy "
          "measured at L and S band only.")
    w(f"- **Found** means detected in all three ON looks within ±{m['tol_hz']:g} Hz and ±{m['tol_drift']:g} Hz/s "
      "of the planted signal (the tolerances of Margot et al. 2023).")
    w(f"- **False candidates** are counted by running each pipeline with the wrong looks called ON: the {m['wrong']} "
      "other ways of choosing three of the six looks. Anything a pipeline keeps under a wrong choice is "
      "interference or noise. Candidates sharing a hit count once. This is a wrong-cadence control rate, "
      "not a calibrated false-alarm probability: the telescope's pointings were not assigned at random, the "
      "looks share their interference, and a wrong choice's looks are put in ON, OFF order, not in time "
      "order. How well it predicts false candidates in real cadences has not been measured.")
    w(f"- **Matched comparison.** Each pipeline's cut (its signal-to-noise threshold) is set where it "
      f"gives at most {rate} false candidates a block, and recovery is compared there.")
    w(f"- **Pipelines.** turboSETI {m['turboseti']}; BLISS at commit {b['config']['bliss_commit'][:7]} with its GPU "
      "backend and its own event stage; this search, which sums along every drift up to ±4 Hz/s with the "
      "smear removed, keeps hits from S/N 5 as shadow hits, and calls a candidate only when every ON look "
      "shows the signal and no OFF look does. Its candidate needs a hit at the cut in one ON look and the "
      "signal measured along its track in the others; turboSETI's needs a hit in each. So these are whole "
      "pipelines compared, detector and cadence test together; BLISS's hits through this search's test "
      "separate the two in part.")
    w("- **The second and third sessions** used criteria frozen before their data was read, with a fingerprint "
      "of the code checked at each stage; the third was chosen by a rule fixed beforehand, from the archive's "
      "metadata alone.")
    w("")
    w(f"## Results: the 2017 session ({b['target']}, {b['session']})")
    w("")
    w(f"| pipeline | cut | false candidates a block (95% interval) | signals found of {n(planted)} |")
    w("|---|---|---|---|")
    w(f"| this search | {at['ours']} | {ours_r['per_block']:.2g} ({iv(ours_r['interval'], 2)}) | "
      f"{n(tot['ours'])} |")
    w(f"| turboSETI | {at['turboseti']} | {turbo_r['per_block']:.2g} ({iv(turbo_r['interval'], 2)}) | "
      f"{n(tot['turboseti'])} |")
    w(f"| BLISS's hits, this search's ON/OFF test | {at['bliss_ours']} | {hyb_r['per_block']:.2g} "
      f"({iv(hyb_r['interval'], 2)}) | {n(tot['bliss_ours'])} |")
    w(f"| BLISS, its own pipeline | none reaches {rate} | lowest {bl_min['per_block']:.3g} (at {bl_min_cut}) | — |")
    w("")
    w(f"At its tested cut, each matched pipeline's measured false rate is at or below {rate} a block. These "
      f"are point estimates, and they differ; {'each 95% interval reaches' if over == 3 else f'{over} of the three 95% intervals reach'} "
      f"above {rate}, and the cuts were chosen on the same "
      f"blocks they are judged on. The pipelines are matched on the measured rate against the target, not "
      f"shown to lie below it. On the same {n(planted)} signals, this search and BLISS's hits through its test "
      f"both found {n(pair['both'])}; this search alone {n(pair['ours_only'])}, BLISS's hits alone "
      f"{n(pair['bliss_ours_only'])}. The difference, {pair['difference in share']:+.3f} of the signals "
      f"({iv(pair['interval'])}, {pair['how']}), holds for this session, these cuts and this signal grid.")
    w("")
    figure(b["recovery_matched"]["three_looks"]["all"], OUT.parent / "recovery.svg")
    w("![Share of planted signals found in all three ON looks, at each pipeline's matched cut, against signal "
      "strength, for each drift range.](recovery.svg)")
    w("")
    w("*Figure 1. Share of the planted signals found in all three ON looks at each pipeline's matched cut, "
      f"against signal strength (the {WORDS.get(len(grid), len(grid))} steps of the grid, evenly spaced), one "
      f"panel per drift range ({m['at_each_point']} signals at each point). At each pipeline's cut its measured "
      f"false rate is at or below {rate} a block; the rates differ, and their 95% intervals reach above "
      f"{rate} (the table above).*")
    w("")
    if control:
        if not set(BLISS_CROWDED) <= {c["block"] for c in control}:
            refuse(f"the same-hit control lacks blocks {BLISS_CROWDED}, the two chosen for their false candidates")
        rest = [c for c in control if c["block"] not in BLISS_CROWDED]
        w("**Why BLISS's own pipeline has no matched cut.** One list of BLISS's hits at S/N 30 was given to each "
          "ON/OFF logic in the same run, first on the two blocks that carry most of its false candidates "
          f"({' and '.join(str(k) for k in BLISS_CROWDED)}, chosen for that after the main result was seen), then "
          f"on {WORDS.get(len(rest), len(rest))} more chosen beforehand by seed, crowded and clean:")
        w("")
        cols = (("BLISS's event stage", "BLISS's event stage, same hits"),
                ("this search's test", "hits at 30, no shadow hits"),
                ("this search's test, with shadow hits", "hits at 30, shadow hits from 5"),
                ("this search's test, hits grouped at S/N 5", "hits at 5 (as bliss-judge)"))
        w("False candidates at S/N 30 (distinct, over the 19 wrong choices):")
        w("")
        w("| block | " + " | ".join(c[0] for c in cols) + " |")
        w("|---" * (len(cols) + 1) + "|")
        for c in control:
            w(f"| {c['block']} | " + " | ".join(n(c["false_distinct"][k]) for _, k in cols) + " |")
        w("")
        tot = {k: sum(c["false_distinct"][k] for c in rest) for _, k in cols}
        w(f"On blocks {' and '.join(str(k) for k in BLISS_CROWDED)}, with the hits the same, this search's test "
          "removes most of them: there BLISS's event stage is the larger cause. The rest come from BLISS grouping "
          "its hits at the higher cut; grouped at S/N 5 and cut afterwards, almost none are left. On the "
          f"{WORDS.get(len(rest), len(rest))} blocks chosen beforehand neither logic gives many (BLISS's event "
          f"stage {n(tot[cols[0][1]])}, this search's test {n(tot[cols[1][1]])}, and {n(tot[cols[3][1]])} on the "
          "hits grouped at S/N 5), so the event stage's large share is confined to the most crowded blocks.")
        w("")
    w(f"## Results: the 2016 session, fixed in advance ({s10['target']}, {s10['session']})")
    w("")
    w("| criterion, frozen before the data was read | result |")
    w("|---|---|")
    for k, v in s10["criteria"].items():
        w(f"| {k} | **{v}** |")
    w("")
    if devs:
        changed = sorted({x.split(": ", 1)[-1] for d in devs for x in d["problems"]})
        w(f"The code changed after the freeze, once: {', '.join(changed)}, logged as a deviation at each of the "
          f"{len(devs)} stages that ran on it ({', '.join(d['stage'] for d in devs)}) and printed in the verdict. "
          f"The reason logged: \"{devs[0]['why']}\" (data/step10/deviations.json).")
        w("")
    w(f"At the frozen cut ({s10['cut']}), this search raised {fr['ours']['per_block']:.3g} false candidates "
      f"a block ({iv(fr['ours']['interval'])}) and turboSETI {fr['turboseti']['per_block']:.3g} "
      f"({iv(fr['turboseti']['interval'])}), against a limit of {s10['rate_limit']}. Recovery held: "
      f"{n(rec['ours']['recovered'])} of {n(rec['ours']['of'])} against {n(rec['turboseti']['recovered'])}; "
      f"paired, {p10['difference']:+.3f} of the signals ({iv(p10['interval'])}). A second pass for curved "
      f"tracks, tested with it, found {n(curved['both'] + curved['first_only'])} of {n(curved['signals'])} "
      f"curved signals against production's {n(curved['both'] + curved['second_only'])}, losing none.")
    w("")
    w("Looked at afterwards, not one of the criteria: nearly all of this search's false candidates lie in "
      "blocks overlapping known satellite bands (GNSS, Inmarsat). No band has been masked, and the test has "
      "not been changed, because that would be choosing the rule after seeing the result.")
    w("")
    if s12:
        f12, r12 = s12["false_rate"], s12["recovery_three_looks"]
        cp = s12["curved_pass"]
        ck_ = [k for k in cp["recovery_three_looks_curved"] if k != "production"][0]
        w(f"## Results: the 2019 session, chosen and fixed in advance ({s12['target']}, {s12['session']})")
        w("")
        w(f"The session was chosen by a rule fixed before any listing was read: Breakthrough Listen's target list "
          f"(Isaacson et al. 2017), telescopes and bands in a fixed order, the first session with a whole ON-OFF "
          f"cadence and a file layout on which planted signals are recovered as on Green Bank's (checked on "
          f"synthetic noise). No Parkes session qualified under the rule as written, but not for want of data: the "
          f"rule named the product by file name (.0000.h5 or .0000.fil), and Breakthrough Listen's Parkes files of "
          f"2016 to 2018 are named otherwise (..._S_fine.h5 and ..._R_fine.h5), so it passed over 1,129 whole Parkes "
          f"runs in the replies it saved. The rule was applied as written, so the choice stands; Parkes is evaluated "
          f"separately, by its own protocol (below). This is Green Bank at C band, one recording node's "
          f"{s12['blocks']} blocks, all measured. (A first run of the rule, on a shorter target list, found no "
          f"session; the list was then extended once, before anything else was read.)")
        w("")
        w("| criterion, frozen before the data was read | result |")
        w("|---|---|")
        for k, v in s12["criteria"].items():
            w(f"| {k} | **{v}** |")
        w("")
        if devs12:
            changed = sorted({x.split(": ", 1)[-1] for d in devs12 for x in d["problems"]})
            w(f"The code changed after the freeze, once: {', '.join(changed)}, logged as a deviation at each of the "
              f"stages that ran on it and printed in the verdict. The reason logged: \"{devs12[0]['why']}\" "
              f"(data/step12/deviations.json).")
            w("")
        w(f"At the frozen cut ({s12['cut']}), both pipelines raised {f12['ours']['per_block']:.3g} false "
          f"candidates a block (95% interval {iv(f12['ours']['interval'])}), against a limit of "
          f"{s12['rate_limit']}: a rate of zero, but {s12['blocks']} blocks cannot show it below the limit. "
          f"This search found {n(r12['ours']['recovered'])} of {n(r12['ours']['of'])} signals in all three ON "
          f"looks, turboSETI {n(r12['turboseti']['recovered'])}. The curved pass found "
          f"{n(cp['recovery_three_looks_curved'][ck_]['recovered'])} of "
          f"{n(cp['recovery_three_looks_curved'][ck_]['of'])} curved signals against production's "
          f"{n(cp['recovery_three_looks_curved']['production']['recovered'])}, losing "
          f"{n(cp['production_recoveries_lost'])}. The band was quiet: {s12['of']['crowded']} of "
          f"{s12['blocks']} blocks crowded, against {s10['of']['crowded']} of "
          f"{s10['of']['crowded'] + s10['of']['clean']} in 2016.")
        w("")
    if ops:
        w("## Recovery at every operating point")
        w("")
        w("A single cut does not give one ratio between the pipelines. For each session, the same planted "
          "signals at the frozen cut (30 each), the published one (10 each) and each pipeline's matched cut "
          "(step 4's rule: the lowest tested cut from which the false-candidate rate's point estimate stays at "
          f"most {ops['rate']:g} at every higher cut). Supplementary and exploratory: the frozen verdicts above "
          "are unchanged.")
        w("")
        w("| session | operating point | cuts (this search, turboSETI) | found in the sample | false a block | "
          "paired difference in the sample | weighted to the session |")
        w("|---|---|---|---|---|---|---|")
        for ss in ops["sessions"]:
            for name, pt in ss["points"].items():
                if "found" not in pt:
                    w(f"| {ss['target']} | {name} | — | {pt['note']} | | | |")
                    continue
                pr = {x["windows_of"]: x for x in pt["sample"]}
                wt = pt["weighted"]
                w(f"| {ss['target']} | {name} | {pt['cuts'][0]}, {pt['cuts'][1]} | {n(pt['found'][0])} against "
                  f"{n(pt['found'][1])} of {n(ss['signals'])} | {pt['false_per_block'][0]:.3g}, "
                  f"{pt['false_per_block'][1]:.3g} | {pr[1]['difference']:+.3f} ({iv(pr[1]['interval'])}) | "
                  f"{100 * wt['share'][0]:.1f}% against {100 * wt['share'][1]:.1f}%, {wt['difference']:+.3f} "
                  f"({iv(wt['interval'])}) |")
        w("")
        samp = "; ".join(f"{ss['target']} {ss['sampled']['crowded']} of {ss['blocks']} against "
                         f"{ss['of']['crowded']} of {ss['of']['crowded'] + ss['of']['clean']}" for ss in ops["sessions"])
        moved = max(abs(pt["weighted"]["difference"] - pt["sample"][0]["difference"])
                    for ss in ops["sessions"] for pt in ss["points"].values() if "found" in pt)
        w(f"The sample's crowded blocks against the session's: {samp}. Weighting each class by its share of the "
          f"session (bootstrap over blocks within each class) moves the difference by at most {moved:.3f}, so "
          "no conclusion here rests on how the blocks were sampled. "
          "The paired difference in the sample has a bootstrap over blocks; resampling instead whole "
          "windows of four consecutive blocks of the session (block numbers, gaps of unmeasured blocks kept) "
          "barely widens it, but that tests only correlation between neighbouring blocks, and windows of "
          "sixteen leave too few windows (20 or fewer) for an interval (all in the record).")
        w("")
        w("At the lower cuts the ratio falls (about ten times as many found at 30 each, about three times at "
          "the matched cuts in 2019) while the difference in share grows. In 2016 no tested cut of this search "
          "reached the rate.")
        w("")
    w("## Limitations")
    w("")
    lo_p, hi_p = _parkes_band(pk)
    w(f"- {'Three' if s12 else 'Two'} observing sessions at Green Bank, one recording pipeline; at Parkes, two "
      f"cadences of {_parkes_years(pk)} in one band ({lo_p / 1000:.1f} to {hi_p / 1000:.1f} GHz), through the same "
      "checks (below). Nothing here speaks for Parkes' other bands, MeerKAT or another receiver.")
    w("- Steady drifts within ±4 Hz/s, plus one experiment with curved tracks; no pulsed or broadband "
      "signals.")
    if s12:
        w("- The 2017 session's cuts were chosen on the same blocks they were judged on. The 2016 and 2019 "
          "sessions were fixed in advance: in 2016 both false rates failed, in a band crowded with satellite "
          "signals; in 2019 every criterion held, in a quiet band where the rate's interval still reaches above "
          "the limit.")
    else:
        w("- The 2017 session's cuts were chosen on the same blocks they were judged on. Only the 2016 session "
          "was fixed in advance, and there both false rates failed.")
    w("- BLISS's hits through this search's test, and the same-hit control, are combinations of two "
      "pipelines, designed after the main result was seen.")
    if trace:
        tc = trace["counts"]
        null_share = sum(v >= trace["off_max"] for v in off_null["values"]) / len(off_null["values"])
        w(f"- Of the planted signals BLISS finds at S/N 10 and this search raises no candidate for, "
          f"{trace['signals']} were traced stage by stage. {tc['off_noise'] + tc['off_noise_and_shadow']} are "
          f"found strongly in all three ON looks and then called interference because one OFF look reaches "
          f"S/N {trace['off_max']:g} to 8 along the track with no OFF transmission identified: low-level OFF "
          f"evidence consistent with noise ({100 * null_share:.2g}% of {n(len(off_null['values']))} random "
          f"unplanted tracks reach {trace['off_max']:g}; that is the test's rate on noise, not a loss rate for "
          f"these signals, which were chosen because BLISS found them). "
          f"{tc['off_signal']} meet something real in an OFF look, "
          f"{tc['one_on_look'] + tc['no_on_hits']} are missed by the detector (mostly in crowded blocks) and "
          f"{tc['faint']} are too faint. The threshold was set beforehand and is not moved for this.")
    if det:
        w("- " + detector_sentence(det))
    if not s12:
        w("- A third session, chosen by a rule fixed in advance, is still to be measured; until it is, nothing "
          "here is claimed beyond these two sessions.")
    w("- The false-candidate controls are eight cadences in two sets of four: enough to show the rate varies "
      "between them, not to say how much it varies between sessions in general. Their intervals over blocks "
      "describe those observations only.")
    w("- The frozen recovery criterion compares two Wilson intervals, which treat the planted signals as "
      "independent; signals share their block and their session. The paired difference with a bootstrap over "
      "blocks (above) is the better measure, and it is supplementary. All the blocks of a session come from "
      "one observation, so none of these intervals speaks for other sessions.")
    if s12 and bliss12 and bliss12.get("not_possible"):
        w("- BLISS's hits through this search's test, supplementary in the third session, could not be run "
          "there: the step that hands BLISS each block expects a slice width these blocks do not have, and the "
          "frozen rule records that rather than adapting it.")
    w("")
    L.extend(end_to_end_section(e2e, e2e_blocks["draw2"], e2e_checks))
    L.extend(parkes_section(pk, e2e))
    L.extend(injector_section(indep, indep_first, indep_second, indep_third))
    L.extend(midlook_section(mid, turbo_mid, assoc))
    L.extend(control_section(ctab, csum, cinj, creplay, crecheck, cleft))
    L.extend(control_c_section(ttab, tsum, tinj, tver, treplay, csum["groups"]["all four"]["at_30"]["rate"], tctx))
    w("## What the code audits found that bears on these results")
    w("")
    w("A line-by-line audit of the code (docs/audits.md in the repository) found the following. None changes "
      "a frozen verdict; each is stated here so the numbers above are read as what they are.")
    w("")
    w("- **The 2016 reads' DC bins.** The 2016 session's coarse channels are 1,033,216 channels wide and its "
      "files' storage chunks 2^20; the reads blanked the receiver's DC spike at each chunk's middle, so its real "
      "DC spikes (tens of thousands of times the noise) stayed in and one ordinary channel a chunk was smoothed. "
      "None of the 4,016 false events at S/N 30 over the 19 wrong choices lies within 50 Hz of a DC channel (a "
      "spike in every look is vetoed by its OFF looks); step 10's records and verdict stand as made, and the "
      "same blocks read with the corrected rule are being compared. 2017 and 2019 are not affected.")
    w("- **False candidates a block** count the distinct candidates over all 19 wrong choices of ON looks "
      "together, not what one cadence would give; the union can be up to about 19 times one choice's rate. It is "
      "a control for comparing pipelines on the same blocks, not a calibrated false-alarm rate.")
    w("- **The false-candidate intervals** are a bootstrap over blocks within each class (a Poisson upper limit "
      "where a class has none). Where interference correlates between blocks they hold the true rate far less "
      "often than 95%: about 41% in a simulation like 2016, and no method tried fixes that. The 2016 rate's "
      "interval is therefore not a 95% interval.")
    w("- **The recovery intervals** with whole windows of neighbouring blocks resampled are a supplementary "
      "check; they too fall short of 95% when blocks correlate strongly (about 46 to 60% at a correlation of "
      "0.95 in simulation, 80 to 90% at 0.5 to 0.8).")
    w("- **turboSETI** as run (FindDoppler's defaults) never searches zero drift, and at fast drifts its reported "
      "frequency and drift can fall outside the ±6 Hz, ±0.05 Hz/s tolerances: of 60 strong signals at 2 to "
      "4 Hz/s it detected all, and the tolerances credit 5. The comparison is of whole pipelines, so detection, "
      "event association, the reported frequency and drift, and the matching rule all enter the difference.")
    w("- **BLISS** was run from its source at commit 2b98afe on its GPU, with its event stage ported line for line "
      "(and checked against the original on the hits it was given, not under the whole production chain). Its "
      "event stage keeps events with hits in two of the three ON looks; counting only three-ON events, its rate "
      "is still far above 0.1 a block at every cut (1.6 at S/N 100).")
    w("")
    w("## Data and code availability")
    w("")
    w("The observations are from the Breakthrough Listen Open Data Archive (Lebofsky et al. 2019, PASP 131, "
      "124505). Breakthrough Listen is managed by the Breakthrough Initiatives. The code is at "
      "https://github.com/Ryan-Clinton/SignalSearchYoke (this version was built from the commit named on "
      "its page). " + ("This version" if VERSION == DOI_VERSION else f"Version {DOI_VERSION}")
      + ", with the evidence behind every number in it (the result records, the source at its commit and how to "
      f"make the tables again), is archived on Zenodo: https://doi.org/{DOI}. "
      + ("" if VERSION == DOI_VERSION else f"This version ({VERSION}) is not deposited there. ")
      + f"To cite version {DOI_VERSION}: Clinton, R. (2026). Comparing radio-signal searches on Breakthrough Listen "
      f"data (Version {DOI_VERSION}). "
      f"Zenodo. https://doi.org/{DOI}")
    w("")
    w("## References")
    w("")
    w("- Lebofsky, M. et al. 2019, PASP 131, 124505: The Breakthrough Listen search for intelligent life: "
      "public data, formats, reduction and archiving.")
    w("- Margot, J.-L. et al. 2023, AJ 166, 206: A search for technosignatures around 11,680 stars with "
      "the Green Bank Telescope at 1.15-1.73 GHz. doi:10.3847/1538-3881/acfda4 (the ±6 Hz, ±0.05 Hz/s "
      "tolerances).")
    w("- Enriquez, J. E. et al. 2017, ApJ 849, 104: The Breakthrough Listen search for intelligent life: "
      "1.1-1.9 GHz observations of 692 nearby stars (turboSETI's method).")
    w("- Isaacson, H. et al. 2017, PASP 129, 054501: The Breakthrough Listen search for intelligent life: "
      "target selection of nearby stars and galaxies (the list step 12 chose from).")
    w("- turboSETI, version 2.3.2: https://github.com/UCBerkeleySETI/turbo_seti")
    w("- BLISS, commit 2b98afe: https://github.com/UCBerkeleySETI/bliss")
    w("")
    w("## Revisions")
    w("")
    for v, d, note in REVISIONS:
        w(f"- {v} ({d}): {note}")
    w("")
    w("## Records this version was written from")
    w("")
    for name, r in (("data/measurements/matched-bliss.json", b), ("data/measurements/step10.json", s10),
                    ("data/measurements/step12.json", s12)):
        if r is None:
            continue
        pv = r.get("provenance", {})
        w(f"- {name}: written {pv.get('created_utc', r.get('written_utc'))}, commit "
          f"{str(pv.get('git_commit', ''))[:7]}")
    for c in control:
        w(f"- bliss_control/block_{c['block']:03d}.json: finished {c['finished_utc']}")
    for name, r in (("data/analysis/operating_points.json", ops),
                    *((f"data/analysis/injection_{k}.json", v) for k, v in inj.items()),
                    ("data/analysis/bliss_only/trace_summary.json", trace),
                    ("data/analysis/bliss_only/detector_misses.json", det),
                    ("data/measurements/off_null.json", off_null),
                    ("data/analysis/negative_controls/tables.json", ctab),
                    ("data/analysis/negative_controls/summary.json", csum),
                    ("data/analysis/negative_controls/package_replay.json", creplay),
                    ("data/analysis/negative_controls/package_recheck.json", crecheck),
                    ("data/analysis/negative_controls/injection.json", cinj),
                    ("data/analysis/negative_controls/injection_checks.json", cleft),
                    ("data/analysis/negative_controls_c/tables.json", ttab),
                    ("data/analysis/negative_controls_c/summary.json", tsum),
                    ("data/analysis/negative_controls_c/injection.json", tinj),
                    ("data/analysis/negative_controls_c/verdict.json", tver),
                    ("data/analysis/negative_controls_c/package_replay.json", treplay),
                    ("data/analysis/negative_controls_c/checks_context.json", tctx),
                    ("data/analysis/independent_injection/tables.json", indep),
                    ("data/analysis/independent_injection/unsmeared/tables.json", indep_first),
                    ("data/analysis/independent_injection/second/tables.json", indep_second),
                    ("data/analysis/independent_injection/hip17147/tables.json", indep_third),
                    ("data/analysis/midlook/tables.json", mid),
                    ("data/analysis/midlook/turbo_tables.json", turbo_mid),
                    ("data/analysis/midlook/association_checks.json", assoc),
                    *((f"data/{rel}", pk[k]) for k, rel in PARKES)):
        if r:
            pv = r.get("provenance", {})
            w(f"- {name}: written {pv.get('created_utc')}, commit {str(pv.get('git_commit', ''))[:7]}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{OUT}: version {VERSION}, {len(L)} lines")


if __name__ == "__main__":
    sys.exit(main())
