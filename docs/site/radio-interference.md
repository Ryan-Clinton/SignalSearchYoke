+++
title = "Radio frequency interference (RFI) and false candidates in SETI searches: ON-OFF tests, checks and controls"
description = "Why nearly every SETI hit is radio interference, how an ON-OFF cadence test and ten checks reject it, the controls that measure them, and where they fail."
author = "Ryan Clinton, independent researcher"
date = 2026-12-22
updated = 2026-12-22
subject = "radio"
image = "interference-funnel.png"
based_on = ["https://seti.berkeley.edu/opendata"]
+++
**Status:** The measured rates and controls are published research, from the report [Comparing radio-signal searches on Breakthrough Listen data](../comparing-searches/), version 1.13, [doi:10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150). The search of KIC 8462852's observation is from the project's record of 9 November 2026, and the diagnosis of the leftovers since is ongoing and marked. Independent research, not peer reviewed.

## Key findings

![What became of 72,555 hits in one Green Bank observation of KIC 8462852: 27,823 events, 27,423 called interference by the cadence test, 389 unconfirmed, 11 candidates, none left unexplained by the checks](figures/interference-funnel.svg)

- **One whole observation:** KIC 8462852 (Tabby's star), Green Bank, 25 May 2017, 308 blocks: 72,555 hits, 27,823
  events, 11 candidates, none left unexplained by the checks.
- **Of the 11,** 2 were shown to be interference and 9 indicated to be; no technosignature is claimed.
- **Control C**, a real cadence run as a control, gave 0.076 false candidates a block at S/N 30 (0.027 to 0.14).
- **The 2016 session's satellite bands** are where the defences fail worst.

## What this page is

A narrowband SETI search does not struggle to find signals. It finds tens of thousands in a single observation, and
nearly all of them are ours: satellites, radar, phones, the telescope's own electronics. The hard part is telling the
rare signal that might come from the target from the flood that comes from Earth, and knowing how often that judgement
is wrong.

This page explains how SignalSearchYoke's radio search rejects radio frequency interference (RFI), how its rate of false
candidates was measured, and where its defences fail. The measured results are from the published report,
[Comparing radio-signal searches on Breakthrough Listen data](../comparing-searches/), version 1.13
(doi:[10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150)). The method is in
[method.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method.md), control C's protocol in
[control-c.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/control-c.md), and a later look at the
candidates the checks leave unexplained in
[leftover-diagnosis.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/leftover-diagnosis.md).

## Why almost everything is interference

Interference comes in wherever the telescope points. A signal from the target comes in only while the telescope points
at it. One whole observation shows the scale. The search of the full 25 May 2017 Green Bank cadence of KIC 8462852,
Tabby's star, 308 blocks from 1818 to 2721 MHz, recorded on 9 November 2026
([seti.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/seti.md#the-whole-cadence-searched-9-november-2026)):

| stage | count |
|---|---|
| hits at S/N 10 or more | 72,555 |
| events (hits joined across the looks) | 27,823 |
| called interference by the cadence test | 27,423 |
| unconfirmed | 389 |
| candidates | 11 |
| candidates left unexplained by the checks | 0 |

Of the 11 candidates, the checks then in force showed 2 to be interference (the signal recurs at other targets and
times) and indicated the other 9 (zero or very low drift with crowding, a listed band and crowding, the receiver's notch
filter). No technosignature is claimed. None of the 11 is left unexplained by the checks: 2 shown to be interference, 9 indicated to be.

## The first defence: the ON-OFF cadence test

Breakthrough Listen records each target in a cadence of six looks: three at the target (ON), each followed by one
elsewhere (OFF). A signal from the target should be in every ON look and in no OFF look. Interference is usually in both.

The cadence test (`onoff.py`) joins hits across the ON looks into events, then measures every look along the event's own
track in time and frequency, including the looks that have no hit
([the Doppler drift search page](../doppler-drift-search/) explains how). Its label:

| label | when |
|---|---|
| interference | any OFF look reaches S/N 6 along the track (where the drift would put it, or where it started), or holds any hit there, shadow hits from S/N 5 included |
| candidate | no OFF evidence, and every ON look has a hit or reaches S/N 5 along the track |
| unconfirmed | the rest |

The OFF veto is strict on purpose: any hit, even a faint shadow hit, on the track in an OFF look is enough. The price is
that noise sometimes vetoes a real signal. That rate is measured in every block on random tracks. Across the 2017 sweep,
85 of 9,856 random tracks were vetoed (0.86%), against 0.5% of planted signals.

## The second defence: ten checks

A candidate passes on to ten checks (`vetting.py`, run by `check.py`), after the framework Sheikh et al. (2021) used to
judge the blc1 signal. Each gives **shown**, **indicated**, **coincidence possible** or nothing. None deletes a candidate.
In version 6, in force since 27 November 2026:

| # | check | strongest it can give |
|---|---|---|
| 1 | the looks complete, the data finite and not blank | none; needed for "strong" |
| 2 | the cadence test's OFF measurements | shown |
| 3 | listed transmitter bands (GNSS, Iridium, Inmarsat, ADS-B, cellular, space links, the S-band notch filter, Wi-Fi) | none: context only (indicated in version 5) |
| 4 | zero or very low drift, under one drift step | indicated |
| 5 | drift against the Earth's rotation and orbit | none |
| 6 | recurrence at other targets and times in the project's store | shown, when chance would give it under 5% of the time |
| 7 | look-alikes: the same or mirrored drift over frequency elsewhere in the cadence's OFF looks | indicated, when chance under 5% |
| 8 | harmonics, clock spacings and intermodulation products within 1 kHz | indicated, when under 5% of 200 random frequencies have any |
| 9 | crowding: hits of like drift within 0.5 MHz | indicated |
| 10 | the verdict | |

The verdict is the first that applies: **interference** (any check shows it), **likely interference** (any indicates
it), **unexplained, strong** (a hit in every ON look and the data sound), **unexplained, weak**. "Unexplained" means no
check found enough to call it interference. It is the end of these checks, not a discovery: blc1 was unexplained until
its look-alikes were found. There is no observatory interference database, other telescope or re-observation here.

A worked example: at HIP 91699, Price et al. (2020) described short drifting events at 2200.04 to 2200.5 MHz and judged
them interference by eye. Run here on the same data, both turboSETI's pipeline and this search found the signal there,
and both passed it through their cadence tests. The checks then marked this search's two candidates likely interference,
for the 2200 to 2290 MHz space downlink band and for recurrence in the third OFF look, agreeing with Price et al. and
saying how strongly ([seti.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/seti.md#price-et-al-2020-hip-91699)).

## Measuring false candidates: the wrong-cadence control

To compare pipelines, the report needs a rate of false candidates. It counts them by running each pipeline with the
wrong looks called ON: the 19 other ways of choosing three of the six looks. Anything a pipeline keeps under a wrong
choice is interference or noise. Candidates sharing a hit count once.

**This is a wrong-cadence control rate, not a calibrated false-alarm probability.** The telescope's pointings were not
assigned at random, the looks share their interference, and a wrong choice's looks are put in ON, OFF order, not in
time order. The count is over all 19 wrong choices together, which can be up to about 19 times one choice's rate. Its
intervals, a bootstrap over blocks, fall short of 95% where interference correlates between blocks: about 41% in a
simulation like 2016.

Each pipeline's cut is set where this rate is at most 0.1 a block. What it gave, at S/N 30:

| session | this search | turboSETI | limit |
|---|---|---|---|
| 2017, KIC 8462852 | 0.068 (0.023 to 0.13) | 0.049 (0 to 0.13) | 0.1, met at the point estimate |
| 2016, HIP 17147, fixed in advance | 39.1 (13.6 to 69.2) | 1.27 (0.268 to 2.8) | 0.1, **failed by both** |
| 2019, NGC 6946, fixed in advance | 0 (0 to 0.115) | 0 (0 to 0.115) | 0.1, met at the point estimate |

BLISS run as its own pipeline never reached 0.1 a block at any cut tested on the 2017 session: its lowest was 4.54, at
S/N 100.

## Real cadences: controls B and C

The wrong-cadence control stands in for cadences with no signal. To see what real cadences give, four cadences of
other targets, never read by the project, were chosen by a rule fixed beforehand (control B), each searched whole in its
own time order. No candidate in them is taken to be a signal.

| cadence | band | blocks | candidates at S/N 30 | a block | at S/N 10 | left unexplained |
|---|---|---|---|---|---|---|
| HIP2 | L | 308 | 30 | 0.0974 | 59 | 0 |
| HIP169 | L | 308 | 11 | 0.0357 | 137 | 0 |
| HIP171 | L | 308 | 9 | 0.0292 | 466 | 0 |
| HIP194 | S | 343 | 108 | 0.315 | 525 | 0 |
| all four | | 1,267 | 158 | 0.125 | 1,187 | 0 |

The rate depends on the cadence: 0.029 to 0.31 a block. The candidates bunch: all 158 at S/N 30 lie in 18 of the 1,267
blocks, 86 of them in one, and 157 are in the 174 blocks where a look reached the search's limit on hits. On the three
L-band cadences the rate is 0.054 a block, while one wrong choice of ON looks gives 2.1 on the 2016 session and 0.0036
on the 2017 one: the stand-in is not a steady guide.

The checks called all 1,187 candidates at S/N 10 and over interference (119 shown, 1,068 likely). Most of those verdicts
rest on signs short of proof, chiefly zero or very low drift, look-alikes and crowding.

### Would the checks keep a real signal?

A zero means little if the checks would also explain away a real signal. So 3,520 signals were planted in 32 blocks of
these cadences, by a protocol fixed beforehand, and put through everything:

| blocks | candidates | left unexplained | share (95% over blocks) |
|---|---|---|---|
| complete | 605 | 447 | 0.74 (0.56 to 0.90) |
| at the hit limit | 421 | 86 | 0.20 (0.05 to 0.38) |

In complete blocks the checks kept most real-looking signals. In blocks at the hit limit they did not, because those
blocks lie mostly in listed interference bands, and a signal in a listed band was marked likely interference whatever it
was. The check cited most against the planted signals not kept was known interference bands (401 times), then crowding
(80), zero or very low drift (56) and recurrence (56). Left out in turn, the band check alone stood against 298 of the
planted candidates the checks did not keep, and alone against none of control B's 158 real ones.

### Control C: a listed band as context

That pointed to a change: treat a listed band as context, not as a sign of interference. Because it was found on control
B, control B could not also test it. A new version of the checks (version 6) and a rule for adopting it were fixed
before four more cadences, chosen by the same rule, were read.

Control C gave 0.076 false candidates a block at S/N 30 (0.027 to 0.14 resampling runs of 16 blocks), 93 of its 96 in the
257 blocks at the hit limit. The checks in force left none unexplained. On the planted signals:

| planted candidates at S/N 30 left unexplained | version 5 | version 6 |
|---|---|---|
| complete blocks, of 609 | 395 | 554 |
| blocks at the hit limit, of 502 | 117 | 329 |
| all, of 1,111 | 512 | 883 |

The rule's three criteria all held: version 6 kept more planted signals in blocks at the hit limit, +0.422 (0.246 to
0.585), and weighted to control C's mix, +0.289 (0.135 to 0.456); and it left control C's real candidates unexplained at
1 in 1,267 blocks, 0.0008 a block (0.0000 to 0.0023; an exact Poisson upper limit 0.0044), under the limit of 0.02.
**Version 6 was adopted** and has been in force since 27 November 2026.

At S/N 10, outside the rule, version 6 leaves 18 of control C's 1,081 real candidates unexplained against version 5's 3,
none of them strong. A search at that cut would have more to look into. The cost of the change is plain: a real
transmitter in a listed band can now be caught only by the other checks. Results published before were judged by
version 5 and stand as they were.

## Where the defences fail

### The 2016 session's satellite bands

The 2016 Green Bank session of HIP 17147 was fixed in advance, with every criterion written down before its data were
read. Both pipelines failed the false-candidate limit: this search at 39.1 a block, turboSETI at 1.27, against 0.1. That
failure is part of the result.

Looked at afterwards ([method.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method.md#the-label)):
nearly all of this search's false candidates lie in blocks overlapping known satellite bands (GNSS, Inmarsat). Of its
3,938, 3,409 are one ON hit with the other two ON looks passing along the track. In the seven worst blocks two in three
have a hit in an OFF look within 3 kHz, but the OFF evidence along their own tracks is a median S/N of 3 to 4.4, under
the 6 that vetoes. The hit limit is not the cause: raised to 20,000 in those seven blocks it removes 137 of 3,654 and
adds 1,180. No band has been masked, and the test has not been changed, because that would be choosing the rule after
seeing the result.

When both pipelines' candidates went through the same checks on new blocks drawn for it, the 2016 session again gave
this search no matched cut: its false candidates left never reach 0.1 a block. Three were left unexplained at S/N 30 and
over, at 1212.252815, 1595.883351 and 1624.997781 MHz, each with a possible coincidence noted by the checks.

### Crowded blocks

The hit limit marks the crowded blocks, and the crowded blocks are where nearly every false candidate in the real
cadences lies, and where the checks keep fewest planted signals. In a crowded band the search's strength, measuring a
look along the track rather than requiring a hit there, lets faint interference through.

## The leftovers, looked at again

On 7 December 2026 the project looked again at the thirteen candidates the checks leave unexplained: control B's nine at
S/N 10 and over under version 6, control C's one at S/N 30, and the 2016 session's three. This is a record of ongoing
work, not a published result, and nothing in it is a result about real signals
([leftover-diagnosis.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/leftover-diagnosis.md)).

Three things the checks do not use stood out:

1. **Twelve of the thirteen were found by the search in one ON look.** The cadence test kept them because the track
   reached S/N 5 in the others; in eight of the ten from the controls the weakest of those is 5.1 to 5.6, just over the
   floor.
2. **Strong emission near them at other drifts.** The checks count hits at the candidate's drift. Within 50 kHz most of
   these lie beside hits far brighter, at S/N 355 to 35,379. The 2016 block 202 candidate sits beside Iridium-band
   emission bright in every look.
3. **The data were not sound** for eight of the ten from the controls: a look had reached the hit limit.

The price of the first lead was measured on the planted signals: a rule asking for the search's hit in two ON looks
would remove twelve of the thirteen and cost 2 to 6.5% of the planted signals the checks keep. One of the thirteen also
sits on a comb of 13 lines 500 Hz apart.

None of this is a check. A rule built from these thirteen would be tuned on the candidates it is meant to remove, and
would prove nothing. Adopting one would be a new version of the checks, judged on cadences not read before, as control C
was.

## What this does and does not show

- The false-candidate rates are controls for comparing pipelines on the same blocks, not calibrated false-alarm
  probabilities.
- The real-cadence controls are eight cadences in two sets of four, from one telescope: enough to show the rate varies
  between them, not how much it varies between sessions in general.
- The planted signals are clean tones, planted by the project's own method, and do not behave like every real
  transmitter.
- The checks were built around this search, and the hits they read are this search's.

## The code and records

- The cadence test: [`onoff.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/onoff.py)
- The checks: [`vetting.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/vetting.py),
  [`check.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/check.py),
  [`occupancy.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/occupancy.py)
- The wrong-cadence comparison: [`matched.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/matched.py)
- The controls' selection: [`tools/negative_controls.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/negative_controls.py);
  control C's rule: [`tools/control_c_verdict.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/control_c_verdict.py)
- The planting protocol for the controls: [control-injection.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/control-injection.md)
- Each candidate's report, with a picture of the six looks: [docs/leads/](https://github.com/Ryan-Clinton/SignalSearchYoke/tree/main/docs/leads)

Related pages: [the Doppler drift search](../doppler-drift-search/), [the turboSETI and BLISS
comparison](../turboseti-bliss-comparison/), [planting synthetic signals](../injecting-signals/),
[reproducing the research](../reproducing-the-research/), and [the SignalSearch front page](../).

## Further reading

- [ALMITA](https://almita-radio.space): an amateur's small radio dish, and the same problem seen from the receiving
  end, where interference from the station's own equipment is the first thing to rule out.

## How to cite this page

Clinton, R. (2026). Radio frequency interference (RFI) and false candidates in SETI searches: ON-OFF tests, checks and
controls. SignalSearchYoke, ryanclinton.uk. https://ryanclinton.uk/astro/signalsearch/radio-interference/ (first
published 22 December 2026)

For the measured results, cite the report they come from: Clinton, R. (2026). Comparing radio-signal searches on
Breakthrough Listen data (Version 1.13). Zenodo. doi:[10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150).
Control C's decision was first published in version 1.11 and made again from its package in version 1.12
(doi:[10.5281/zenodo.24577702](https://doi.org/10.5281/zenodo.24577702)).


Every version of this page's source, with its date: [its history on GitHub](https://github.com/Ryan-Clinton/SignalSearchYoke/commits/main/docs/site/radio-interference.md). The GitHub links on this page follow the current version; a published report's own commit and tag are in [reproducing the research](../reproducing-the-research/).

## References

- Lebofsky, M. et al. 2019, PASP 131, 124505: The Breakthrough Listen search for intelligent life: public data,
  formats, reduction and archiving. The observations are from the Breakthrough Listen Open Data Archive.
- Sheikh et al. 2021, Nature Astronomy, doi:10.1038/s41550-021-01508-8 (the blc1 framework).
- Smith et al. 2021, Nature Astronomy, doi:10.1038/s41550-021-01479-w (blc1's detection).
- Price et al. 2020, AJ 159, 86, doi:10.3847/1538-3881/ab65f1.
- Enriquez, J. E. et al. 2017, ApJ 849, 104.
- Isaacson, H. et al. 2017, PASP 129, 054501 (Breakthrough Listen's target list).
- Margot, J.-L. et al. 2023, AJ 166, 206, doi:10.3847/1538-3881/acfda4.
- turboSETI, version 2.3.2: <https://github.com/UCBerkeleySETI/turbo_seti>; BLISS, commit 2b98afe:
  <https://github.com/UCBerkeleySETI/bliss>
