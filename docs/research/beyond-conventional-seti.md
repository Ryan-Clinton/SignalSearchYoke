# Beyond the conventional search: assumptions, and hypotheses that test them

Written 4 December 2026. The project's aim from the start has been to find
or test something the field has not, not to repeat it: on 11 November that
is why the old, untested proposals were looked for
([chatgpt_deep-research-report.md](chatgpt_deep-research-report.md), the
Cordes, Lazio & Sagan paper among them). The weeks since built a
narrowband search that holds its own against turboSETI and BLISS on the
same data ([comparable.md](../comparable.md)), and an evaluator for new
cadence tests ([ai-discovery-tools.md](ai-discovery-tools.md)). Both follow
the field's formula: a steady narrowband tone, drifting in a straight line,
present in the ON looks and absent from the OFF looks. This document is
about the formula itself.

Nothing here is a result. Every "untried" below means "not found in the
literature checked on 4 December 2026" (sources at the end, each read at
its source); it is a claim to be disproved, not a priority.

## The assumptions, and which are physics

| Assumption | Physics or practice | Comment |
|---|---|---|
| The signal is narrowband | practice, with a physical argument | Narrow tones concentrate power and are not made by known natural sources; efficient communication is spread, and spread signals look like noise in power spectra |
| Its drift is linear over the observation | practice | Holds within a 5-minute look; across a 30-minute cadence Earth's rotation alone bends the track (H1). The curve is usually discarded as noise in the fit |
| It is in the ON looks and not the OFF | practice | The cadence is the only localisation test in use. It throws away anything in an OFF look, including sky sources seen in sidelobes, and anything present in only one look |
| It persists across the cadence | practice | Scintillation (Cordes, Lazio & Sagan 1997), a rotating planet or a sweeping beam all make real signals intermittent |
| Each event stands on its own | practice | Hits are judged one at a time; relations between hits (a shared Doppler law, a population) are used only to dismiss a candidate after the fact (blc1) |
| Power (S/N) is the evidence | practice, forced by the archive | Breakthrough Listen kept power spectra and deleted most voltages, so phase and modulation tests (cyclostationarity) mostly cannot be run on the public data |
| Communication is the purpose | not physics | Leakage (radar, navigation) is unintended, intermittent and not built to be found |

The rows marked practice are where the hypotheses below come from.

## What has been done (checked)

- **Machine learning on spectrograms**: Ma et al. 2023 (820 stars, 8
  signals of interest, none re-detected). Narrowband, drifting, ON-OFF.
- **Unsupervised clustering of hits**: GLOBULAR (Jacobson-Bell et al. 2025)
  cut false-positive events from 288 to 2, but injected true events from 86
  to 69: it is an interference filter, and it loses real signals.
- **Anomaly detection by spectrogram similarity**: Pardo et al. 2025, about
  10^11 spectrograms, about 20,000 inspected, none surviving.
- **A low-complexity statistic over the GBT archive**: Painter et al.
  (arXiv 2412.05786), 6,630 cadences, block kurtosis; still narrowband and
  drifting, despite being described elsewhere as morphology-free.
- **Periodic pulses**: BLIPSS (Suresh et al. 2023), channel-wide pulses,
  periods 11-100 s, no drift search.
- **Search completeness**: Wright, Kanodia & Lubar 2018 (the haystack);
  UCLA's injection-recovery (Margot et al. 2023).
- **Scintillation**: Cordes, Lazio & Sagan 1997; Brzycki et al. 2023, who
  find the observable range is timescales of about 10-100 s, along lines of
  sight deep in the Galaxy; nearby stars give long timescales.
- **Drift as physics**: Sheikh et al. 2019 (the maximum drift), Li et al.
  2023 (the drift distribution of exoplanets), Li et al. 2022 (drift curves
  over long observations); the blc1 analysis (Sheikh et al. 2021) compared
  its drift with Proxima's expected one and searched for tones drifting in
  proportion to it.
- **Autocorrelation and cyclostationary ideas**: Harp et al. 2018 (an ATA
  autocorrelation search, needs voltages); Morrison 2012 (proposed).

Anomaly detection, clustering, periodicity, machine learning and nonlinear
drift are therefore not new in themselves. What follows is narrower.

## Hypotheses

Each with what it challenges, the closest work, what might be new, the case
against, a prediction that can fail, the data, the smallest experiment and
when to stop.

### H1. Localising a signal by its curvature, not by the OFF looks

