+++
title = "Synthetic signal injection for testing SETI pipelines: planting signals in Breakthrough Listen data, checked with setigen"
description = "How synthetic narrowband signals were planted in real Breakthrough Listen recordings to test SETI pipelines, and checked against setigen, an outside injector."
author = "Ryan Clinton, independent researcher"
date = 2026-12-22
updated = 2026-12-22
subject = "radio"
based_on = ["https://seti.berkeley.edu/opendata"]
+++
**Status:** Published research: from the report [Comparing radio-signal searches on Breakthrough Listen data](../comparing-searches/), version 1.13, [doi:10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150). Independent research, not peer reviewed.

## Why plant signals at all

A search for narrowband technosignatures has no known real signal to test itself on. So the usual way to measure what a
pipeline can find is to plant synthetic signals in recordings and count how many come out the other end. Everything
SignalSearchYoke says about recovery, including its [comparison with turboSETI and BLISS](../turboseti-bliss-comparison/),
rests on such signals.

That makes the planting itself a thing to check. A signal put in the wrong place, scaled to the wrong noise or shaped to
suit one detector would make a comparison say what the injector built in, not what the pipelines do. This page is for
anyone building or testing a narrowband search, or reading a recovery rate and wanting to know what it rests on. The
numbers are from the published report, [Comparing radio-signal searches on Breakthrough Listen data](../comparing-searches/),
version 1.13 (doi:[10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150)), not formally peer reviewed, and
the protocols in the repository it rests on.

## How signals are planted

### Into real recordings, not simulated noise

The signals go into Breakthrough Listen's own high-resolution spectra from the Green Bank Telescope: channels of about
2.8 Hz, a whole ON-OFF cadence of three ON looks at the target, each followed by an OFF look elsewhere. Planting into real
data keeps the real noise, the receiver's band shape and the real interference, which is what a pipeline has to cope with.

### The grid of signals

Each block of frequency gets 110 signals, in the ON looks only, across 11 strengths (S_in 10 to 400) and five drift bins
up to 4 Hz/s (0 to 0.15, 0.15 to 0.5, 0.5 to 1, 1 to 2 and 2 to 4 Hz/s). The signals are about 26 kHz apart, so no two
are confused with each other. In the report's sessions that is 13,310 signals in 2017, 13,310 in 2016 and 7,040 in 2019.

Each signal appears in every ON look at the frequency its drift carries it to by that look's start, and in no OFF look:
what a steady transmitter at the target would do.

### Shaped as the sky makes them

A planted signal is a tone moving at its drift through each 18 s spectrum, its power spread over every channel it crosses
with the sinc² response of an FFT channel, at a random place within a channel
([measure.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/measure.py),
[seti.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/seti.md)). That matters: a tone drifting at
4 Hz/s smears across 26 channels in one spectrum, and a pipeline that sums one channel per spectrum loses most of it. A
planting that ignored the smear would hide exactly the difference being measured. (Breakthrough Listen's polyphase
filterbank has a flatter response than an FFT channel's sinc², so the loss between channels is, if anything,
overstated here; unverified.)

### Scaled to each look's noise

The strength S_in is the signal-to-noise a search would give if it collected all the signal's power in ideal noise.
What a real search gives is measured against it. Each look's signal is scaled to that look's own measured noise, so a
signal has the same S_in in every ON look.

That choice has a consequence the report states: this measures recovery at a **controlled signal-to-noise**, not of a
transmitter of fixed flux, whose signal-to-noise would vary from look to look as the noise does. Flux in Jy Hz on the
results pages is nominal, from an assumed system equivalent flux density (SEFD) of 10 Jy, measured at L and S band only.
At that SEFD, S_in 1 is about 0.69 Jy Hz.

The noise the planting scales to is measured by its own method, not the search's: differences between neighbouring
channels, which cancel the band's shape. On the 30 looks where both were compared, the planting's estimate over the
search's was 0.9999 at the median (0.993 to 1.001 across looks), so a signal's strength is not set by the detector it is
testing.

## What "found" means

A planted signal is **found** when a pipeline detects it in all three ON looks within ±6 Hz and ±0.05 Hz/s of where it was
planted. These are the tolerances of Margot et al. (2023). Every pipeline is scored the same way, against the same planted
signals.

### Where in the look a signal is scored

The published scoring compares a signal's frequency at the start of each look. But a fast drifting signal's frequency is
best measured near the middle of a look, so a small error in drift moves the frequency at the start by that error times
half the look. Scoring at the start counts some detected signals as missed.

The report scored the same blocks three ways. This search's recovery at S/N 10:

