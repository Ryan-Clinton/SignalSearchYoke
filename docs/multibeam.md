# The one-beam test for Parkes' 13-beam recordings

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

## Before any star's recording is searched

1. **A check on the beam itself,** for what beam 7 did: its passes judged
   together across the scan (lines at even spacings, several lines drifting
   alike, the beam far more crowded than the rest). It would be drawn up from
   this sample, so it has to be measured on new days, with the planted signals
   it loses.
2. A pass then has to come back in another recording of the same field (363
   fields have two or more whole scans in the upper half of the band). It is
   never a candidate by itself.
3. The star's beam and the rule written down before the recording is read.
