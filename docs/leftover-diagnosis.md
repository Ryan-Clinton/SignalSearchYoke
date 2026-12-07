# The candidates the checks leave unexplained, looked at again

7 December 2026. This is step 1 of section 2 of [next-work.md](next-work.md): before any new check, is there
anything about the candidates the checks leave unexplained that the ten checks do not use? Made by
`tools/leftover_diagnosis.py` from hits already searched (record: `data/analysis/leftover_diagnosis.json`).
Nothing was read from the archive. No verdict, check or threshold is changed, and nothing here is a result
about real signals.

## The thirteen

- Control B: the nine at S/N 10 and over that version 6 of the checks leaves unexplained.
- Control C: the one at S/N 30 and over that version 6 leaves unexplained.
- The 2016 session's draw 2: the three at S/N 30 and over left unexplained. Each comes from a wrong choice of
  ON looks.

| Where | Block | MHz | Hz/s | S/N | ON looks the search found it in | Track S/N in the ON looks | Data sanity | Hits within 50 kHz, any drift, brightest |
|---|---|---|---|---|---|---|---|---|
| Control B, AGBT16A_999_224 | 187 | 1574.651884 | -0.2653 | 17.2 | 1 (look 4) | 9.6, 5.1, 12.2 | not sound | 129 to 182 a look, up to S/N 355 |
| Control B, AGBT16A_999_224 | 187 | 1574.104889 | -0.2551 | 14.0 | 1 (look 4) | 14.2, 5.4, 12.3 | not sound | 128 to 182 a look, up to S/N 464 |
| Control B, AGBT16A_999_224 | 187 | 1574.557892 | -0.2653 | 13.4 | 1 (look 4) | 7.2, 5.6, 13.4 | not sound | 77 to 127 a look, up to S/N 294 |
| Control B, AGBT16A_999_224 | 187 | 1574.652884 | -0.2653 | 11.7 | 1 (look 4) | 13.3, 5.3, 12.1 | not sound | 126 to 183 a look, up to S/N 355 |
| Control B, AGBT16B_999_102 | 60 | 1200.838024 | -0.7449 | 10.9 | 1 (look 4) | 5.4, 5.4, 7.8 | not sound | 68 to 98 a look, up to S/N 46 |
| Control B, AGBT16B_999_102 | 202 | 1618.460217 | -0.0204 | 10.8 | 1 (look 4) | 6.4, 18.8, 9.9 | sound | 43 to 279 a look, up to S/N 49 |
| Control B, AGBT16B_999_102 | 205 | 1625.651300 | -0.1122 | 11.0 | 1 (look 0) | 12.5, 5.5, 6.1 | not sound | 118 to 328 a look, up to S/N 263 |
| Control B, AGBT16A_999_244 | 177 | 1542.946561 | -0.0204 | 26.1 | 1 (look 2) | 15.0, 27.7, 5.1 | not sound | 2 to 220 a look, all at its drift |
| Control B, AGBT16B_999_61 | 137 | 2200.942247 | +0.0204 | 11.7 | 1 (look 4) | 8.1, 8.2, 12.5 | sound | 53 to 66 a look, 38 to 55 at its drift in every look, ON and OFF |
| Control C, AGBT16A_999_248 | 192 | 1587.696054 | -0.2245 | 54.0 | 1 (look 0) | 57.0, 12.8, 5.5 | not sound | 3 to 12 a look, up to S/N 54 |
| 2016 draw 2, ON (0, 1, 2) | 63 | 1212.252815 | -0.2312 | 174.8 | 1 | see its record | sound | 23 to 60 a look, up to S/N 175 |
| 2016 draw 2, ON (3, 4, 5) | 192 | 1595.883351 | -0.2417 | 44.1 | 2 | see its record | sound | 10 to 18 a look, up to S/N 1,286 |
| 2016 draw 2, ON (3, 4, 5) | 202 | 1624.997781 | -0.0210 | 130.4 | 1 | see its record | sound | 46 to 130 a look, up to S/N 35,379 |

The same place in the store's other sessions, within 50 kHz: block 177's appears in 2 of 3 other sessions, with
1,588 hits at its drift. Block 187's four appear in 2 of 3, with 89 to 113 hits at their drift. Block 137's
appears in none. The 2016 three appear in none of the 2 other sessions of the project's store.

## What the checks do not use

1. **How many ON looks the search itself found it in.** Twelve of the thirteen were found by the search in one ON
   look. The cadence test kept them because the track, measured along the seed's drift, reached S/N 5 or more in
   the other ON looks. In eight of the ten from the controls the weakest of those is between 5.1 and 5.6, just
   over the cadence test's floor (`onoff.ON_MIN`). Control B's AGBT16A_999_224 block 187 alone gives four of them.