| session | as published | at mid-look | at mid-look, tolerances growing with drift |
|---|---|---|---|
| KIC8462852 (2017) | 8,706 | 9,115 | 9,775 |
| HIP17147 (2016) | 8,258 | 8,649 | 9,230 |
| NGC6946 (2019) | 4,702 | 4,923 | 5,264 |

Most of the difference is at 2 to 4 Hz/s. Scored the same ways, turboSETI gained less: over the three sessions this search
found 5.15 times as many signals as turboSETI under the published scoring, 5.29 times at mid-look and 5.57 times with the
growing tolerances. No frozen verdict uses these scorings.

### Can a wider tolerance credit a signal that was not there?

A wider tolerance could credit a signal with an event that was in the data anyway. So each signal's place was tested
against the unplanted block's own events, under all three scorings at S/N 10 and 30, at the signal and at eight places
shifted by 1.5 to 12 kHz: **0 matches in 201,960 tests at the signals and 0 in 1,615,680 shifted**. The test does find a
match where there is one: a signal placed on an unplanted event matched it in 150 of 243 cases. Its limits: it is of this
search's events, not turboSETI's, and it tests the unplanted background, not an event a planted signal itself creates
beside the true one.

## Checks of the planting

Four checks were made of the planting itself, separately, for both this search and turboSETI, at S/N 10 and 30. Each
compares the planting as used with a version closer to how a real signal reaches the telescope:

| check | what it compares | difference in recovery |
|---|---|---|
| A tone in synthetic voltages | a tone added to voltages before they are squared, as a receiver sees it, against power added to the spectra | at most 2 of 880 signals |
| Finer sampling | finer sampling of the drift within a spectrum | the same recoveries |
| The DC bin | signals crossing the receiver's DC bin planted before its blanking, as the sky's would be, against after | at most 2 of 96 |
| Fixed flux | one flux in all three ON looks against one S_in, on real blocks | at most 2 of 880 |

The differences are a few signals at most, and do not change one pipeline against the other. Only 8 planted signals in
all three sessions cross a DC bin at all.

The DC channel has a wrinkle of its own. turboSETI overwrites the middle channel of what it is given with its neighbours'
mean, so it alone loses a channel there. Planted signals crossing that channel in any ON look were 2, 4 and 2 of the three
sessions' signals; turboSETI found none of the 8, this search 3 at S/N 10 and 1 at 30
([method-turboseti.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method-turboseti.md)). Nothing
suggests it matters to the comparison.

## An injector this project did not write: setigen

The checks above test the planting against variations of itself. They cannot rule out that this project's method suits
its own search better than turboSETI, for example through its channel response or how it sets strength from each
channel's noise. The test for that is to plant the same signals with an injector written by someone else, and see
whether the gap between the pipelines changes. The protocol was fixed on 24 November 2026 and committed before the first
block was run ([independent-injection.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/independent-injection.md)).

### What was run

- **setigen 2.7.0** (Brzycki et al. 2022) planted the matched run's own 110 signals a block, with the same seed, so the
  same places, drifts and strengths, in 16 blocks of the 2017 session (8 crowded, 8 clean, drawn by class alone): 1,760
  signals.
- setigen planted each with a constant drift path, constant intensity and a sinc² profile two channels wide, its strength
  set by setigen's own S/N.
- Both pipelines were run and scored exactly as in the main comparison.
- **The measure, fixed beforehand:** this search's share found minus turboSETI's with this project's planting, minus the
  same with setigen's, paired by block, with a 95% interval over blocks resampled. If the lower end were above 0, this
  project's planting would favour this search, and the report would have to say by how much.

### A fault found, and how it was handled

The first run found almost no signal drifting faster than 1 Hz/s under setigen's planting, for either pipeline. The cause:
by default setigen puts each spectrum's tone where it is at the spectrum's start, and does not spread it over the
channels it crosses while the spectrum is taken. A real tone integrated over a spectrum is centred half a spectrum later,
and both pipelines are scored against that centre within 6 Hz. setigen's tones were therefore drift × 9.1 s away from it,
which is 18 Hz at 2 Hz/s.

It was measured on synthetic data: one tone drifting at 2 Hz/s in an empty frame lay 0.0 Hz from the start-of-spectrum
path with setigen's default, 16.3 Hz with its Doppler smearing, and 18.3 Hz with this project's planting. So setigen was
run again with its own Doppler smearing turned on, and nothing else changed. The first run, which gave a difference of
+0.317 (+0.304 to +0.332), is kept and reported.

Because that change was made after a result was seen, a **second draw** of 16 other blocks was fixed in the protocol,
with its seed, before it ran. Both draws come from one observation, so a **third draw**, of 16 blocks of the 2016 session,
whose band is crowded with satellite signals, was also fixed before it ran.

