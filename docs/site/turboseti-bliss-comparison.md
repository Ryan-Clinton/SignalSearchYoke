+++
title = "turboSETI vs BLISS: narrowband SETI pipelines compared on Breakthrough Listen data"
description = "turboSETI, BLISS and a new search compared on Breakthrough Listen data at matched false-candidate rates, including a session fixed in advance that failed."
author = "Ryan Clinton, independent researcher"
date = 2026-12-22
updated = 2026-12-22
subject = "radio"
based_on = ["https://seti.berkeley.edu/opendata"]
+++
**Status:** Published research: from the report [Comparing radio-signal searches on Breakthrough Listen data](../comparing-searches/), version 1.13, [doi:10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150). Results found since are marked as such. Independent research, not peer reviewed.

## Key findings

- **2017 session, at matched false-candidate rates:** of 13,310 planted signals, this search found 4,520 at 0.068
  false candidates a block (0.023 to 0.13); turboSETI 442 at 0.049 (0 to 0.13); BLISS's hits through this search's
  ON-OFF test 4,048 at 0.052 (0.0065 to 0.12).
- **BLISS as its own pipeline** reaches no cut with 0.1 false candidates a block: its lowest is 4.54, at 100.
- **2016 session, fixed in advance:** both searches failed the limit of 0.1 a block (this search 39.1, 13.6 to 69.2).
  The failure is reported as the result.
- **2019 session, chosen by rule:** 2,404 of 7,040 planted signals against turboSETI's 247.
- **What this does not show:** three sessions from one telescope do not show better sensitivity in general, and the
  false-candidate rate is a wrong-cadence control rate, not a calibrated false-alarm probability.

## What this page is