2. **Strong emission near it at other drifts.** Check 9 (crowding) and check 7 (look-alikes) count hits at the
   candidate's drift. Within 50 kHz the looks around most of these hold dozens to hundreds of hits at other
   drifts, some far brighter than the candidate (S/N 355 to 35,379). The 2016 block 202 candidate sits beside
   Iridium-band emission that is bright in every look.
3. **Data sanity is not sound** for eight of the ten from the controls. In each case its evidence says not every
   look was complete (a look reached the hit cap, as for nearly all of control B's candidates at 30; see
   [audits.md](audits.md)). For some, a large share of the stamp's channels is flagged too: 0.875 for block
   187's first, 0.75 for block 177's. It is recorded, but the verdict does not weigh it.

## The price of the first lead, measured

The planted signals of controls B and C (`docs/control-injection.md`) record, for each signal at each cut, in how
many ON looks the search hit it at or over the cut (`hit_looks`). Of those the checks kept:

| Control, checks | S/N 30: kept, hit in one ON look | S/N 10: kept, hit in one ON look |
|---|---|---|
| B, in force | 27 of 533 (5.1%) | 34 of 1,021 (3.3%) |
| C, in force | 30 of 512 (5.9%) | 21 of 965 (2.2%) |
| C, version 6 | 57 of 883 (6.5%) | 39 of 1,649 (2.4%) |

A leftover's "found" counts member hits at any S/N, so it found in one look has at most one at the cut too. A
rule asking for the search's hit in two ON looks at the cut would therefore remove twelve of the thirteen, and
cost 2 to 6.5% of the planted signals the checks keep. By block class, at S/N 30 under version 6 in control C,
it is 34 of 554 in complete blocks and 23 of 329 in capped ones.

This rule was found by looking at the thirteen, so these numbers do not test it. Adopting it would be a new
version of the checks, judged on cadences not read before (a control D by control B's selection rule), as step
4 of the plan says.

## The price of the second lead, measured

The brightest hit at another drift (more than 0.0306 Hz/s from its own) within 50 kHz, in any of the block's six
looks. For the thirteen: 355, 464, 294, 355, 46, 49, 263, 32, 13, 14, 123, 622 and 35,379. For the planted
signals the checks kept at S/N 10, in the unplanted block (from each control's store; a planted signal's place
from the planting record):

| | Kept | Beside S/N 20+ | 50+ | 100+ | 1,000+ |
|---|---|---|---|---|---|
| The thirteen leftovers | 13 | 11 | 8 | 8 | 1 |
| Control B, in force | 1,021 | 74 (7.2%) | 32 (3.1%) | 17 (1.7%) | 2 |
| Control C, version 6 | 1,649 | 265 (16.1%) | 132 (8.0%) | 65 (3.9%) | 5 |

At S/N 100, 8 of the 13 against 1.7 to 3.9% of the planted signals kept. Every one of those 8 is also one of the
twelve the first lead removes, so the second adds nothing over the first on these candidates. It might on others.
The same caution holds: found by looking at the thirteen, so a test only on cadences not read before.

## The comb, measured (step 2)

`tools/comb_measure.py` (record: `data/analysis/comb_measure.json`; test: `tests/test_comb_measure.py`). In each
look: the hits at the candidate's drift within 0.5 MHz, and the largest set evenly spaced through the candidate
(consecutive steps, each within one channel, spacings from 3 channels to 0.5 MHz). Its chance rate comes from
200 draws with the look's other hits moved at random in the window. Over a whole candidate, the best of six
looks is set against the best of six in each draw, so choosing the look is paid for.

**The known case is found, untuned.** HIP 194's block 42 (control B, AGBT16B_999_61) holds 110 candidates now,
86 of them at S/N 30 and over. For those 86, the median set is 11.5 lines (up to 37) at a median spacing of
500 Hz. Their median chance share is 0.0, and 79 are at or under 0.01. Under chance the median set is 4. The
spacings found are 100, 200, 500 and 1,000 Hz. Every look of that block reached the hit cap, so the comb is
measured on cut-off hits.

**Of the thirteen, one sits on a comb:** control B's AGBT16B_999_61 block 137, at 2,200.942247 MHz. It has 13
lines 500 Hz apart in look 4 (chance share 0.0, median under chance 2), and shorter combs in looks 2, 3 and 5.
The others have sets of 1 to 3, within chance (a set of 2 is one other hit and says nothing about spacing). Block
137 is also one of the twelve the first lead removes. So on these candidates the comb names a cause for one
and removes nothing new.

## What follows, and what does not

None of this is a check. A check built from these thirteen would be tuned on the candidates it is meant to
remove, and would prove nothing. Each is a lead whose price must be measured first, as step 3 of the plan says. Both are measured above.

Spacings between hits at the candidate's drift are kept in the record as they are. Whether they repeat more
often than chance is step 2's measurement, with a chance rate. They are not judged here.