### The result

| S/N | draw | planting | this search | turboSETI | of | difference (95% interval) |
|---|---|---|---|---|---|---|
| 10 | first, 2017 | this project's | 1,156 | 228 | 1,760 | −0.034 (−0.049 to −0.020) |
| 10 | first, 2017 | setigen's | 1,355 | 367 | 1,760 | |
| 10 | second, 2017 | this project's | 1,180 | 217 | 1,760 | −0.035 (−0.054 to −0.013) |
| 10 | second, 2017 | setigen's | 1,385 | 361 | 1,760 | |
| 10 | third, 2016 | this project's | 1,105 | 221 | 1,760 | −0.055 (−0.081 to −0.030) |
| 10 | third, 2016 | setigen's | 1,331 | 351 | 1,760 | |
| 30 | first, 2017 | this project's | 605 | 54 | 1,760 | −0.105 (−0.118 to −0.092) |
| 30 | first, 2017 | setigen's | 859 | 123 | 1,760 | |
| 30 | second, 2017 | this project's | 599 | 53 | 1,760 | −0.136 (−0.177 to −0.105) |
| 30 | second, 2017 | setigen's | 903 | 117 | 1,760 | |
| 30 | third, 2016 | this project's | 584 | 61 | 1,760 | −0.122 (−0.144 to −0.101) |
| 30 | third, 2016 | setigen's | 853 | 115 | 1,760 | |

In every draw, by the reading fixed beforehand, **it is not shown that this project's planting favours this search**. The
gap in share is wider with setigen's planting, though the ratio is smaller (3.69 against 5.07 in the first draw at
S/N 10): setigen's signals were found more often by both pipelines, which is expected, since its S/N is set from its own
estimate of the noise. The question was only ever the gap, not the absolute counts.

The planting through setigen was itself tested on synthetic noise
([tests/test_setigen_plant.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tests/test_setigen_plant.py)):
with smearing on, each spectrum's centre sits within 2.5 Hz of the spectrum's middle. One limit was found: setigen's sinc²
profile is cut at its first zeros by default, so its fast signals are about 9% weaker than their nominal strength. Both
pipelines get the same spectra, so the comparison stands.

## Injection beyond recovery: would the checks keep a real signal?

Planting answers a second question too. Four real cadences of other targets gave 1,187 candidates at S/N 10 and over,
and this search's checks against interference called every one of them interference or likely interference. That zero means little if the checks
would also explain away a real signal in the same data. So, by a protocol fixed beforehand
([control-injection.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/control-injection.md)), 3,520
signals were planted in the ON looks of 32 blocks of those cadences and put through the search, the cadence test and the
checks as they were:

| blocks | signals counted | candidates | left unexplained | unexplained among candidates (95% over blocks) |
|---|---|---|---|---|
| complete | 1,760 | 605 | 447 | 0.74 (0.56 to 0.90) |
| at the hit limit | 1,760 | 421 | 86 | 0.20 (0.05 to 0.38) |
| all | 3,520 | 1,026 | 533 | 0.52 (0.36 to 0.67) |

So the checks kept planted signals in complete blocks, and were not shown to keep them in crowded blocks at the hit
limit, which lie mostly in listed interference bands. The check cited most against the planted candidates not kept was
known interference bands (401 times). That finding led to a version of the checks that treats a listed band as context
rather than a sign, tested on four new cadences and adopted by a rule fixed before they were read. Injection here
measured the cost of a rule, and the rule changed. More on [radio interference and false candidates](../radio-interference/).

## What injection can and cannot tell you

**It can tell you** how many signals of a given strength and drift a pipeline recovers in real data at a given cut,
whether two pipelines differ on the same signals and whether that survives a change of injector, what a rule of the
checks costs, and where signals are lost, stage by stage. For example, of 28 planted signals BLISS found at S/N 10 and
this search raised no candidate for, 17 were found strongly in all three ON looks and then called interference because
one OFF look reached S/N 6 to 8 along the track: low-level OFF evidence consistent with noise, since 0.66% of 10,000
random unplanted tracks reach 6.

**It cannot tell you:**

- **How a real transmitter would fare.** Planted tones are clean, steady and drift in straight lines within ±4 Hz/s.
  No pulsed or broadband signals were planted, and real transmitters need not behave like these.
- **Sensitivity in physical units.** The signals are scaled to each look's noise, not to a fixed flux, and the flux scale
  is nominal. A count of signals found is not a sensitivity: 5.57 times as many found does not mean signals 5.57 times
  weaker are found.
