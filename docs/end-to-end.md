# Both pipelines through the same checks: the protocol

Fixed on 27 November 2026, and committed before any block is run. Any
change after that is logged at the end of this file.

## The question

The report compares two whole pipelines up to their candidates: this
search's cadence test and turboSETI's event stage. Only this search's
candidates then go through the ten checks. Does this search's lead in
recovery survive when both pipelines' candidates go through the same
checks, and the two are compared where each leaves the same rate of false
candidates unexplained?

## What is run

- **The blocks:** 16 blocks of the 2017 session's matched run and 16 of
  the 2016 session's, 8 crowded and 8 clean in each, drawn with seed
  20261127 by class alone. The draw leaves out the 16 blocks of
  `tools/turbo_checks.py blocks` (seed 12), which have already been
  looked at.
- **The signals:** each block's own 110 from the matched run, with the
  same seed, so the same places, drifts and strengths.
- **The pipelines:** this search and turboSETI 2.3.2, each whole and as
  published. The cuts are the grid of `tools/turbo_checks.py` (S/N 5 to
  100).
- **The checks:** version 6 (`vetting.py`), the version in force, on every
  candidate of both pipelines, planted and false alike. A turboSETI
  candidate goes to the checks with the frequency and drift turboSETI
  reports. Its six looks are measured along that track by the code that
  measures this search's candidates (`onoff`, `check.py`), with the same
  store of the session's hits behind the checks that need them. So the
  checks, and everything they read, are the same for both pipelines; only
  the candidate differs.
- **False candidates:** the 19 wrong choices of three ON looks on each
  block without its planted signals, distinct candidates joined by shared
  hits as `matched.py` counts them. Each is put through the checks.

## How it is read, fixed now

For each pipeline, session and cut:

- **Kept:** planted signals found in all three ON looks, within the
  published tolerances, whose candidate the checks leave unexplained
  (strong or weak).
- **Left:** wrong-choice candidates the checks leave unexplained, a block.

Each pipeline's matched cut, by session: the lowest cut at which "left"
is at most 0.1 a block, there and at every higher cut (step 4's rule,
`matched_tables._matched_cut`). The measure is this search's share kept
less turboSETI's, each at its matched cut, paired by block, with a 95%
interval over blocks resampled (4,000 draws, seed 20261127).

- If the interval's lower end is above 0 in a session, **this search's
  lead survives the same checks** in that session.
- If its upper end is below 0, **turboSETI keeps more** in that session.
- Otherwise it is **not shown either way** in that session.

The two sessions are reported apart, not pooled. Whatever the result, the
report gives each pipeline's kept and left at every cut, by drift range,
and what the checks called the planted candidates they did not keep.

If a pipeline has no matched cut in a session (its "left" never reaches
0.1 a block), that is the result for that session, and it is stated.

## Limits known now

- 16 blocks a session, so the rates are rough. One unexplained candidate
  in 16 blocks is 0.06 a block.
- The checks are this project's own. "The same checks" means equal
  treatment, not neutral judges: they were built around this search's
  candidates, and a turboSETI candidate is measured again by this search's
  code before they see it.
- The wrong-choice rate stands in for real cadences, as in the report.
- Two sessions from one telescope.

## Changes after this was fixed

### 30 November 2026: the first run's faults, and a second draw

**The first run.** All 32 blocks were run on 29 and 30 November at commit
`5fb6813`, clean. Its tables read **turboSETI keeps more** in both
sessions: a paired difference of -0.165 (-0.184 to -0.144) in the 2017
session and -0.120 (-0.157 to -0.072) in the 2016 one. The records, the
tables and the draw are kept unchanged in
`data/analysis/end_to_end/first_run/` with `SHA256SUMS.txt` (tables.json
`cc430bf9...90a416`).

**Why it supports no conclusion.** Of the planted candidates found at S/N
10 and not kept, look-alikes in the cadence (check 7) was cited, alone or
with others, against 1,067 of this search's in the 2017 session and 823 in
the 2016 one, and against 3 and 0 of turboSETI's. Looking for the reason
showed that the tool was not doing what this protocol says, in four ways.
How much of the difference each one made was not measured:

1. **A verdict was reused at every cut.** It was remembered without the
   cut, but check 7 counts the hits at the cut. So a candidate first
   met at S/N 5 was judged with the hits from S/N 5 up, against the session's occupancy,
   which counts them from the search's cut (S/N 10): many look-alikes,
   a small chance, "indicated".
2. **A verdict was reused across blocks.** One cache served every block a
   worker ran, under the pipeline, the ON looks and the member hits'
   indices, and those indices recur from block to block. Later blocks were
   given verdicts made for other candidates in earlier blocks.