Two published pipelines are the usual way to search Breakthrough Listen's open recordings for narrowband signals:
[turboSETI](https://github.com/UCBerkeleySETI/turbo_seti), built on a Taylor tree (Enriquez et al. 2017), and
[BLISS](https://github.com/UCBerkeleySETI/bliss), a newer GPU pipeline. SignalSearchYoke is a third search, written for
this project. This page sets out how the three were compared on the same Green Bank recordings, what came out, and what
the comparison does not show.

The numbers are from the published report, [Comparing radio-signal searches on Breakthrough Listen data](../comparing-searches/),
version 1.13 (doi:[10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150)), and the method documents it rests
on. The report was written with AI tools under my direction and has not been formally peer reviewed.

It is for you if you run turboSETI or BLISS and want to know what they miss, if you are choosing a pipeline for an
archive search, or if you want an example of a pipeline benchmark that reports its own failure.

## The fair comparison: signals found at the same false-candidate rate

A transmitter on another world would show up as a tone a few hertz wide, drifting steadily in frequency as the planet
turns and moves. Breakthrough Listen observes in an **ON-OFF cadence**: three looks at the target, each followed by a look
elsewhere. A signal from the target is in every ON look and no OFF look; interference from Earth, almost everything a
search finds, is usually in both.

Two numbers decide how good a search is: how many real signals it finds, and how many interference signals it wrongly
keeps. Any pipeline finds more by lowering its threshold and keeping more interference. So the fair comparison is how many
signals each finds **at the same rate of false candidates**.

- **Planted signals.** With no known real signals to count, synthetic ones were planted in the real recordings: 110 a
  block of frequency, in the ON looks only, across 11 strengths (S_in 10 to 400) and five drift bins up to 4 Hz/s. That is
  13,310 signals in each of the 2017 and 2016 sessions and 7,040 in 2019. How, and how the planting was checked, is on
  [injecting signals to test SETI pipelines](../injecting-signals/).
- **Found** means detected in all three ON looks within ±6 Hz and ±0.05 Hz/s of the planted signal, the tolerances of
  Margot et al. (2023).
- **False candidates** are counted by running each pipeline with the wrong looks called ON: the 19 other ways of choosing
  three of the six looks. Anything kept under a wrong choice is interference or noise.
- **The matched cut** is the lowest tested signal-to-noise cut from which a pipeline's false-candidate rate stays at most
  0.1 a block at every higher cut. Recovery is compared there.

Three qualifications go with every number below. The false-candidate rate is a **wrong-cadence control rate, not a
calibrated false-alarm probability**: the pointings were not random, the looks share their interference, and the count is
the union over all 19 wrong choices, up to about 19 times what one would give. The 0.1 is a target for each pipeline's
measured rate, not evidence that two pipelines' underlying rates are equal. And where interference correlates between
blocks, the rates' bootstrap intervals hold the true rate far less often than 95%: about 41% in a simulation like the
2016 session.

## The three pipelines

turboSETI 2.3.2, and BLISS at commit `2b98afe` on its GPU with its own event stage, as run on Green Bank's 2017 fine
files (from the [feature comparison](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-comparison.md)):

| | This search | turboSETI 2.3.2 | BLISS `2b98afe` |
|---|---|---|---|
| Drift search | every line summed directly | Taylor tree | every line summed directly |
| Drifts searched, as run | 783, ±3.99 Hz/s | 750, ±3.83 Hz/s | 785 summed to ±4.00; peaks from −3.93 to +3.94 |
| Smear within a spectrum | a box of 1 to 27 channels | one channel | a box of 1 to 26 |
| Hits below the cut | shadow hits from S/N 5 | none | none |
| ON-OFF test | missing looks measured along the track; OFF veto by hit or track | first ON look's hit followed in frequency; any OFF hit nearby vetoes | hits joined by a distance in frequency and drift |

Three of these differences shape the results.

- **The smear.** At 4 Hz/s a signal crosses 26 channels in one spectrum, and turboSETI sums one of them. Margot et al.
  (2023) measured this, and Choza et al. (2024) found turboSETI's S/N falling from about 0.15 Hz/s. BLISS sums a box over
  the smear too. It is a difference from turboSETI, not a discovery.
- **Equal numbers are not equal thresholds.** turboSETI's S/N was measured at 0.227 of this search's for 123 slow signals
  found by both, so its S/N 10 is about 44 on this search's scale for such signals. That is not a constant, and BLISS's
  scale was not measured against this one.
- **Reach in drift.** turboSETI stops short of the drift it is given. Since publication, 471 planted signals across the
  sessions were found to lie past its last drift; left out, 2017 at S/N 30 is 4,509 against 442 rather than 4,520 against
  442, so the published counts favour this search by 0.2% there
  ([method-turboseti.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-turboseti.md)).

These are whole pipelines compared, detector and cadence test together.

## The 2017 session: KIC 8462852

KIC8462852 (Tabby's star), AGBT17A_999_68: 121 blocks, 61 crowded with interference and 60 clean, chosen at random within
each class.

| pipeline | cut | false candidates a block (95% interval) | signals found of 13,310 |
|---|---|---|---|
| this search | 30 | 0.068 (0.023 to 0.13) | **4,520** |
| turboSETI | 30 | 0.049 (0 to 0.13) | 442 |
| BLISS's hits, this search's ON-OFF test | 30 | 0.052 (0.0065 to 0.12) | 4,048 |
| BLISS, its own pipeline | none reaches 0.1 | lowest 4.54 (at 100) | — |

These are point estimates. Each 95% interval reaches above 0.1, and the cuts were chosen on the same blocks they are
judged on.

![Share of planted signals found in all three ON looks, at each pipeline's matched cut, against signal strength, one panel for each drift range.](https://ryanclinton.uk/astro/signalsearch/comparing-searches/recovery.svg)

*The report's Figure 1: the share of planted signals found in all three ON looks at each pipeline's matched cut, against
signal strength, one panel per drift range.*

Most of the difference is at higher drifts. At S/N 30, of 2,662 signals in each drift bin
([seti.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/seti.md)):

| drift (Hz/s) | 0 to 0.15 | 0.15 to 0.5 | 0.5 to 1 | 1 to 2 | 2 to 4 |
|---|---|---|---|---|---|
| this search | 1,514 | 1,225 | 868 | 594 | 319 |
| turboSETI | 283 | 159 | 0 | 0 | 0 |

The ratio of about ten belongs to this planted population, not to the instruments. For strong slow signals the two came
close: 238 and 210 of 242 at S_in 400.

### Why BLISS's own pipeline has no matched cut

One list of BLISS's hits at S/N 30 was given to both ON-OFF logics. On the two blocks carrying most of its false
candidates (35 and 129, chosen for that after the main result was seen), BLISS's event stage gave 1,610 and 2,627, and
this search's test 85 and 205 on the same hits. On eight more blocks chosen beforehand, neither gave many: 13 against 18.
So the event stage's large share is confined to the most crowded blocks; the rest come from BLISS grouping its hits at the
higher cut. Counting only events with hits in all three ON looks, its rate is still far above 0.1 a block (1.6 at
S/N 100). That holds at the cuts tested, in one session and one configuration, not for BLISS in general.

### BLISS's hits through this search's test

This combination found 4,048. On the same signals it and this search both found 3,829; this search alone 691, BLISS's hits
alone 219: a difference of +0.035 of the signals (0.0261 to 0.0456, block bootstrap), for this session, these cuts and
this signal grid. It changes several things at once against BLISS (grouping, shadow hits, how looks are measured), and
was designed after the main result was seen, so it is a working combination, not a clean experiment
([method-bliss.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-bliss.md)).

Checking BLISS found a fault in it: at the pinned commit it counts a line's clipped samples in an 8-bit integer that wraps
at 256, so a strong, fast line can be dropped by a filter it passes. Found after version 1.13, it moves a few strong, fast
signals and not the conclusion; the correction is planned for the report's next version, and patches are prepared but
not yet sent to BLISS's authors.

## The 2016 session, fixed in advance: a failed criterion

A comparison tuned on one session proves little. So HIP17147 (AGBT16A_999_192) was run with every criterion frozen before
its data were read, and a fingerprint of the code checked at each stage.

| criterion, frozen before the data were read | result |
|---|---|
| this search's false rate | **fails** |
| turboSETI's false rate | **fails** |
| this search's recovery above turboSETI's | holds |
| the curved-track pass's false rate | **fails** |
| the pass's curved recovery above production's | holds |
| the pass loses none of production's recoveries | holds |

At the frozen cut of 30 this search raised **39.1 false candidates a block** (13.6 to 69.2) and turboSETI **1.27**
(0.268 to 2.8), against a limit of 0.1. Both failed. Recovery held: 4,337 of 13,310 against 417, a paired difference of
+0.294 (0.284 to 0.304). With interference this correlated, the 2016 rate's interval is not a true 95% interval.

Looked at afterwards, not as a criterion: nearly all of this search's false candidates lie in blocks overlapping known
satellite bands (GNSS, Inmarsat), and 184 of the session's 304 blocks were crowded, against 61 of 308 in 2017. Of its
3,938 false candidates, 3,409 are one ON hit with the other two ON looks passing along the track
([method.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method.md)): measuring along the track keeps
faint real signals, and interference that drifts like them.

No band has been masked and the test has not been changed, because that would be choosing the rule after seeing the
result. The code changed once after the freeze, for plumbing, logged as a deviation at each stage. The failure is part of
the result: in a crowded band this search is worse at rejecting interference, whatever it finds.

## The 2019 session, chosen by a rule

The third session was chosen by a rule fixed before any listing was read: Breakthrough Listen's target list (Isaacson et
al. 2017), telescopes and bands in a fixed order, the first session with a whole ON-OFF cadence and a file layout on
which planted signals are recovered as on Green Bank's. No Parkes session qualified. It picked NGC6946, a galaxy, at C band (AGBT19B_999_104): 64 blocks,
all measured.

At the frozen cut both pipelines raised 0 false candidates a block (95% interval 0 to 0.115): zero, but 64 blocks cannot
show it below the limit. This search found 2,404 of 7,040 signals, turboSETI 247. Every criterion was met at its point
estimate, in a quiet band (3 of 64 blocks crowded) where interference hardly tests the pipelines. BLISS's hits could not
be run through this search's test here, and the frozen rule records that rather than adapting it.

## Operating points: one cut does not give one ratio

| session | cuts (this search, turboSETI) | found | false a block | paired difference |
|---|---|---|---|---|
| KIC8462852 | 30, 30 (also matched) | 4,520 against 442 of 13,310 | 0.0682, 0.0487 | +0.306 (0.301 to 0.311) |
| KIC8462852 | 10, 10 | 8,706 against 1,709 of 13,310 | 3.3, 0.286 | +0.526 (0.514 to 0.536) |
| HIP17147 | 30, 30 | 4,337 against 417 of 13,310 | 39.1, 1.27 | +0.294 (0.284 to 0.304) |
| HIP17147 | 10, 10 | 8,258 against 1,550 of 13,310 | 107, 1.95 | +0.504 (0.485 to 0.521) |
| HIP17147 | matched | no matched cut for this search | | |
| NGC6946 | 30, 30 | 2,404 against 247 of 7,040 | 0, 0 | +0.306 (0.302 to 0.311) |
| NGC6946 | 10, 10 | 4,702 against 952 of 7,040 | 0, 0 | +0.533 (0.525 to 0.54) |
| NGC6946 | 8, 5 (matched) | 5,049 against 1,714 of 7,040 | 0.0156, 0 | +0.474 (0.466 to 0.481) |

At lower cuts the ratio falls (about ten times as many found at 30 each, about three times at the matched cuts in 2019)
while the difference in share grows.

At approximately rescaled thresholds the gap is far smaller. On 16 exploratory blocks, this search at a cut of 50 (the
next on its grid above the 44 that turboSETI's 10 corresponds to) found 368 against turboSETI's 220 at 10: 1.7 times, not
ten, with the advantage growing with drift. And counts are not sensitivities: over the three sessions this search found 5.15 times
as many planted signals as turboSETI under the published scoring and 5.57 times when
scored at the middle of the look with tolerances growing with drift, and 5.57 times as
many found does not mean signals 5.57 times weaker are found.

## Both pipelines through the same checks

This search puts its candidates through ten checks against interference; turboSETI's package has none after its event
stage. So a protocol fixed beforehand ([end-to-end.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/end-to-end.md))
put every candidate of both through the same checks (version 6), on 16 blocks a session.

**A first run was set aside.** It read that turboSETI keeps more in both sessions (2017: −0.165; 2016: −0.120). Looking
into that showed the tool did not do what the protocol says: verdicts were reused across cuts and blocks, and the checks
read each pipeline's own hits rather than the same ones. It supports no conclusion either way, and its records are kept.
After the fix, a new draw of blocks, fixed before it ran, decides:

| session | matched cuts (this search, turboSETI) | kept | paired difference | reading |
|---|---|---|---|---|
| 2017 | 12, 5 | 838 against 336 | +0.285 (0.230 to 0.335) | this search's lead survives the same checks |
| 2016 | none, 5 | — against 334 | — | no matched cut for this search |

Sixteen blocks make these rates rough: one false candidate left is 0.0625 a block. The exact Poisson intervals at the
matched cuts do not show either pipeline's rate below 0.1 with 95% confidence in either session. The checks were built
around this search and read its hits, so this is equal treatment, not a neutral judge.

## Two further checks

- **Does the planting favour this search?** The same 1,760 signals in 16 blocks were planted again by setigen, an
  injector this project did not write: found 1,355 times by this search and 367 by turboSETI at S/N 10, against 1,156 and
  228 with this project's planting. The gap was wider with setigen's, so it is not shown that the planting favours this
  search. See [injecting signals](../injecting-signals/).
- **What do real cadences give?** Four real cadences of other targets, chosen by a fixed rule and searched whole, gave
  0.029 to 0.31 false candidates a block at S/N 30, and the checks left none unexplained. turboSETI and BLISS were not run
  on them. See [radio interference and false candidates](../radio-interference/).

## Limitations

- Three sessions, one telescope, one recording pipeline. Nothing here speaks for Parkes, MeerKAT or another receiver, and
  the sessions do not show better sensitivity in general.
- Steady drifts within ±4 Hz/s; no pulsed or broadband signals; clean planted tones.
- The 2017 cuts were chosen on the blocks they were judged on. The 2016 and 2019 sessions were fixed in advance: 2016
  failed, 2019 held in a quiet band with intervals reaching above the limit.
- BLISS was run in one configuration, in one session. No benchmark of speed or memory was made.

In short: on the sessions tested this search found more planted signals than turboSETI at cuts set by a measured
false-candidate rate in 2017 and 2019, and in 2016, full of satellite interference, it raised far more false candidates.
It is a different combination of known techniques, not a search shown to be more sensitive in general.

## What you can check

- The [report](../comparing-searches/), with every table and its revision history; the [front page](../) for the rest
  of the project.
- How each pipeline was run: [method-turboseti.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-turboseti.md),
  [method-bliss.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-bliss.md), and this search's
  [method.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method.md).
- The code: [matched.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/matched.py) for the matched runs,
  [tools/turbo_curves.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/turbo_curves.py) and
  [tools/bliss_curves.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/bliss_curves.py) for turboSETI
  and BLISS, [tools/end_to_end.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/end_to_end.py) for the
  same checks.

## Data you can use

The Zenodo record of version 1.13, <https://zenodo.org/records/24709150>, holds the report, the source at its commit
(`f988bf9`), a reproducing guide, and an evidence package (261,787,668 bytes zipped, about 1.3 GB unpacked) with every
record the published numbers are made from:

- the summary records, among them the matched comparison (`measurements/matched.json`), BLISS's
  (`measurements/matched-bliss.json`) and the 2016 verdict (`measurements/step10.json`);
- each block's record in `matched/`, by session: its planted signals, every pipeline's outcome on each, and the
  wrong-choice candidates;
- the recovery at every operating point (`analysis/operating_points.json`) and both pipelines through the same checks
  (`analysis/end_to_end/`);
- a copy of the hit store, with every hit, event, check and run.

The raw spectra stay in Breakthrough Listen's archive, and the records name each file's URL. A manifest gives each
record's SHA-256 and size. Unpacked, the tables are made again from the records alone in minutes
(`python matched.py tables KIC8462852`, `python tools/operating_points.py`), as
[reproducing-results.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/reproducing-results.md) says.

The Zenodo records are under the Creative Commons Attribution 4.0 licence (CC BY 4.0): reuse them with credit to the record.

## How to cite this page

Clinton, R. (2026). turboSETI vs BLISS: narrowband SETI pipelines compared on Breakthrough Listen data. SignalSearchYoke,
ryanclinton.uk. <https://ryanclinton.uk/astro/signalsearch/turboseti-bliss-comparison/> (first published 22 December 2026).

For the results themselves, cite the report: Clinton, R. (2026). Comparing radio-signal searches on Breakthrough Listen
data (Version 1.13). Zenodo. <https://doi.org/10.5281/zenodo.24709150>


Every version of this page's source, with its date: [its history on GitHub](https://github.com/Ryan-Clinton/SignalSearchYoke/commits/main/docs/site/turboseti-bliss-comparison.md). The GitHub links on this page follow the current version; a published report's own commit and tag are in [reproducing the research](../reproducing-the-research/).

## References

- Lebofsky, M. et al. 2019, PASP 131, 124505: The Breakthrough Listen search for intelligent life: public data, formats,
  reduction and archiving. The data: the Breakthrough Listen Open Data Archive, <https://seti.berkeley.edu/opendata>.
- Enriquez, J. E. et al. 2017, ApJ 849, 104: The Breakthrough Listen search for intelligent life: 1.1-1.9 GHz observations
  of 692 nearby stars (turboSETI's method).
- Margot, J.-L. et al. 2023, AJ 166, 206: A search for technosignatures around 11,680 stars with the Green Bank Telescope
  at 1.15-1.73 GHz. [doi:10.3847/1538-3881/acfda4](https://doi.org/10.3847/1538-3881/acfda4)
- Isaacson, H. et al. 2017, PASP 129, 054501: The Breakthrough Listen search for intelligent life: target selection of
  nearby stars and galaxies.
- Choza et al. 2024, arXiv:2312.03943.
- Brzycki et al. 2022: setigen, <https://github.com/bbrzycki/setigen>.
- turboSETI, version 2.3.2: <https://github.com/UCBerkeleySETI/turbo_seti>
- BLISS, commit 2b98afe: <https://github.com/UCBerkeleySETI/bliss>