- **Anything beyond the sessions tested.** Three sessions from one telescope, one recording pipeline. The setigen test
  used one session's blocks in two draws and another session's in a third: separate blocks, not many observations.
- **Close pairs.** The planted grid keeps its signals apart, so the recovery tables leave out a signal close beside a
  stronger one. In a separate test, 42% of such second signals at fast drift were lost
  ([method.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/method.md)).
- **That the planting has no bias at all.** setigen showed no sign that this project's planting favours its own search,
  in three draws. That is evidence against one bias, measured by its effect on the gap between two pipelines, not a proof
  that the planting is perfect.

## What you can check

- The protocols, each fixed before it ran, with every change after logged:
  [independent-injection.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/independent-injection.md),
  [control-injection.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/control-injection.md),
  [end-to-end.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/end-to-end.md).
- The code: this project's planting in [measure.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/measure.py)
  and [matched.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/matched.py), setigen's in
  [tools/setigen_plant.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/setigen_plant.py), the setigen
  experiment in [tools/independent_injection.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/independent_injection.py),
  and the planting in real control cadences in [tools/control_injection.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/control_injection.py).
- The report: [Comparing radio-signal searches](../comparing-searches/), and how the pipelines compare:
  [turboSETI vs BLISS](../turboseti-bliss-comparison/).
- The rest of the project: [the SignalSearch front page](../).

## Data you can use

The Zenodo record of version 1.13, <https://zenodo.org/records/24709150>, holds the report, the source at the commit it
was made from (`f988bf9`), a guide to reproducing it, and an evidence package of 261,787,668 bytes zipped (about 1.3 GB
unpacked) with every record the published numbers are made from:

- each block's record in `matched/`, one folder for each session: its planted signals, every pipeline's outcome on each,
  and the wrong-choice candidates;
- the setigen experiment's records, all three draws and the first run, in `analysis/independent_injection/`;
- the checks of the planting (`analysis/injection_voltage.json`, `injection_substeps.json`, `injection_dc.json`,
  `injection_flux.json`, `injection_power.json`) and the scoring at the middle of the look (`analysis/midlook/`);
- a consistent copy of the hit store, whose `injections` table holds planted signals and their outcomes.

The raw spectra are not in it: they stay in Breakthrough Listen's archive, and the records name each file's URL. A
manifest gives every record's SHA-256 and size. With the package unpacked, the setigen tables are made again from the
records alone with `python tools/independent_injection.py tables` (and `--draw 2`, `--draw 3`), as the
[reproducing guide](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/reproducing-results.md) says.

The Zenodo records are under the Creative Commons Attribution 4.0 licence (CC BY 4.0): reuse them with credit to the record.

## How to cite this page

Clinton, R. (2026). Synthetic signal injection for testing SETI pipelines: planting signals in Breakthrough Listen data,
checked with setigen. SignalSearchYoke, ryanclinton.uk. <https://ryanclinton.uk/astro/signalsearch/injecting-signals/>
(first published 22 December 2026).

For the results themselves, cite the report: Clinton, R. (2026). Comparing radio-signal searches on Breakthrough Listen
data (Version 1.13). Zenodo. <https://doi.org/10.5281/zenodo.24709150>


Every version of this page's source, with its date: [its history on GitHub](https://github.com/Ryan-Clinton/SignalSearchYoke/commits/main/docs/site/injecting-signals.md). The GitHub links on this page follow the current version; a published report's own commit and tag are in [reproducing the research](../reproducing-the-research/).

## References

- Lebofsky, M. et al. 2019, PASP 131, 124505: The Breakthrough Listen search for intelligent life: public data, formats,
  reduction and archiving. The data: the Breakthrough Listen Open Data Archive, <https://seti.berkeley.edu/opendata>.
- Margot, J.-L. et al. 2023, AJ 166, 206: A search for technosignatures around 11,680 stars with the Green Bank Telescope
  at 1.15-1.73 GHz. [doi:10.3847/1538-3881/acfda4](https://doi.org/10.3847/1538-3881/acfda4) (the ±6 Hz, ±0.05 Hz/s
  tolerances).
- Brzycki et al. 2022: setigen, version 2.7.0, <https://github.com/bbrzycki/setigen>.
- Enriquez, J. E. et al. 2017, ApJ 849, 104: The Breakthrough Listen search for intelligent life: 1.1-1.9 GHz observations
  of 692 nearby stars (turboSETI's method).
- turboSETI, version 2.3.2: <https://github.com/UCBerkeleySETI/turbo_seti>
- BLISS, commit 2b98afe: <https://github.com/UCBerkeleySETI/bliss>