3. **The checks did not read the same hits for both pipelines.** A
   turboSETI candidate was measured and checked against turboSETI's own
   hits in the six looks, which are far fewer than this search's, so it met
   fewer look-alikes and less OFF evidence. This protocol says the checks,
   and everything they read, are the same for both.
4. **A candidate's own hits are left out by index**, into the hit list it
   was found in. Moving a candidate onto another hit list must find them
   again by what they are.

All four were found after the result was seen. In this run they told
against this search's candidates; that says nothing about which way the
corrected comparison comes out, and it is reported whichever way it does.

**The fix: what the checks read, as this protocol already says.** Every
candidate, of either pipeline and at every cut, is measured
(`onoff.measure_event`) and checked against one evidence: this search's
hits in the six looks at the search's own cut, S/N 10, with those from 5
to 10 as shadow hits, which is how the session's store holds them and how
the occupancy behind check 7 counts them. The candidate's own hits, as its
pipeline wrote them, take the place of their twins in that evidence, found
by look, frequency (a channel and a half) and drift (one step), not by
index. A verdict depends only on the block, the cadence (planted or not),
the ON looks and the candidate's hits, and is remembered under all of
them, for one block. So a candidate's verdict no longer depends on the cut
it is counted at; only which candidates each pipeline has at that cut
does. Tested on synthetic cadences (`tests/test_end_to_end.py`): the same
physical candidate given through either pipeline's adapter, with every
index different, gets the same checks; the order of the cuts changes
nothing; no verdict carries to another block; other planted signals, which
lie in the ON looks only, are not look-alikes (check 7 counts OFF looks).

**Nothing else changes:** the signals, the tolerances, the cuts, the
matched-cut rule (at most 0.1 left a block, there and at every higher
cut), the measure, the 4,000 resamplings with seed 20261127 and the three
readings.

**Two draws.** Draw 1, the 32 blocks above, is now the draw the fix was
developed on. It is run again with the fix and reported, but it has been
seen, so it does not decide. **Draw 2 decides**: 16 blocks of each
session drawn the same way with seed 20261130, leaving out
`tools/turbo_checks.py`'s 16 and draw 1's:

- 2017 session (KIC8462852): 6, 51, 70, 98, 129, 144, 203, 209 crowded;
  162, 168, 173, 225, 265, 274, 280, 289 clean.
- 2016 session (HIP17147): 3, 63, 98, 140, 142, 161, 192, 202 crowded;
  82, 123, 157, 190, 191, 237, 277, 301 clean.

The reading of draw 2, by session, is the result. Records:
`data/analysis/end_to_end/draw1/` and `draw2/`; each block's record names
the evidence it was made on and is refused without it.

**A further limit.** The common evidence is this search's hits. That is
equal treatment, not a detector-neutral one: a turboSETI candidate is
judged by checks built around this search, against what this search found
in the looks.

## The result (30 November 2026)

64 blocks at commit `d0e193e`, clean; tables in `draw1/tables.json` and
`draw2/tables.json` of `data/analysis/end_to_end/`. Draw 2 decides.
Each session has 16 blocks and 1,760 planted signals. "Kept" is at the
pipeline's matched cut.

| | Draw 2, 2017 | Draw 2, 2016 | Draw 1, 2017 | Draw 1, 2016 |
|---|---|---|---|---|
| This search's matched cut | 12 | none | 20 | 30 |
| turboSETI's matched cut | 5 | 5 | 5 | 5 |
| This search kept (of found) | 838 (1,057) | - | 659 (830) | 524 (599) |
| turboSETI kept (of found) | 336 (411) | 334 (357) | 339 (421) | 391 (416) |
| Paired difference | 0.285 (0.230 to 0.335) | - | 0.182 (0.153 to 0.208) | 0.076 (0.051 to 0.101) |
| Reading | this search's lead survives | no matched cut for this search | (seen before) | (seen before) |

- **2017 session:** this search's lead survives the same checks.
- **2016 session:** this search has no matched cut. It leaves 0.125 false
  candidates a block at S/N 50 and at 100 (interval 0 to 0.31), over the
  0.1 allowed. That is two candidates in 16 blocks, but the rule was fixed
  beforehand. So the lead is not shown to survive in this session.
- Draw 1, in which both sessions read "survives", was seen before the fix
  and does not decide. In it this search's 2016 rate at S/N 30 and over
  was 0. The two draws differ there, which is how rough 16 blocks are.
- At every cut this search leaves at least as many false candidates as
  turboSETI in every session and draw; turboSETI's rate is at most 0.0625
  a block. At S/N 100 turboSETI keeps none of the planted signals.

## What the result depends on (1 December 2026)

Draw 2's 32 blocks were run again at `e2dc8df`, clean, with bookkeeping
added (`tools/end_to_end_checks.py`; records in
`data/analysis/end_to_end/checks/draw2/`, totals in
`checks/draw2_totals.json`). Every block gave its kept signals, left counts
and wrong-choice candidates again. No reading, rule, record or threshold
changes. `tools/end_to_end.py` is not changed, because the frozen records
were made by it. Blocks 63 and 202 were first run while the repository moved
to another commit; those two records are in `checks/draw2_before_commit/`,
and the ones counted, run again, hold the same results.

