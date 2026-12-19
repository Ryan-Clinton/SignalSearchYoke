# The one-beam test for Parkes' 13-beam recordings

Made 19 December 2026 (`tools/multibeam.py`). A test for recordings with no OFF
look, which is most of Parkes' Galactic plane survey and so most of the
recordings in [gaia-census.md](gaia-census.md). It is kept apart from the ON-OFF
cadence search, whose rules it does not change. **No star's recording has been
searched with it yet.**

    python tools/multibeam.py "G9.92-3.44" 58270_66189 --mhz 1440 --blocks 11 22 33

## The rule

All 13 beams record at once. Each is searched by this project's own search
(`searching.py`, hits at SNR 10, weak hits kept from 5), over the same channels.
A hit passes when no other beam has a hit at its frequency, within 5 channels at
the recording's start or its end, above 2% of its strength. All 13 beams must be
there, in their places, and share one set of channels.

The idea is multibeam coincidence matching, worked out for FAST
([Luan et al. 2023](https://arxiv.org/abs/2301.10890)). Their rule accepts a
signal in up to four touching beams, and is not used here, because Parkes' beams
do not touch: they lie 29 arcminutes apart and are 14 wide. A source within half
power of one beam is at 0.2% or less of that strength in the next. The 2%
allows for sidelobes and **is an assumption**: Parkes' sidelobes have not been
measured here.

## What it was worth

Measured on two scans of different days, neither holding a star of the ranked
list, in blocks of 3.5 MHz: three in the upper half of the band for each, two in
the lower half for one and one for the other.

| | |
|---|---|
| Real hits at SNR 10 or more, all beams | 1,155, at 189 frequencies |
| Passed | 4 |
| Passed and drifting | 0 |
| Signals planted | 1,350 (SNR 12 to 1,000, drifts to 2 Hz/s, one beam each) |
| Found by the search | 1,314 (97%) |
| Found and passed | 1,249 (95% of those found, 93% of all) |

| Planted strength | 12 | 15 | 20 | 30 | 100 | 1,000 |
|---|---|---|---|---|---|---|
| Found, of 225 | 201 | 220 | 224 | 224 | 221 | 224 |
| Passed | 188 | 208 | 213 | 210 | 207 | 223 |

**One beam alone is not enough.** The four that passed do not drift at all. One
was at 1394.800001 MHz, with SNR 248, in beam 7 only: a round number, level, and
in a single beam, which is what one receiver chain's own electronics would give.
A transmitter in space drifts unless it corrects for the Earth's motion, so
passes that do not drift are counted apart.

The signals lost are mostly hidden by chance: a weak hit in some other beam
happens to lie at the same frequency.

## What it does not settle

- **Nine blocks are a small sample**, about 2% of what the two scans hold, and
  none is in the most crowded part of the band. There the search finds so many
  hits that a block takes over half an hour. Two such blocks were still running
  when this was written.
- The rate of drifting false passes is below about 3 in 189 frequencies at 95%
  confidence, and no better known than that.
- A signal was planted at full strength in one beam. A source away from the
  beam's centre is weaker by the beam's response, and one between beams is
  hardly seen at all: those are not counted as in a beam.
- Interference that drifts and is in one beam would pass. So a pass is a signal to
  look at again, in another recording of the same field (363 fields have two or
  more whole scans in the upper half of the band), never a candidate by itself.

## Before any star's recording is searched

1. A larger sample from more days, with the rate of drifting false passes fixed
   from it, and the crowded parts of the band named and left out.
2. The leak between beams measured on a strong real source in place of the 2%.
3. The star's beam and the rule written down before the recording is read.
