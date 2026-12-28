+++
title = "Doppler drift search for narrowband SETI signals: how it works, and how it differs from turboSETI and BLISS"
description = "How a narrowband radio SETI search sums Doppler-drifting tones to ±4 Hz/s, keeps faint shadow hits, and tests ON-OFF cadences, beside turboSETI and BLISS."
author = "Ryan Clinton, independent researcher"
date = 2026-12-22
updated = 2026-12-28
subject = "radio"
based_on = ["https://seti.berkeley.edu/opendata"]
+++
**Status:** The method of the published radio search; its measured results are from the report version 1.13, [doi:10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150). Independent research, not peer reviewed.

## What this page is

The kind of signal this search is built for is a narrowband tone from a transmitter on another world: power in one very
narrow channel, sliding steadily in frequency as its planet turns and moves. Searching for that slide, the Doppler
drift, is the core of a narrowband SETI search. This page explains how SignalSearchYoke's search does it, step by step,
with the module that does each step, and how it differs from the two published pipelines it has been measured against,
turboSETI and BLISS.

It is drawn from [the method](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method.md) (search
version 4, checks version 6), [what in it is new](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-originality.md),
and the comparisons with [turboSETI](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-turboseti.md)
and [BLISS](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-bliss.md). The measured results are
from [Comparing radio-signal searches on Breakthrough Listen data](../comparing-searches/),
version 1.13 (doi:[10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150)).

## Why a transmitter's tone drifts

A tone sent at a fixed frequency arrives at a changing one when the sender and the receiver accelerate relative to
each other. A transmitter on a planet is carried round by the planet's spin and its orbit; the telescope is carried round
by the Earth's. Over a five-minute look the result is close to a straight line in time and frequency.

