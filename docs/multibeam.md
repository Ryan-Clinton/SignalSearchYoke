# The one-beam test for Parkes' 13-beam recordings: telling a target's signal from radio frequency interference

Made and corrected 19 December 2026 (`tools/multibeam.py`). A test for
recordings with no OFF look, which is most of Parkes' Galactic plane survey and
so most of the recordings in [gaia-census.md](gaia-census.md). It is kept apart
from the ON-OFF cadence search, whose rules it does not change. **No star's
recording has been searched with it yet.**

    python tools/multibeam.py "G10.97-3.64" 58268_45175 --blocks 11 22 33
    python tools/multibeam.py --days 12 --part 1/4      a fixed random draw, a scan a day

## The rule

All 13 beams record at once. Each is searched by this project's own search
(`searching.py`, hits at SNR 10, weak hits kept from 5), over the same 3.5 MHz
block of channels.

1. **A block is inconclusive, and nothing in it passes,** unless all 13 beams
   are there, in their places, started within half a second of each other with
   the same channels and spectra, hold them to within one spectrum, have live
   data, and were searched to the end. The search stops listing at 2,000 hits a
   beam; a beam that reaches that has not been searched to the end. The same
   holds for the planted signals' search.
2. **Every hit's own line**, its start and its drift, is measured in the spectra
   of the other 12 beams, whether or not the search listed anything there. Its
   strength in its own beam is measured the same way.
3. The hit is in **one beam** when no other beam shows more along that line than
   noise (5) and what could leak in. It is `unknown` when a beam can't be
   measured there, and `shared` otherwise.