**Proposition.** A transmitter fixed on the sky is seen from a rotating
Earth, so its drift changes across the cadence by an amount set by the
target's position, the telescope's site and the time. Computed here for
the 2017 KIC 8462852 cadence at 1.84 GHz: Earth's rotation gives a drift of
+0.082 to +0.091 Hz/s across the six looks, changing by about 0.01 Hz/s in
27 minutes, which bends the track about 7 Hz (2.5 channels) away from a
straight line over the cadence. A transmitter on the ground has none of
that; a satellite has its own, unrelated to the target.

**Challenges:** the ON-OFF cadence as the only test of where a signal comes
from.

**Closest work:** the blc1 analysis did this once, by eye, for one signal
(its drift did not match Proxima's); Li et al. 2022 predict drift curves
over hours. **Not found:** a test that predicts the cadence-wide curve for
the target and scores every candidate against it, with a stated power.

**Might be new:** a localisation test that works on signals the cadence
throws away (present in an OFF look through a sidelobe, or in one ON look
only), and a second, independent test on those it keeps.

**Against:** the transmitter's own planet adds curvature of its own, of the
same order for an Earth-like rotation and unknown in sign, so the test can
reject (wrong curvature for any plausible source frame) more easily than it
can confirm; 7 Hz over 27 minutes needs strong signals; local oscillators
drift nonlinearly too.

**Prediction:** planted sky-fixed signals show the predicted curvature
within their measured error; strong ground interference in the 2016 and
2017 sessions clusters at zero curvature, apart from the prediction.

**Data:** the cached blocks and the hit store, as they are.

**Smallest experiment:** plant curved tracks (setigen, already used here)
to measure the curvature error against S/N; then measure the curvature of
every strong multi-look event in the two sessions and plot it against the
prediction. **Stop if** the error at S/N 30 exceeds about 5 Hz, or the
interference fills the predicted region.

### H2. One source, many tones: a blind search for a shared Doppler law

**Proposition.** Every tone from one transmitter shares one fractional
drift (drift divided by frequency), because the acceleration is common to
all of them. A group of hits at unrelated frequencies with one fractional
drift is one source; with H1, that common value should also carry Earth's
predicted term for the target.

**Challenges:** events judged one at a time.

**Closest work:** the blc1 analysis searched for tones in proportion to
blc1 (111 found, all rejected for being in OFF looks), seeded by that one
candidate and used to prove interference. **Not found:** a blind,
catalogue-wide search for such groups with a false-match statistic, or
their use as evidence for a sky source.

**Against:** satellites and intermodulation products share a Doppler law
too (that is how blc1 was explained); crowded sessions make chance groups
common; drift is poorly measured at low S/N.

**Prediction:** in our sessions the groups found are interference
families, with fractional drifts unlike the target's prediction; planted
multi-tone sources are recovered as groups at their planted value, at a
measured false-group rate in frequency-shuffled controls.

**Data:** the hit store (every hit's frequency and drift, every look).

**Smallest experiment:** the histogram of fractional drift over all hits of
one look, against shuffled controls, in 2016 and 2017. **Stop if** chance
groups dominate at the drift precision available.

### H3. Signals seen once: the Sagan case, with the numbers

**Proposition** (Cordes, Lazio & Sagan 1997): scintillation, a rotating
planet or a sweeping beam make a steady transmitter look intermittent, so
"seen once" is not "not there".

**Challenges:** persistence across the cadence.

**Closest work:** the 1997 paper; Brzycki et al. 2023 (scintillation
within a scan); Gray 2020 (planetary days). **Not found:** one model
joining scintillation with rotation or beam sweep into a probability that
a one-look event repeats, used to design a search.

**Against, and it is strong for our targets:** at 1-3 GHz the
scintillation timescale for stars within a few hundred parsecs is long,
likely longer than the cadence, so within a cadence a scintillating signal
is steady; only separate sessions sample it. A one-look event is in an ON
look by chance half the time, so it carries almost no cadence evidence. A
transmitter on an orbiting planet moves kHz between sessions, so a repeat
is not in the same channel.

**Prediction:** the timescale computed for each target (NE2001 or YMW16)
says whether intermittency within a cadence is possible at all.

**Data:** the 389 one-look events already kept; targets with several
sessions.

**Smallest experiment:** compute the timescale and decorrelation bandwidth
for the targets held (pygedm, in WSL). **Stop if** no target has
timescales under the cadence and none has repeat sessions.

### H4. Where nobody has looked: the processing's blind spots, measured

**Proposition.** The archive's processing erases parts of signal space:
coarse-channel edges and their roll-off, the blanked DC bin of each coarse
channel, the drift cap, and hits hidden next to stronger ones. Their sum,
as a share of frequency x drift x S/N, has not been published as one
number.

**Challenges:** that a null result covers the band it claims.

**Closest work:** each piece is known (the data paper, Choza et al. 2024,
Pinchuk et al. 2019, UCLA's 94% recovery); Wright et al. 2018 counts the
haystack, not what processing removes from it.

**Against:** an engineering measurement more than a discovery; parts may
be in Breakthrough Listen's own notes.

**Prediction:** a measured share of each session's signal space where
recovery falls below half, with crowding the largest term in 2016.

**Data and experiment:** the injection framework, planting by coarse-channel
position, drift beyond the cap and distance from strong hits. Cheap: the
blocks are cached. **Stop if** the total is under a few per cent.

### H5. Spread signals found by their edges, not their peak

**Proposition.** Efficient communication spreads its power and looks like
noise; what still shows in power spectra is the occupied band's shape (flat
top, sharp edges) and its motion (the edges drifting together with a
Doppler law, H2).

**Challenges:** narrowband.

**Closest work:** 2026 broadband frameworks (Garrett, Zuckerman, Croft)
work on continuum images, pulses or autocorrelation. **Not found:** edge
detection of flat-topped bands moving together in power spectra.

**Against:** terrestrial digital signals have exactly this shape (they
must then be in the OFF looks too, which the cadence can test); at 2.79 Hz
resolution a band of kHz or more is spread over many channels with little
S/N each; the mid-resolution product suits it better.

**Prediction:** planted spread signals of a given width and power are found
by an edge statistic below the level at which their channel S/N would make
a hit.

**Smallest experiment:** plant flat-topped bands (setigen) in cached
blocks; compare an edge statistic with the hit search. **Stop if** the edge
statistic is no more sensitive than summing the band's channels.

## What the data here can and cannot test

| | Data |
|---|---|
| H1, H2, H4 | the cached blocks and the hit store, now |
| H3 | the hit store, plus a galactic electron-density model run in WSL |
| H5 | the cached blocks; better with the mid-resolution product |
| Modulation, phase, cyclostationarity | voltages, which the public archive mostly lacks |

## How the reasoning is done

Each hypothesis is put to more than one model independently (this brief,
unchanged), each asked to disprove its novelty and its physics before
anything is built. The evaluator and evolution loop
([ai-discovery-tools.md](ai-discovery-tools.md)) are kept for when a
hypothesis defines a signal or a test worth optimising: then it plants
that signal, not the textbook tone. They do not decide what is
investigated.

## Order

1. H1's numbers: the curvature error against S/N from planted signals, and
   the measured curvature of the sessions' strong events. Hours, with what
   is on disk.
2. H2's histogram over the hit store.
3. H3's timescales for the targets held.
4. H4 and H5 as planting experiments, once 1-3 have said which questions
   are alive.

## Sources (read 4 December 2026)

- Cordes, Lazio & Sagan 1997, ApJ 487, 782: https://arxiv.org/abs/astro-ph/9707039
- Brzycki et al. 2023, ApJ 952, 46: https://arxiv.org/abs/2307.08793
- Gray 2020, IJA 19, 299: https://arxiv.org/abs/2109.06175
- Ma et al. 2023, Nature Astronomy 7, 492: https://arxiv.org/abs/2301.12670
- Jacobson-Bell et al. 2025 (GLOBULAR), AJ 169, 206: https://arxiv.org/abs/2411.16556
- Pardo et al. 2025: https://arxiv.org/abs/2505.03927
- Painter et al.: https://arxiv.org/abs/2412.05786
- Suresh et al. 2023 (BLIPSS), AJ 165, 255: https://arxiv.org/abs/2305.18527
- Wright, Kanodia & Lubar 2018, AJ 156, 260: https://arxiv.org/abs/1809.07252
- Margot et al. 2023: https://arxiv.org/abs/2308.02712
- Sheikh et al. 2021 (blc1 verification): https://arxiv.org/abs/2111.06350
- Sheikh et al. 2019 (maximum drift): https://arxiv.org/abs/1910.01148
- Li et al. 2023 (drift distribution): https://arxiv.org/abs/2311.01427
- Li et al. 2022 (long-term drift): https://arxiv.org/abs/2208.02511
- Choza et al. 2024: https://arxiv.org/abs/2312.03943
- Harp et al. 2018, ApJ 869, 66: https://arxiv.org/abs/1506.00055
- Garrett 2026 (broadband): https://arxiv.org/abs/2605.10212
- Croft 2026 (wideband, VLASS): https://arxiv.org/abs/2611.31943