The Earth's share alone is easy to see. Voyager 1's carrier, in the file turboSETI's own documentation uses, drifts at
−0.3776 Hz/s as this search measures it. Worked out from the Earth's motion toward Voyager at the middle of the scan,
the drift should be −0.3772 Hz/s: −0.4060 from the Earth's rotation and +0.0288 from its orbit
([seti.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/seti.md#voyager-1)). For Tabby's star,
seen from Green Bank on 25 May 2017 at 2267.5 MHz, the Earth's drift is about −0.106 Hz/s.

A signal from a distant planet adds that planet's own drift, which nobody knows in advance. So a search tries every
drift over a range. This one tries every drift up to 4 Hz/s either way.

## The data it reads

Breakthrough Listen records its targets in an **ON-OFF cadence**: three looks at the target, each followed by a look
somewhere else (ON, OFF, ON, OFF, ON, OFF). Its finest product splits the band into very narrow channels. For the Green
Bank files of 2017 and 2019 that is 16 spectra of 18.25 s (292 s a look) in channels of 2.79 Hz; the 2016 files have
2.84 Hz channels and 17.99 s spectra. The search works on a block of 1,048,576 channels (2.93 MHz) at a time, read
straight from the archive by HTTP byte ranges, each reply's range checked (`reading.py`).

## Step 1: summing along every drift

Each spectrum's smooth shape is first taken out, by medians of each 1,024 channels, so that bright signals and the band's
edges do not make false hits (`searching.flatten`).

A drifting tone spreads its power over many channels in time. Summing the power along the right line brings it back
together. The search sums along straight lines only. The step between lines is one channel over the time from the first
spectrum to the last, 0.0102 Hz/s for these files.

Every whole number of channels crossed up to 4 Hz/s is summed: for 2.79 Hz channels that is from −391 to +391, **783
drifts, reaching ±3.99 Hz/s**. There is no tree and no drift is skipped: each line is summed directly. The first pass
costs a number of additions proportional to channels × spectra × drifts.

### The smear inside a spectrum

At fast drifts a tone crosses more than one channel within a single spectrum. Summing one channel a spectrum then
throws most of its power away. This search sums a box as wide as the smear is expected to be (`searching.Plane._width`):

| drift (Hz/s) | 0 | 0.1 | 0.5 | 1 | 2 | 3.99 |
|---|---|---|---|---|---|---|
| channels summed in each spectrum | 1 | 1 | 4 | 7 | 14 | 27 |

This collects the power over the smear's width. It does not undo the smear: the box takes in noise too, and how much
power it gathers depends on how the signal lies in it.

## Step 2: what a line's S/N means

Because the box changes with drift, the noise of the sums changes too. Rather than assume it, the search measures it on
the summed lines themselves: the median and scaled MAD of the sums, by 1,024 line starts, once for each box width
(`searching.Plane._measure`). One drift stands for every drift of its width and for both signs, so there are 28 groups
for 783 drifts. Measured, the summed lines' spread over its expected value is 0.97 to 1.00 at the median block and 1.05
to 1.18 at the 90th percentile.

The known weak point: in crowded 2016 looks the two signs of drift differed by up to 10 times in single 1,024-channel
pieces, and the effect of that on candidates was not separated.

## Step 3: picking hits, and shadow hits

The strongest line is taken, recorded and blanked; the lines around it are summed again, and the next strongest is
taken (`searching.search`).

- **S/N 10 or more** is a **hit**.
- **S/N 5 to 10** is a **shadow hit**. A shadow hit can never start a candidate. It is kept as evidence: if it sits in
  an OFF look on a candidate's track, it counts against that candidate.
- At most 2,000 hits a look, both kinds together. A look that reaches the limit is marked incomplete.

Looking below the threshold in the OFF looks is a step of Sheikh et al. 2021's framework for judging the blc1 signal;
keeping such hits inside the automatic event stage is this search's arrangement.

What this step misses is measured, not assumed ([method.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method.md#picking-hits)):

- **The 2,000-hit limit.** Recovery at S/N 30 in blocks with an ON look at the limit, against complete blocks: 23.2%
  against 34.8% in 2016, and 30.0% against 34.5% in 2017.
- **A signal close beside a stronger one at fast drift.** In noise, of 425 second signals found alone, 177 (42%) are
  lost beside the first, nearly all within 16 channels. The planted signals of the comparisons are kept apart, so the
  recovery tables leave this out.

## Step 4: the ON-OFF cadence test along the track

A tone from the target is in every ON look and in no OFF look. Interference from Earth, which is almost everything
([radio interference and false candidates](../radio-interference/)), is usually in both. The cadence test
(`onoff.py`) asks which.

### Joining the ON looks

Every ON look's hits at the cut can start an event, not only the first look's. A hit is carried to another look's start
along its own drift and matched within tolerances in frequency and drift that grow with the drift. Pairs are joined
closest first, one hit a look, and two groups join only when every hit of one matches every hit of the other
(`onoff._events`).

### Measuring a look that has no hit

This is where the search departs most from others. Where an ON look has no hit of the event, the search goes back to
that look's normalised spectra and sums them along the event's track, at every start and drift within the tolerances,
against the same lines at 64 offsets 60 to 1,920 channels either side (`onoff.best_track`, `onoff.measure_event`). The
best S/N found is kept. It is a maximum over many tries with its own local noise, so it is not the detector's S/N, and
neither threshold below is a calibrated probability.

Each OFF look is measured twice: where the drift would carry the signal, and where the signal started, as a transmitter
fixed in frequency would sit.

### The label

| label | when |
|---|---|
| interference | any OFF look reaches S/N 6 along either track, or holds any hit on it, shadow hits included |
| candidate | no OFF evidence, and every ON look has a hit or reaches S/N 5 along the track (at least one a hit) |
| unconfirmed | the rest |

So a candidate needs one hit at the cut and the signal measured in the other ON looks; turboSETI needs a hit in each.
That keeps signals whose power wanders about the cut. It is also where most of the false candidates come from in a
crowded band (below).

Ten checks and a ranking then judge each candidate: see [the interference page](../radio-interference/).

## How it differs from turboSETI

turboSETI 2.3.2 is the pipeline of Breakthrough Listen's published searches (its method in Enriquez et al. 2017; its
search and cadence in Price et al. 2020). Both look for the same thing, a narrow straight-line drift summed without
phase, and that principle is not new here. The differences, as both were run on the 2017 Green Bank files:

| | this search | turboSETI 2.3.2 |
|---|---|---|
| drift sums | every line summed directly | Taylor tree in drift blocks |
| drifts searched | 783, to ±3.99 Hz/s | 750, to ±3.83 Hz/s |
| zero drift | searched | not searched |
| smear within a spectrum | a box of 1 to 27 channels | one channel a spectrum |
| noise | measured on the summed lines, locally | one spread for the block and every drift |
| hits under the cut | shadow hits from 5 | none |
| ON looks joined by | frequency and drift, each hit to each | the first ON look's hit carried along its drift |
| an ON look without a hit | measured along the track | no event |
| OFF test | power on the candidate's own track | any OFF hit over the cut within ±1.17 kHz |
| first-pass work | channels × spectra × drifts | channels × drifts × log2(spectra) |

**The numbers are on different scales.** For the same slow signals, turboSETI's S/N is 0.227 of this search's at the
median, so its cut of 10 is about 44 on this search's scale. An equal number is not an equal threshold, and neither
scale is a true S/N.

**The smear.** That turboSETI loses fast signals this way was known before (Margot et al. 2023; Choza et al. 2024),
and a box over the smear is also in BLISS and hyperseti. It is a difference from turboSETI, not a discovery.

**The reach.** turboSETI stops short of the drift it is given. Left out, the planted signals past its last drift would
make the 2017 count at 30 4,509 against 442 instead of 4,520 against 442: the published counts favour this search by
0.2% there.

**Where the gap comes from.** Crossing both detectors with both cadence tests on 16 blocks (exploratory), changing the
cadence test moves each pipeline little, and changing the detector moves it about fivefold. At roughly rescaled
thresholds the gap is far smaller: 368 against 220, 1.7 times, with the relative advantage growing with drift.

## How it differs from BLISS

BLISS shares more with this search than turboSETI does: lines summed directly, a box over the smear, spectral kurtosis,
and events joined in frequency and drift. None of those is this search's own. As it was run here (commit 2b98afe, its
GPU backend), the differences are in the noise (one spread for the whole coarse channel, scaled by the number of
samples summed), in how hits are taken (a peak and its neighbourhood, no shadow hits), in a filter that drops any hit
with under 10% of its line's samples sigma-clipped, and in the event stage, which joins hits by one loose distance and
needs hits in at least two looks.

Checking BLISS closely found that its 10% rule, as designed, drops spread-out signals (2,859 at S/N 10 found in all
three ON looks and then filtered), and a fault ([method-bliss.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-bliss.md)):
BLISS counts a line's clipped samples in an unsigned 8-bit integer, which wraps at 256, so a strong, fast signal can be
dropped by mistake. Counted whole, BLISS's hits through this search's cadence test would find 4,069 rather than the
published 4,048. The report's numbers stand as deposited, and the correction is planned
for its next version. Patches are proposed; nothing has been sent to BLISS's authors.

## What it found, at matched false-candidate rates

Any pipeline finds more by keeping more, so the published comparison sets each pipeline's cut where its measured rate
of false candidates is at most 0.1 a block, and counts planted signals found there. On the 2017 Green Bank session of
KIC 8462852, with 13,310 signals planted:

| pipeline | cut | false candidates a block (95% interval) | signals found of 13,310 |
|---|---|---|---|
| this search | 30 | 0.068 (0.023 to 0.13) | 4,520 |
| turboSETI | 30 | 0.049 (0 to 0.13) | 442 |
| BLISS's hits, this search's ON-OFF test | 30 | 0.052 (0.0065 to 0.12) | 4,048 |
| BLISS, its own pipeline | none reaches 0.1 | lowest 4.54 (at 100) | none |

![Share of planted signals found in all three ON looks, at each pipeline's matched cut, against signal strength, for each drift range.](https://ryanclinton.uk/astro/signalsearch/comparing-searches/recovery.svg)

These are point estimates: each 95% interval reaches above 0.1, and the cuts were chosen on the same blocks they were
judged on. The false-candidate rate is a wrong-cadence control rate, not a calibrated false-alarm probability. The
figure shows where the difference lies: it widens with drift, which is what summing over the smear would give, though
nothing here separates that from the other differences in the detector.

**The cost of measuring along the track.** On the 2016 session, fixed in advance, this search raised 39.1 false
candidates a block and turboSETI 1.27, against a limit of 0.1 that both failed. Of this search's 3,938 there, 3,409
(86.6%) are one ON hit with the other two ON looks passing along the track, nearly all in listed satellite bands.
Requiring two ON hits would remove 86% of them for 11% of the planted signals found there. That is a measured trade-off,
not yet a cause. The failure is part of the result, and no band has been masked afterwards.

On a third session, chosen by a rule and fixed in advance (NGC 6946 at C band, 2019), every criterion held at its point
estimate: 2,404 of 7,040 signals found against turboSETI's 247, and no false candidates from either. That band was quiet,
and 64 blocks leave the rates' intervals reaching 0.12, above the limit.

**These are three sessions from one telescope. They do not show better sensitivity in general.** The full
comparison is on [the turboSETI and BLISS comparison page](../turboseti-bliss-comparison/) and in
[the report](../comparing-searches/).

## What is new, and what is not

The project keeps two claims apart: what this search does that turboSETI and BLISS do not, and whether anyone has done
it before, which needs a search of the literature not yet made in full.

- **Not new:** the detector. Incoherent de-Doppler summation (Siemion et al. 2013; Price et al. 2020) with a box over the
  smear is published, and so is summing every drift directly.
- **No published equivalent found:** the cadence test, with a look without a hit measured along the event's track
  instead of required to hold one. SonATA, seticore and the FAST multibeam searches, among others, are still to be read.
- **Not shown:** that any single change causes the difference in recovery, or that the search is better in general.

## The code, step by step

| step | module |
|---|---|
| reading blocks from the archive | [`reading.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/reading.py) |
| flattening, drift sums, the box, noise, kurtosis, hits and shadow hits | [`searching.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/searching.py) |
| joining looks, measuring along the track, the label | [`onoff.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/onoff.py) |
| the ten checks and the ranking | [`vetting.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/vetting.py), [`check.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/check.py), [`ranking.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/ranking.py) |
| planting signals and the matched comparison | [`injection.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/injection.py), [`matched.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/matched.py) |
| the command line | [`seti.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/seti.py) |

The settings are named constants, listed in [the method](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method.md#settings).
To try it on a Breakthrough Listen observation of Tabby's star:

```
python -m pip install -r requirements.txt
python seti.py find KIC8462852
```

The [quick start](https://github.com/Ryan-Clinton/SignalSearchYoke#quick-start) runs one small search on 3 MHz of the
2017 session's first ON look.

Related pages: [radio interference and false candidates](../radio-interference/),
[planting synthetic signals to test SETI pipelines](../injecting-signals/),
[reproducing the research](../reproducing-the-research/), and [the SignalSearch front page](../).

## Further reading

- [PhysicsOpenLab](https://physicsopenlab.org/): an amateur laboratory in Italy that built
  [a horn antenna for the 21 cm hydrogen line](https://physicsopenlab.org/2020/07/20/horn-antenna-for-the-21cm-neutral-hydrogen-line/)
  and used it to [map the Milky Way's structure](https://physicsopenlab.org/2020/09/08/milky-way-structure-detected-with-the-21-cm-neutral-hydrogen-emission/).

## How to cite this page

Clinton, R. (2026). Doppler drift search for narrowband SETI signals: how it works, and how it differs from turboSETI
and BLISS. SignalSearchYoke, ryanclinton.uk. https://ryanclinton.uk/astro/signalsearch/doppler-drift-search/ (first
published 22 December 2026)

For the measured results, cite the report they come from: Clinton, R. (2026). Comparing radio-signal searches on
Breakthrough Listen data (Version 1.13). Zenodo. doi:[10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150)


Every version of this page's source, with its date: [its history on GitHub](https://github.com/Ryan-Clinton/SignalSearchYoke/commits/main/docs/site/doppler-drift-search.md). The GitHub links on this page follow the current version; a published report's own commit and tag are in [reproducing the research](../reproducing-the-research/).

## References

- Lebofsky, M. et al. 2019, PASP 131, 124505: The Breakthrough Listen search for intelligent life: public data,
  formats, reduction and archiving. The observations are from the Breakthrough Listen Open Data Archive.
- Siemion et al. 2013, ApJ 767, 94, doi:10.1088/0004-637X/767/1/94 (de-Doppler search).
- Enriquez, J. E. et al. 2017, ApJ 849, 104 (turboSETI's method).
- Price et al. 2020, AJ 159, 86, doi:10.3847/1538-3881/ab65f1 (turboSETI's search and cadence).
- Sheikh et al. 2021, Nature Astronomy, doi:10.1038/s41550-021-01508-8 (the blc1 framework).
- Margot, J.-L. et al. 2023, AJ 166, 206, doi:10.3847/1538-3881/acfda4 (injection and recovery; the ±6 Hz, ±0.05 Hz/s
  tolerances).
- Choza et al. 2024, arXiv:2312.03943.
- turboSETI, version 2.3.2: <https://github.com/UCBerkeleySETI/turbo_seti>
- BLISS, commit 2b98afe: <https://github.com/UCBerkeleySETI/bliss>