4. What could leak in is the receiver's
   [published coma lobe](https://www.parkes.atnf.csiro.au/research/multibeam/instrument/description.html)
   (-17 dB for the inner ring of beams, -14 dB for the outer), for a source as
   far out as its beam's half-power edge, scaled by the published noise of the
   two beams (29, 30 and 36 Jy): 4% of its strength in an inner beam, 8% in an
   outer one, before that scaling. The page names no such lobe for the centre
   beam, which is given the inner ring's.
5. Passes that drift and passes that do not are counted apart, and so are those
   that another beam's hit on a *different* line meets at the start or the end.

The idea is multibeam coincidence matching, worked out for FAST
([Luan et al. 2023](https://arxiv.org/abs/2301.10890)). Their rule accepts a
signal in up to four touching beams, and is not used here, because Parkes' beams
do not touch: they lie 29 arcminutes apart and are 14 wide.

## What it was worth

A random draw of 12 days, fixed before any was read (seed 20261219), one scan a
day, none of a field the ranked stars are in: the first scan of the day, in a
random order, whose beams recorded together. Three scans were passed over, all
on one day, because a beam had stopped early. Three blocks of each, at the same
places in the upper half of the band.

| | |
|---|---|
| Blocks read | 36 |
| Inconclusive: a beam reached 2,000 hits | 8, in 5 scans (two blocks in all 13 beams, the rest in one to three) |
| Conclusive | 28, in 11 scans of 11 days; 98 MHz added up |
| Real hits at SNR 10 or more, all beams | 5,048, at 622 frequencies |
| In one beam and drifting | **23, all in beam 7 of one scan** |
| In one beam and level | 2 (SNR 10.1 and 10.2) |
| In one beam, but met by another line | 1 |
| Unknown | 0 |

**A drift does not rule out one receiver's own electronics.** The 23 are in both
conclusive blocks of G257.02+0.20 on 8 August 2018 (scan 58338_04733). Six, in
one block, lie whole kilohertz apart, to within 21 Hz, from 1472.133 to
1474.879 MHz, and drift together at 0.57 to 0.66 Hz/s: one unsteady clock and
its multiples. The other 17 wander by up to 4 Hz/s either way, seven of them
within 400 Hz. In the scan's third block beam 7, alone, reached 2,000 hits. No
transmitter on the sky is needed, and the rule by itself would have let all 23
through.

**How often that happens** has to be counted by scan, for the passes of one
scan are not independent: 1 of 11 conclusive scans had drifting passes, so up to
36% of scans could at 95% confidence. The other 26 blocks had none.

Planted signals, drifting by up to 2 Hz/s, each at a random place within half
power of a random beam, and in all 13 beams as strongly as each would show it:

| Planted strength in its own beam | 12 | 15 | 20 | 30 | 100 | 1,000 | all |
|---|---|---|---|---|---|---|---|
| Planted | 700 | 700 | 700 | 700 | 700 | 700 | 4,200 |
| Found by the search | 587 | 696 | 700 | 700 | 700 | 700 | 4,083 |
| Found and in one beam | 580 | 688 | 696 | 690 | 695 | 676 | 4,025 |
| ...and met by no other line | 544 | 647 | 662 | 649 | 606 | 446 | 3,554 |

So the rule keeps 99% of what the search finds, 96% of all. "Met by another line"
is a label and never a rejection: at strength 1,000 a third of true signals have
it.

## Figures withdrawn

An earlier version of this page gave 1,155 real hits of which 4 passed, and
1,249 of 1,350 planted signals kept. They are withdrawn:

- One of the two scans had a beam that held 4 spectra of 20, and every beam had
  been cut to match, so most of that scan went unread.
- A beam that had reached the search's limit still counted as showing nothing.
  Two crowded blocks, with all 13 beams at the limit, gave 605 and 109 passes
  that meant nothing.
- The other beams' listed hits were compared, not their spectra, at the start or
  the end only, against an assumed leak of 2%. The published lobe is 4% for the
  outer beams.
- Signals were planted in one beam only, so the leak was never tested.

## What it does not settle

- **Three places in the upper half of the band** (near 1397, 1435 and 1474 MHz) are
  what was measured. The lower half was not.
- The other beams' sidelobes are taken from the published coma lobe. In the
  planting each is a random strength up to that, which is an assumption. The
  beam models measured for each feed (Kalberla and others) have not been used,
  and no strong real source has been followed from beam to beam.
- A source between beams, beyond half power of all of them, is not counted as in
  a beam.
- About a fifth of blocks are too crowded to say anything.

## The check on the beam itself

Written down on 19 December 2026 before any of the scans it is to be measured on
was read. It names what ties a one-beam pass to two or more others of the same
beam in the same block:

| Tie | When |
|---|---|
| drift alike | both drift, more than 500 Hz apart, at rates within 0.1 Hz/s of each other in proportion to their frequency, either way, so mirrored tracks count |
| whole kilohertz apart | more than 500 Hz apart, by a whole number of kilohertz to within 25 Hz |
| one wandering line | within 500 Hz, on different lines |

and it marks a beam **in trouble** for the whole scan when, in any block of it,
that beam reached 2,000 hits while nine or more of the 13 did not.

The kinds of tie are those that settled BLC1
([Sheikh et al. 2021](https://arxiv.org/abs/2111.06350)): lines of like drift in
proportion to frequency, mirrored ones, and spacings that are multiples of
clocks used in electronics. They judged likeness by eye, on one beam with OFF
looks, so the limits above are this project's own, made from the one bad scan.
Not used: harmonics, the change of drift during the recording, and intermodulation.

**What is done with them.** A tied pass, or one in a beam in trouble, is held
back and counted. It is not called interference: a transmitter could send
several even lines. What would show a receiver at fault is the same family in
the same beam while it points at other places, on other days, and that is looked
for across all the scans afterwards. The scan is not thrown away: the other
beams' passes stand, in blocks where all 13 beams could be measured. A block
where any beam can't be measured stays inconclusive, so this is never a test of
12 beams.

## The scans it is to be measured on

[multibeam-validation.json](multibeam-validation.json): 62 scans on 34 of the 35 days
that none of the rules was made from, 30 in the upper half of the band and 32 in
the lower, the scans drawn at random and fixed by the files' addresses, sizes and server tags. **The blocks were not drawn:** they are 11, 22 and 33 of every scan,
so six places in frequency in all, and the result speaks for those and not for the whole band.
(The archive gives no checksums.) One scan a half a day is all that can be
separate: the survey has 43 to 45 days in each half, so a sample of 100 scans
from 100 days does not exist. More scans of the same days can be added, but count
for less.

In each block 140 signals are planted: plain, level, curved, sent half the time,
at the beam's half-power edge, five evenly spaced from one source, and on top of
real interference; half of them weak (30) and half strong (300). These are of
constant power: the strength is what a signal would have standing still, so a
fast one is spread thinner and is harder to find.

What will be reported, whatever it is: passes that drift and passes that do not,
tied and not, by scan and by day; blocks that could not be used; and for each
kind of planted signal how many are found, kept and tied. **The test is fit to
use on a star if no more than 2 scans have a drifting pass that is neither tied
nor in a beam in trouble, and 90% or more of the plain, level and curved signals
that are found at 300 are kept and untied.** Two or fewer in 62 means under 10% of scans
at 95% confidence, if all can be used. Every such pass is also looked at.

    python tools/multibeam.py --quick --sample docs/multibeam-validation.json --part 1/4

`--quick` runs the same search compiled ([packages](environments/quick-windows.txt)),
switched to part way through: a crowded band had taken over an hour a block. The rules did not change.
`tests/test_quick_search.py` holds the two searches to the same hits, and one whole
scan searched both ways (G22.28-3.44, planted signals included) came out identical.
`tests/integration_quick_search.py` does the same on a real block with over 2,000 hits a beam.

## What was measured: the test failed

All 62 scans were read (19 December 2026). **21 of them, on 18 of the 34 days, have a drifting pass that nothing ties,
35 passes in all. The limit was 2 scans. The test as written is not fit to use on a star.**

| | |
|---|---|
| Blocks read, and unusable | 186, and 66 |
| Drifting passes, untied, in no troubled beam | 35, in 21 scans |
| The same, not drifting | 27, in 15 scans |
| Strong (300) plain, level and curved signals found, then kept untied | 3,598, then 3,573 (99%; the mark was 90%) |
| Weak (30) plain, level and curved signals put in, found, kept untied | 3,600, 2,801, 2,769 |

The share kept is of signals in blocks that could be searched. Two things it leaves out: 66 of the 186 blocks could not be, and are sky not searched, never sky found empty; and
a beam in trouble is held back, which would cost another 1.7% of signals (14 beams in all, in 6 of the 62 scans).
A planted signal could also be credited with interference already there: at 22 strong hits a beam a block, a chance of 0.1% each, so it changes nothing here.
`multibeam.py` now gives each hit to one signal only, never one that was there before, and draws the blocks of any later list from all of the band.

So it keeps real signals, and lets too much else through. The 35 were looked at again in all 13 beams
(`tools/multibeam_look.py`). What was found:

- **Most are in the other beams after all, too weakly to show in any one.** With the other 12 beams added together along the same
  track, 28 of the 35 reach 5 times the noise. Of 1,995 empty places in the same spectra, 0.3% do. The rule looks at one other
  beam at a time, so interference that reaches them all at 3 or 4 times the noise goes by.
- **One channel of movement is not a drift.** A perfectly steady tone put between two channels is said to have moved by one in
  about half of tries at any strength, and on a channel never. 10 of the 35 moved by one channel. This was a fault
  of definition, but leaving them out would still give 17 scans.
- **Beams 12 and 13 have 17 of the 35.** All 13 were usable in the same 120 blocks, so 5.4 is their share. They have no
  more hits in all than the others and no noisier spectra. Why is not known.
- **Not the reason:** images mirrored in a channel of the receiver (1 of 34 has anything at its mirror's place, 1.7 expected by
  chance), or faintness (strengths from 10.0 to 21.7).
- **Seven are not explained by the added beams**, in five scans. In three of the seven, three of the 19 spectra
  hold two thirds or more of the strength, so they are bursts more than lines.

**What may be done about it.** A check of the 12 other beams added together follows from the first point. It would leave five
scans, still over the limit, so it is not enough alone. It must also be shown not to lose real signals, which leak a little into every beam.
**No unread day is left to prove a new rule on:** the survey has 47 days in each half of the band, 13 made the
rules and the rest made this measurement. About 5,000 scans of those days are unread. A new rule is to be made on some days' scans and
measured on unread scans of the other days, and is worth less than one from new days, since the same interference returns. Until
a rule has passed that, no star's recording is searched with this test. The limit is not raised and no beam is left
out to make it pass.

**Tried, 21 December 2026: the other beams added, and two channels for a drift.** Both went into `tools/multibeam.py` beside the old check: `in_other_beams_added` sums the flattened spectra of the 12 other beams and measures the pass's line in the sum as in one beam, against noise and the leakage of every beam's coma lobe at once (so as to lose no real signal); `drifts` now needs two channels of movement. The 27 blocks of the validation that held a drifting pass nothing tied were read again with signals planted (`python tools/multibeam.py --quick --again docs/multibeam-validation.json`, `multibeam/again/`). These are the scans the rule was made from, so a pass here would prove nothing; a failure here settles it. **It fails:** the old check gives the same 21 scans; two channels for a drift leaves 17; the beams added leave 16; both together 13. The limit is 2. Real signals are not lost: of 810 strong plain, level and curved signals found, 801 are kept untied by either rule (98.9%). The beams added catch far fewer than the look found at 5 times the noise, because a strong pass may leak its coma lobe into every beam, which at strength 15 raises the bar to about 8. Of the 17 passes left, 9 are in beams 11 to 13 (6 in 12), and 5 move exactly two channels, at 0.0243 Hz a second in four scans on four days: the next thing to measure was how often a steady tone is called two channels' drift. *Measured the same day:* steady tones planted at random places within a channel in noise alone, 40 at each of strengths 12, 20 and 40, were found as level every time. So the two-channel passes are not the search misreading a steady tone: they move, slowly (0.0243 Hz a second is two channels over the scan), in four scans on four days, and look like one kind of interference that the other beams do not show. No unread day is spent on this test until a rule passes here first.

**Why beam 12, looked at 22 December 2026** (the 17 passes left with both rules, in `multibeam/again/`, against the files each beam was read from in `multibeam-validation.json`; development data, as above). Raw hits are spread evenly over the beams (413 to 935 a beam in these 27 blocks), so beam 12 is not simply busier. Each beam's two halves of the band were recorded on two of Breakthrough Listen's machines, about 30 scans each; **all six of beam 12's passes are on one of them, blc27, which records beam 12's upper half**, where every other machine of that half has one pass or none. Two of the six are at the same frequency on days 9 apart (1475.004 and 1474.988 MHz, MJD 58327 and 58336), and three are in one scan (MJD 58648, 1397.4 to 1397.8 MHz). In the lower half, passes at 1321.366 MHz come back on three days in beams 11 and 13, on two machines, two of them the slow two-channel drifts (0.0243 Hz a second). So what is left looks like interference tied to one recording machine, and to frequencies that recur from day to day, rather than anything in the sky. Both suggest a rule (a pass at a frequency where the same machine, or the survey, has a pass on another day), but a rule found by looking at these scans must be made on some days and measured on unread scans of others before it counts, as above.

**A rule by recurring frequency, tried on the scans already read, 22 December 2026** (`tools/multibeam_recur.py`, `multibeam/recur.json`; development data). Every scan read was searched in the same three blocks, so the same frequencies were looked at on every day. For each pass left, the question is whether any hit, in any beam, of a scan on another day lies within a given distance in frequency; its cost is the same asked of frequencies drawn at random in the blocks, which is the share of real signals such a rule would throw away.

| Within | Passes left by both rules, back on another day | Random frequencies, the cost |
|---|---|---|
| 10 Hz | 2 of 17 | 0.6% |
| 100 Hz | 9 of 17 | 3.0% |
| 300 Hz | 10 of 17 | 5.9% |
| 1 kHz | 11 of 17 | 11.9% |
| 10 kHz | 16 of 17 | 55% |

So about half of what is left comes back within 100 Hz on another day, at a cost of 3%. **It is not enough:** with it, 6 scans still hold a pass (5 at 1 kHz), on these very scans the rule was found from, where the limit is 2. No unread day is spent on it. What is left in those six: G302.40-46.76's three passes in one block, and single passes in five other scans.

## Before any star's recording is searched

1. A rule that passes a measurement like the one above.
2. A pass then has to come back in another recording of the same field (363
   fields have two or more whole scans in the upper half of the band). It is
   never a candidate by itself.
3. Beam responses for each feed, before anything is said in watts about what the
   test would have seen: from public data first (the archive's own recordings of
   bright pulsars and calibrators in different feeds). Until then no power is given.
4. The star's beam and the rule written down before the recording is read.