| | 2017 session | 2016 session |
|---|---|---|
| Blocks with a look whose search was cut short | 51, 129 | 63, 202 |
| Wrong-choice candidates with hits of their own in the store | 642 | 2,677 |
| Verdicts, and blocks' left counts, changed by leaving those out | 0, 0 | 0, 0 |
| turboSETI's planted member hits with no twin | 276 of 856 | 228 of 754 |
| turboSETI's wrong-choice member hits with no twin (several) | 226 of 394 (0) | 232 of 303 (1) |
| This search's member hits with no twin, or several | 0, 0 | 0, 0 |
| Planted signals of this search decided by which match is first, at most | 1 (block 274) | 3 at S/N 5, 2 at 6 and 7, 1 from 8 (blocks 157, 190, 237) |
| The same, of turboSETI | 0 | 0 |

- **Completeness** is not carried into the verdicts. It can only turn
  "unexplained, strong" into "unexplained, weak", so in those blocks the
  strong or weak of a verdict may be wrong. Both count as unexplained, so no
  count changes.
- **Own hits.** Planted candidates are not in the store, so only wrong
  choices have any.
- **Twins.** A turboSETI hit without a twin in this search's hits goes into
  the common evidence as it is. Whether that changes its verdict was not
  measured. It is a limit of "the same evidence".
- **What the diagnostic's records hold.** Each rerun compared its signals,
  left counts and wrong-choice counts with the kept record's as it ran, and
  recorded whether they matched. Only the left counts are in the diagnostic's
  record to compare again. The report refuses a record that does not say it
  matched, or that was not made by committed code.
- **Match order.** At the 2017 session's matched cuts it decides at most 1
  of the 838 signals this search keeps. The 2016 reading rests on the left
  counts, which it does not enter.
- **What a verdict depends on.** The change of 30 November says a verdict no
  longer depends on the cut it is counted at. More exactly, it depends on
  the candidate's member hits. A cut above some of its looks' hits gives a
  candidate with fewer of them, which is judged as that candidate and may
  be called strong or weak differently.
- **The candidates behind the missing 2016 matched cut** are this search's,
  one in block 63 (1212.252815 MHz, -0.2312 Hz/s, S/N 174.8) and one in
  block 202 (1624.997781 MHz, -0.0210 Hz/s, S/N 130.4). A third, in block
  192 (1595.883351 MHz, -0.2417 Hz/s, S/N 44.1), is left up to S/N 30 only.
  All three are "unexplained, weak": what the checks find against them
  (recurrence, look-alikes, frequency relations) they call a possible
  coincidence. They are examples. No rule was changed for them, and a change
  to the checks would have to be tested on other blocks.

**A matched cut is a point estimate against a common target,** not evidence
that the two pipelines' underlying rates are equal. The interval over blocks
drawn again is 0 to 0 where none is left. As a supplement that decides
nothing, the exact two-sided 95% Poisson intervals a block at draw 2's
matched cuts are:

| | Left in 16 blocks | Interval a block |
|---|---|---|
| 2017, this search at S/N 12 | 1 | 0.002 to 0.35 |
| 2017, turboSETI at S/N 5 | 0 | 0 to 0.23 |
| 2016, turboSETI at S/N 5 | 1 | 0.002 to 0.35 |

None shows a rate below 0.1 with 95% confidence. They assume independent
candidates and one rate for every block. Candidates bunch in crowded blocks,
so the true uncertainty is larger, and a cut chosen on the same counts tends
to look low.

## For a later comparison

Not done here. The frozen code, records and readings stay as they are. A
later comparison, on blocks not used here, is to:

- measure what turboSETI's hits without a twin do to its verdicts;
- carry each look's completeness into the common evidence;
- leave a candidate's own hits out of the store's evidence;
- match planted signals to candidates by a rule that does not depend on the
  candidates' order;
- keep each rerun's own counts in its diagnostic record, so that a match with
  the kept record can be checked again later.

*7 December 2026 (201ae44): all five are built as protocol 2
(`--protocol 2` on `tools/end_to_end.py` and `tools/end_to_end_checks.py`),
beside protocol 1, which stays the default and which draws 1 and 2 ran by.
Protocol 2's records go to folders of their own and carry `"protocol": 2`;
each protocol's record checks refuse the other's. Building the second point
showed that under protocol 1 check 1 took every look as complete: the looks
it was given carry no completeness, and a missing value is read as complete.
Protocol 2 gives each look the completeness its search recorded. It has
been tested on synthetic cadences only (`tests/test_end_to_end_later.py`).*
