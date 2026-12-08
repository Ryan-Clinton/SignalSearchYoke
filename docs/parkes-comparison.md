# Both pipelines through the same checks at Parkes: the protocol

Written on 7 December 2026 and committed before any spectra of the two
validation cadences are read. Any change after that is logged at the end
of this file, with its date and its reason. This is section 3 of
[next-work.md](next-work.md), points 3 to 6, by the protocol of
[end-to-end.md](end-to-end.md).

## The question

Does the method carry to a second telescope's sky and band? At Parkes,
on two cadences, are planted signals recovered and kept by this search and
by turboSETI, and how many false candidates does each leave, before and
after the same checks?

## What is fixed already

- **The development cadence:** HIP 27072, 15 November 2016. Everything
  below is tried on it first, and it is never part of the result.
- **The two validation cadences,** drawn from a committed list
  (`tools/parkes_selection.py`): HIP 23452 (MJD 57859.227) and HIP 1599
  (MJD 57936.837), each six looks of 239 blocks from 2,744 MHz up.
- **The compatibility gate,** passed on their layout: 0.348 of planted
  signals recovered at S/N 30, against 0.314 needed.

## What is run

1. **Each cadence searched whole** by the search as it is, into a store of
   shared by the two (`data/parkes_val/`, never the project's own). This gives the
   store of hits the checks read, and the false candidates of the real
   cadence, before and after the checks.
2. **The blocks:** from each cadence, by the class matched.py gives a block
   (crowded: more than 20 hits at the cut, six looks together), 32 crowded
   and 32 clean, drawn with seed 20261207 by class alone. Where a class has
   fewer than 32, all of it is taken and the other class fills the 64. The
   draw is written down with its blocks before any is run.
3. **The signals:** 110 a block, `matched.tones` with the seed
   [20261207, block], so the same places, drifts and strengths for both
   pipelines. Their strength is in noise units only: Parkes has no flux
   scale here.
4. **The pipelines:** this search and turboSETI 2.3.2, each whole, at the
   cuts of `tools/turbo_checks.py` (S/N 5 to 100), through
   `tools/end_to_end.py` under protocol 2 (the five points of
   end-to-end.md's "For a later comparison"). Nothing of the pipelines or
   of protocol 2 is changed for Parkes beyond adding the cadences.
5. **The checks:** version 6, in force since 27 November 2026, on every
   candidate of both pipelines, planted and false alike, on the common
   evidence as end-to-end.md describes.
6. **False candidates:** the 19 wrong choices of three ON looks on each
   block without its planted signals, as in end-to-end.md.

## How it is read, fixed now

As end-to-end.md, by cadence:

- **Kept:** planted signals found in all three ON looks, within the
  published tolerances, whose candidate the checks leave unexplained
  (strong or weak).
- **Left:** wrong-choice candidates the checks leave unexplained, a block.
- **Each pipeline's matched cut:** the lowest cut at which "left" is at
  most 0.1 a block, there and at every higher cut.
- **The measure:** this search's share kept less turboSETI's, each at its
  matched cut, paired by block, with a 95% interval over blocks resampled
  (4,000 draws, seed 20261207).
- **The reading:** if the interval's lower end is above 0, this search's
  lead survives the same checks in that cadence; if its upper end is below
  0, turboSETI keeps more; otherwise not shown either way. A pipeline with
  no matched cut in a cadence is that cadence's result for it.

Given beside it, deciding nothing: the exact 95% Poisson interval of
"left" a block at each matched cut, and its interval over blocks
resampled; with no candidate left in 64 blocks the Poisson interval reaches
0.058 a block.

## What is reported, whatever comes out

- Planted signals recovered and kept, by drift range and strength, at
  every cut, for both pipelines.
- False candidates of the real cadences (step 1) and of the wrong choices,
  before and after the checks, with intervals.
- Each matched cut, or that there is none.
- Computing time a block for each pipeline, on this PC, with what else was
  running.
- Every fault, deviation and failed run. A crash is fixed and logged here
  as a deviation; the run goes on.

## Limits known now

- Two cadences, both from 2017 and the same band. They say whether the
  method carries to Parkes there, not across its bands.
- The checks were built at Green Bank. Check 3 lists no band above
  2.5 GHz, and check 6 counts only Parkes files: the two cadences, which
  share one store.
- The planted signals are this project's own, as at Green Bank.
- The common evidence is this search's hits: equal treatment, not a
  detector-neutral one.

## Changes after this was fixed

### 7 December 2026, before the blocks were drawn (step 1 running, none of its results looked at)

What the text above left open, settled by the runner (`tools/parkes_comparison.py`):

- The block draw starts `default_rng(20261207)` afresh for each cadence and
  draws the crowded blocks first.
- Both cadences' blocks get their signals from the seed [20261207, block],
  as written above, so the same block number has the same signals in both.
- turboSETI's search time includes the diagnostic runs of
  `tools/turbo_diag.py` beyond the published pipeline, so it is an upper
  bound. "What else was running" is recorded as the number of the
  comparison's own lanes; anything else is noted here by hand.
- The real cadences' false candidates (step 1) are counted from their store,
  apart from the comparison's tables.

### 7 December 2026: step 1's first fault

The sweep of the validation cadences stopped at 14:31 UT, at block 159 of
HIP 23452's, when the archive's connection broke mid-read
(`ChunkedEncodingError`). It was run without waiting out outages. It was
started again at once with waiting on, resuming at the block it had not
finished; the Parkes runners now wait by default (b20b212). No block's
result was looked at.

### 7 December 2026: the blocks drawn

Drawn after step 1 had searched both cadences whole and before any block
was run (`tools/parkes_comparison.py draw`; its record
`data/parkes_val/analysis/parkes_comparison/draw.json`, SHA-256
`89f514f2341d5121...5fe121c038a6`). HIP 1599 has fewer than 32 crowded blocks, so
all of them are taken and clean ones fill the 64.

- **HIP23452** (43 crowded and 196 clean in all): 32 crowded, 2, 11, 23, 26, 44, 60, 66, 70, 77, 87, 91, 104, 127, 136, 138, 147, 151, 155, 161, 164, 172, 177, 194, 215, 224, 228, 229, 231, 233, 234, 236, 237; 32 clean, 9, 10, 12, 13, 20, 47, 49, 50, 54, 79, 81, 83, 100, 102, 112, 120, 131, 140, 154, 156, 160, 176, 185, 190, 191, 196, 199, 200, 209, 210, 219, 230.
- **HIP1599** (29 crowded and 210 clean in all): 29 crowded, 2, 19, 23, 44, 60, 66, 70, 87, 91, 95, 104, 106, 108, 121, 130, 138, 147, 151, 164, 172, 194, 215, 225, 233, 234, 235, 236, 237, 238; 35 clean, 0, 10, 11, 12, 13, 14, 15, 21, 22, 49, 51, 56, 57, 84, 88, 109, 112, 118, 128, 140, 146, 162, 168, 173, 184, 192, 195, 200, 201, 204, 209, 210, 220, 221, 232.

## Step 1's result: the real cadences (7 December 2026)

Both cadences searched whole, 239 blocks each (`tools/parkes_sweep.py val`;
store `data/parkes_val/`), then every candidate judged by checks version 6,
and counted (`tools/parkes_false.py`, `data/parkes_val/analysis/parkes_false.json`):

| | HIP 23452 | HIP 1599 |
|---|---|---|
| Crowded blocks (more than 20 hits) | 43 | 29 |
| Events the cadence test calls interference (at S/N 30 or more) | 3,666 (2,285) | 1,317 (324) |
| Candidates at S/N 10 (at S/N 30) | 2 (0) | 0 (0) |
| What the checks call them | likely interference, both | - |
| Left unexplained, a block, with its exact 95% interval | 0 (0 to 0.015) | 0 (0 to 0.015) |

No candidate of either real cadence is left unexplained at S/N 10 or 30.

## The result (8 December 2026)

Both pipelines ran on the 128 drawn blocks in four lanes, from 17:53 UT on
7 December to 03:18 UT on 8 December, with no fault, crash or rerun.
Readings: `tools/parkes_comparison.py tables`, record
`data/parkes_val/analysis/parkes_comparison/tables.json`, built from
`4d39aa0` with no uncommitted changes. Each cadence had 7,040 planted
signals (110 in each of 64 blocks).

| | HIP 23452 | HIP 1599 |
|---|---|---|
| This search's matched cut (95% interval over blocks) | 12 (7 to 20) | 6 (6 to 6) |
| turboSETI's matched cut | 5, the lowest tried (5 to 5) | 5, the lowest tried (5 to 5) |
| Kept by this search at its cut | 3,488 (0.495) | 4,065 (0.577) |
| Kept by turboSETI at its cut | 1,342 (0.191) | 1,304 (0.185) |
| **Paired difference, 95% interval over blocks** | **+0.305 (0.290 to 0.319)** | **+0.392 (0.356 to 0.423)** |
| **Reading** | **this search's lead survives the same checks** | **this search's lead survives the same checks** |
| Left a block at the matched cut, this search: count, exact Poisson 95%, resampled | 4 in 64; 0.0625 (0.017 to 0.16); 0.016 to 0.125 | 2 in 64; 0.031 (0.004 to 0.113); 0 to 0.078 |
| Left a block at the matched cut, turboSETI | 0 in 64; 0 (0 to 0.058) | 0 in 64; 0 (0 to 0.058) |

In both cadences, at each pipeline's own matched cut, this search keeps
more planted signals than turboSETI. Green Bank's deciding draw gave
+0.285 (0.230 to 0.335) in the 2017 session.

**Kept at the matched cut, by drift (Hz/s), this search / turboSETI:**

| Drift | HIP 23452 | HIP 1599 |
|---|---|---|
| 0 to 0.15 | 831 / 575 | 911 / 549 |
| 0.15 to 0.5 | 886 / 489 | 1,024 / 481 |
| 0.5 to 1 | 801 / 247 | 965 / 241 |
| 1 to 2 | 635 / 30 | 787 / 32 |
| 2 to 4 | 335 / 1 | 378 / 1 |

Each drift range has 1,408 signals. Most of the lead is at drifts above
0.5 Hz/s, where turboSETI keeps almost nothing. Recovery by strength at
every cut is in the record.

**Found but not kept.** At the matched cut, the checks call some planted
signals interference. For this search: 870 of the 4,358 found in HIP 23452
(869 "likely interference") and 1,225 of the 5,290 in HIP 1599. For
turboSETI: 307 of 1,649 and 375 of 1,679.

**Wrong-choice candidates before the checks, at the matched cut:** this
search 78 (HIP 23452) and 273 (HIP 1599); turboSETI 66 and 16. After the
checks, the "left" rows above.

**turboSETI's members with no twin.** Protocol 2 judges a turboSETI
candidate with its own hits where this search has no twin. Many planted
candidates rely on this: 866 of 2,333 in HIP 23452 and 883 of 2,472 in
HIP 1599. Of those, 646 and 657 have no twin at all. Judged without
those hits, turboSETI keeps 989 rather than 1,342 at cut 5 in HIP 23452,
and 985 rather than 1,304 in HIP 1599. The reading above uses the
larger count, the one more favourable to turboSETI.

**Time a block, on this PC, with one to four of the comparison's lanes
beside it.** Mean (median) seconds:

| | HIP 23452 | HIP 1599 |
|---|---|---|
| This search: search | 186 (150) | 154 (145) |
| This search: candidates and checks | 446 (439) | 479 (443) |
| turboSETI: search (with its diagnostic runs, an upper bound) | 345 (331) | 336 (325) |
| turboSETI: candidates and checks | 16.5 (12) | 15.4 (14.5) |
| Whole block, both pipelines | 1,001 (931) | 992 (930) |

**What it says, within its limits above.** The method carries to Parkes
in these two 2017 cadences at 2.7 to 3.4 GHz. At false-candidate rates
matched by the same checks, this search keeps 0.31 and 0.39 more of the
planted signals than turboSETI, chiefly at higher drifts. Nothing of either
real cadence is left unexplained (step 1).
