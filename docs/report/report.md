# Comparing radio-signal searches on Breakthrough Listen data

Ryan Clinton. Version 1.14, 2026-12-08.

## Summary

**How this was made.** I am an experienced IT infrastructure engineer and independent software developer specialising in AI-assisted software engineering and research. I have conceived and directed the development of multiple complex software projects spanning automated astronomical imaging, radio-signal detection, astronomical discovery, cybersecurity and data analysis.

My expertise lies in directing and coordinating AI systems to undertake complex technical work, establishing development and quality assurance frameworks, challenging outputs, conducting cross-model technical reviews and translating ambitious concepts into functioning software.

Most of the work, including the code, analysis and report, was undertaken by AI tools (Claude and ChatGPT) under my direction. I retain responsibility for the project's objectives, strategic direction, development standards, quality assurance and publication decisions.

Whilst I have extensive practical expertise in AI-assisted development, I am not a professionally trained astrophysicist and do not have the specialist expertise to independently assess the scientific methodology. This work has undergone extensive AI-assisted technical review and reproducibility testing but has not been formally peer reviewed.

This report compares a narrowband radio-signal search (SignalSearchYoke) with two published pipelines, turboSETI and BLISS, on recorded Breakthrough Listen observations from the Green Bank Telescope, by planting synthetic signals in the data (13,310 in the 2017 session, 13,310 in the 2016 one, 7,040 in the 2019 one) and counting how many each pipeline found, and how many false candidates each raised, on the same blocks.

On a 2017 session (KIC8462852), at the cut where each pipeline's measured false-candidate rate is at most 0.1 a block (a point estimate; each 95% interval reaches above it, and the cuts were chosen on the blocks they were judged on), this search found 4,520 of the 13,310 signals in all three ON looks, turboSETI 442. BLISS run as its own pipeline (its GPU hits and its event stage) never reached that false-candidate rate at any cut tested. BLISS's own hits put through this search's ON/OFF test did reach it, and found 4,048.

On a second session, fixed in advance (HIP17147, 2016), this search again found far more than turboSETI (4,337 against 417), but both pipelines **failed** the false-candidate limit set beforehand: 39.1 and 1.27 a block against 0.1, almost all of this search's in known satellite bands. That failure is part of the result.

On a third session, chosen by a rule from the archive's metadata and fixed in advance (NGC6946, a galaxy, at C band in 2019), every criterion fixed beforehand was met at its point estimate: this search found 2,404 of 7,040 signals against turboSETI's 247, and neither raised a false candidate. That band was quiet (3 of 64 blocks crowded), and 64 blocks leave the rates' intervals reaching 0.12, above the limit.

These are three sessions from one telescope. They do not show better sensitivity in general.

Both pipelines' candidates were put through the same checks (version 6) on blocks drawn for it, each pipeline at the cut where the checks leave at most 0.1 false candidates a block: in the 2017 session, this search's lead survives the same checks, +0.285 (0.230 to 0.335) of the planted signals; in the 2016 session, no matched cut for this search: its false candidates left never reach 0.1 a block. That rate is a target for each pipeline's measured rate, not evidence that the two underlying rates are equal. A first run had faults in its tool and supports no conclusion; the draw given here was fixed after they were found and before it ran. The checks, and the hits they read, are this project's.

At Parkes, in two cadences of 2017 at 2.7 to 3.4 GHz drawn by a seed fixed beforehand, both pipelines through the same checks by the same protocol read, in each cadence apart, that this search's lead survives the same checks: by +0.305 of the planted signals in HIP23452 (95% interval 0.290 to 0.319) and +0.392 in HIP1599 (0.356 to 0.423). No candidate of either real cadence is left unexplained in their 478 blocks searched whole.

Planted instead by setigen, an injector this project did not write, the same 1,760 signals in 16 blocks of the 2017 session were found 1,355 times by this search and 367 by turboSETI at S/N 10, against 1,156 and 228 with this project's planting. The gap between them in share found was 0.034 wider with setigen's planting (0.020 to 0.049), so it is not shown that this project's planting favours this search. A second draw of 16 other blocks, fixed before it ran, gave a gap 0.035 wider (0.013 to 0.054). A third, of 16 blocks of the 2016 session, gave a gap 0.055 wider (0.030 to 0.081).

Four real cadences of other targets, chosen by a rule fixed beforehand and searched whole, gave 0.029 to 0.31 false candidates a block at S/N 30 (0.125 over all four, bunched in 18 of 1,267 blocks), and the checks left none unexplained. Signals planted in the same cadences show the checks keeping most real-looking signals in complete blocks, but not in blocks at the hit limit, which lie mostly in listed interference bands. Four more cadences chosen by the same rule (control C) gave 0.076 false candidates a block at S/N 30, none left unexplained by the checks in force; there a version of the checks that treats a listed interference band as context, not a sign, kept more of the planted signals and left one real candidate unexplained in 1,267 blocks, and is adopted by the rule fixed before control C was read.

## The question

Searches for narrowband technosignatures look for a tone drifting steadily in frequency that appears when the telescope points at the target (ON) and disappears when it points away (OFF). Two things decide how good a search is: how many real signals it finds, and how many interference signals it wrongly keeps. A pipeline can always find more by keeping more, so the fair comparison is how many planted signals each finds at the same rate of false candidates.

## Method

- **Data.** Breakthrough Listen's high-resolution spectra (about 2.8 Hz channels) of a whole ON-OFF cadence: three ON looks at the target, each followed by an OFF look elsewhere. In 2017 and 2016, 121 blocks of frequency of each session, 61 crowded with interference and 60 clean, chosen at random within each class; in 2019 all of the session's 64. The false-candidate rates weight each class by its share of the session's blocks; the recovery counts are of the blocks measured, and are also given weighted to the session below.
- **Planted signals.** 110 a block, in the ON looks only, across 11 strengths (S_in 10 to 400, the signal-to-noise a search would give collecting all its power in ideal noise) and five drift bins up to 4 Hz/s. Each look's signal is scaled to that look's own measured noise, so a signal has the same S_in in every ON look: this measures recovery at a controlled signal-to-noise, not of a transmitter of fixed flux whose signal-to-noise would vary from look to look.
- **The planting, checked** (separately, both pipelines, recovery at SNR 10 and 30): a tone added to synthetic voltages before they are squared, as a receiver sees it, against power added to the spectra (at most 2 of 880 signals apart); finer sampling of the drift within a spectrum (the same recoveries); signals crossing the DC bin planted before its blanking, as the sky's would be, against after (at most 2 of 96; only 8 planted signals in all three sessions cross a DC bin); and one flux in all three ON looks against one S_in, on real blocks (at most 2 of 880). The differences are a few signals at most and do not change one pipeline against the other. Flux in Jy Hz on the results pages is nominal, from an assumed SEFD of 10 Jy measured at L and S band only.
- **Found** means detected in all three ON looks within ±6 Hz and ±0.05 Hz/s of the planted signal (the tolerances of Margot et al. 2023).
- **False candidates** are counted by running each pipeline with the wrong looks called ON: the 19 other ways of choosing three of the six looks. Anything a pipeline keeps under a wrong choice is interference or noise. Candidates sharing a hit count once. This is a wrong-cadence control rate, not a calibrated false-alarm probability: the telescope's pointings were not assigned at random, the looks share their interference, and a wrong choice's looks are put in ON, OFF order, not in time order. How well it predicts false candidates in real cadences has not been measured.
- **Matched comparison.** Each pipeline's cut (its signal-to-noise threshold) is set where it gives at most 0.1 false candidates a block, and recovery is compared there.
- **Pipelines.** turboSETI 2.3.2; BLISS at commit 2b98afe with its GPU backend and its own event stage; this search, which sums along every drift up to ±4 Hz/s with the smear removed, keeps hits from S/N 5 as shadow hits, and calls a candidate only when every ON look shows the signal and no OFF look does. Its candidate needs a hit at the cut in one ON look and the signal measured along its track in the others; turboSETI's needs a hit in each. So these are whole pipelines compared, detector and cadence test together; BLISS's hits through this search's test separate the two in part.
- **The second and third sessions** used criteria frozen before their data was read, with a fingerprint of the code checked at each stage; the third was chosen by a rule fixed beforehand, from the archive's metadata alone.

## Results: the 2017 session (KIC8462852, AGBT17A_999_68)

| pipeline | cut | false candidates a block (95% interval) | signals found of 13,310 |
|---|---|---|---|
| this search | 30 | 0.068 (0.023 to 0.13) | 4,520 |
| turboSETI | 30 | 0.049 (0 to 0.13) | 442 |
| BLISS's hits, this search's ON/OFF test | 30 | 0.052 (0.0065 to 0.12) | 4,048 |
| BLISS, its own pipeline | none reaches 0.1 | lowest 4.54 (at 100) | — |

At its tested cut, each matched pipeline's measured false rate is at or below 0.1 a block. These are point estimates, and they differ; each 95% interval reaches above 0.1, and the cuts were chosen on the same blocks they are judged on. The pipelines are matched on the measured rate against the target, not shown to lie below it. On the same 13,310 signals, this search and BLISS's hits through its test both found 3,829; this search alone 691, BLISS's hits alone 219. The difference, +0.035 of the signals (0.0261 to 0.0456, block bootstrap, 4000 draws, seed 2), holds for this session, these cuts and this signal grid.

![Share of planted signals found in all three ON looks, at each pipeline's matched cut, against signal strength, for each drift range.](recovery.svg)

*Figure 1. Share of the planted signals found in all three ON looks at each pipeline's matched cut, against signal strength (the eleven steps of the grid, evenly spaced), one panel per drift range (242 signals at each point). At each pipeline's cut its measured false rate is at or below 0.1 a block; the rates differ, and their 95% intervals reach above 0.1 (the table above).*

**Why BLISS's own pipeline has no matched cut.** One list of BLISS's hits at S/N 30 was given to each ON/OFF logic in the same run, first on the two blocks that carry most of its false candidates (35 and 129, chosen for that after the main result was seen), then on eight more chosen beforehand by seed, crowded and clean:

False candidates at S/N 30 (distinct, over the 19 wrong choices):

| block | BLISS's event stage | this search's test | this search's test, with shadow hits | this search's test, hits grouped at S/N 5 |
|---|---|---|---|---|
| 35 | 1,610 | 85 | 85 | 1 |
| 49 | 0 | 1 | 1 | 1 |
| 79 | 0 | 0 | 0 | 0 |
| 129 | 2,627 | 205 | 130 | 0 |
| 131 | 2 | 0 | 0 | 0 |
| 139 | 10 | 17 | 17 | 9 |
| 166 | 0 | 0 | 0 | 0 |
| 185 | 0 | 0 | 0 | 0 |
| 221 | 1 | 0 | 0 | 0 |
| 231 | 0 | 0 | 0 | 0 |

On blocks 35 and 129, with the hits the same, this search's test removes most of them: there BLISS's event stage is the larger cause. The rest come from BLISS grouping its hits at the higher cut; grouped at S/N 5 and cut afterwards, almost none are left. On the eight blocks chosen beforehand neither logic gives many (BLISS's event stage 13, this search's test 18, and 10 on the hits grouped at S/N 5), so the event stage's large share is confined to the most crowded blocks.

## Results: the 2016 session, fixed in advance (HIP17147, AGBT16A_999_192)

| criterion, frozen before the data was read | result |
|---|---|
| this search's false rate | **fails** |
| turboSETI's false rate | **fails** |
| this search's recovery above turboSETI's | **holds** |
| the pass's false rate | **fails** |
| the pass's curved recovery above production's | **holds** |
| the pass loses none of production's recoveries | **holds** |

The code changed after the freeze, once: independent.py, logged as a deviation at each of the 4 stages that ran on it (choose, measure, curved, verdict) and printed in the verdict. The reason logged: "choose read search_version from the blocks table, which holds none (it is the run's); the query now goes through store.done_blocks. Plumbing only: the block rule, seed 10 and the measuring code are unchanged." (data/step10/deviations.json).

At the frozen cut (30), this search raised 39.1 false candidates a block (13.6 to 69.2) and turboSETI 1.27 (0.268 to 2.8), against a limit of 0.1. Recovery held: 4,337 of 13,310 against 417; paired, +0.294 of the signals (0.284 to 0.304). A second pass for curved tracks, tested with it, found 2,769 of 7,260 curved signals against production's 389, losing none.

Looked at afterwards, not one of the criteria: nearly all of this search's false candidates lie in blocks overlapping known satellite bands (GNSS, Inmarsat). No band has been masked, and the test has not been changed, because that would be choosing the rule after seeing the result.

## Results: the 2019 session, chosen and fixed in advance (NGC6946, AGBT19B_999_104)

The session was chosen by a rule fixed before any listing was read: Breakthrough Listen's target list (Isaacson et al. 2017), telescopes and bands in a fixed order, the first session with a whole ON-OFF cadence and a file layout on which planted signals are recovered as on Green Bank's (checked on synthetic noise). No Parkes session qualified under the rule as written, but not for want of data: the rule named the product by file name (.0000.h5 or .0000.fil), and Breakthrough Listen's Parkes files of 2016 to 2018 are named otherwise (..._S_fine.h5 and ..._R_fine.h5), so it passed over 1,129 whole Parkes runs in the replies it saved. The rule was applied as written, so the choice stands; Parkes is evaluated separately, by its own protocol (below). This is Green Bank at C band, one recording node's 64 blocks, all measured. (A first run of the rule, on a shorter target list, found no session; the list was then extended once, before anything else was read.)

| criterion, frozen before the data was read | result |
|---|---|
| this search's false rate | **holds, its interval reaching above the limit** |
| turboSETI's false rate | **holds, its interval reaching above the limit** |
| this search's recovery above turboSETI's | **holds** |
| the pass's false rate | **holds, its interval reaching above the limit** |
| the pass's curved recovery above production's | **holds** |
| the pass loses none of production's recoveries | **holds** |

The code changed after the freeze, once: tools/turbo_curves.py, logged as a deviation at each of the stages that ran on it and printed in the verdict. The reason logged: "tools/turbo_curves.py sets a 4 GB floor on blimpy's load limit, which follows free memory: with another program holding the RAM, blimpy kept files on disk and turboSETI refused them (data shape (1,)); the data read and every hit are unchanged" (data/step12/deviations.json).

At the frozen cut (30), both pipelines raised 0 false candidates a block (95% interval 0 to 0.115), against a limit of 0.1: a rate of zero, but 64 blocks cannot show it below the limit. This search found 2,404 of 7,040 signals in all three ON looks, turboSETI 247. The curved pass found 1,621 of 3,840 curved signals against production's 265, losing 0. The band was quiet: 3 of 64 blocks crowded, against 184 of 304 in 2016.

## Recovery at every operating point

A single cut does not give one ratio between the pipelines. For each session, the same planted signals at the frozen cut (30 each), the published one (10 each) and each pipeline's matched cut (step 4's rule: the lowest tested cut from which the false-candidate rate's point estimate stays at most 0.1 at every higher cut). Supplementary and exploratory: the frozen verdicts above are unchanged.

| session | operating point | cuts (this search, turboSETI) | found in the sample | false a block | paired difference in the sample | weighted to the session |
|---|---|---|---|---|---|---|
| KIC8462852 | frozen (30 each) | 30, 30 | 4,520 against 442 of 13,310 | 0.0682, 0.0487 | +0.306 (0.301 to 0.311) | 34.4% against 3.5%, +0.309 (0.305 to 0.314) |
| KIC8462852 | published (10 each) | 10, 10 | 8,706 against 1,709 of 13,310 | 3.3, 0.286 | +0.526 (0.514 to 0.536) | 66.5% against 13.0%, +0.535 (0.528 to 0.541) |
| KIC8462852 | matched (step 4's rule) | 30, 30 | 4,520 against 442 of 13,310 | 0.0682, 0.0487 | +0.306 (0.301 to 0.311) | 34.4% against 3.5%, +0.309 (0.305 to 0.314) |
| HIP17147 | frozen (30 each) | 30, 30 | 4,337 against 417 of 13,310 | 39.1, 1.27 | +0.294 (0.284 to 0.304) | 32.0% against 3.0%, +0.290 (0.278 to 0.301) |
| HIP17147 | published (10 each) | 10, 10 | 8,258 against 1,550 of 13,310 | 107, 1.95 | +0.504 (0.485 to 0.521) | 60.9% against 11.3%, +0.496 (0.474 to 0.515) |
| HIP17147 | matched (step 4's rule) | — | no matched cut for this search | | | |
| NGC6946 | frozen (30 each) | 30, 30 | 2,404 against 247 of 7,040 | 0, 0 | +0.306 (0.302 to 0.311) | 34.2% against 3.5%, +0.306 (0.302 to 0.311) |
| NGC6946 | published (10 each) | 10, 10 | 4,702 against 952 of 7,040 | 0, 0 | +0.533 (0.525 to 0.54) | 66.8% against 13.5%, +0.533 (0.525 to 0.541) |
| NGC6946 | matched (step 4's rule) | 8, 5 | 5,049 against 1,714 of 7,040 | 0.0156, 0 | +0.474 (0.466 to 0.481) | 71.7% against 24.3%, +0.474 (0.466 to 0.482) |

The sample's crowded blocks against the session's: KIC8462852 61 of 121 against 61 of 308; HIP17147 61 of 121 against 184 of 304; NGC6946 3 of 64 against 3 of 64. Weighting each class by its share of the session (bootstrap over blocks within each class) moves the difference by at most 0.009, so no conclusion here rests on how the blocks were sampled. The paired difference in the sample has a bootstrap over blocks; resampling instead whole windows of four consecutive blocks of the session (block numbers, gaps of unmeasured blocks kept) barely widens it, but that tests only correlation between neighbouring blocks, and windows of sixteen leave too few windows (20 or fewer) for an interval (all in the record).

At the lower cuts the ratio falls (about ten times as many found at 30 each, about three times at the matched cuts in 2019) while the difference in share grows. In 2016 no tested cut of this search reached the rate.

## Limitations

- Three observing sessions at Green Bank, one recording pipeline; at Parkes, two cadences of 2017 in one band (2.7 to 3.4 GHz), through the same checks (below). Nothing here speaks for Parkes' other bands, MeerKAT or another receiver.
- Steady drifts within ±4 Hz/s, plus one experiment with curved tracks; no pulsed or broadband signals.
- The 2017 session's cuts were chosen on the same blocks they were judged on. The 2016 and 2019 sessions were fixed in advance: in 2016 both false rates failed, in a band crowded with satellite signals; in 2019 every criterion held, in a quiet band where the rate's interval still reaches above the limit.
- BLISS's hits through this search's test, and the same-hit control, are combinations of two pipelines, designed after the main result was seen.
- Of the planted signals BLISS finds at S/N 10 and this search raises no candidate for, 28 were traced stage by stage. 17 are found strongly in all three ON looks and then called interference because one OFF look reaches S/N 6 to 8 along the track with no OFF transmission identified: low-level OFF evidence consistent with noise (0.66% of 10,000 random unplanted tracks reach 6; that is the test's rate on noise, not a loss rate for these signals, which were chosen because BLISS found them). 2 meet something real in an OFF look, 7 are missed by the detector (mostly in crowded blocks) and 2 are too faint. The threshold was set beforehand and is not moved for this.
- The 8 signals the detector gave no matching hit for were measured through its stages, the detector unchanged; the first failure seen in each: 6 the hit cap, 2 found, but measured outside the tolerances. The hit cap is the 2,000 hits kept a look: in crowded looks the signal, at S/N 12.3 to 40.6, lies below that many stronger hits, and a cap of 5,000 to 20,000 finds it. Those measured outside the tolerances drift fast (2.0 and 1.6 Hz/s); their measured drift was 0.05 Hz/s off, just outside the tolerance. Neither is changed here: the detector stays as step 10 ran it.
- The false-candidate controls are eight cadences in two sets of four: enough to show the rate varies between them, not to say how much it varies between sessions in general. Their intervals over blocks describe those observations only.
- The frozen recovery criterion compares two Wilson intervals, which treat the planted signals as independent; signals share their block and their session. The paired difference with a bootstrap over blocks (above) is the better measure, and it is supplementary. All the blocks of a session come from one observation, so none of these intervals speaks for other sessions.
- BLISS's hits through this search's test, supplementary in the third session, could not be run there: the step that hands BLISS each block expects a slice width these blocks do not have, and the frozen rule records that rather than adapting it.

## Both pipelines through the same checks

The comparison above is of whole pipelines up to their candidates; only this search's then go through the checks. Here every candidate of this search and of turboSETI goes through the same checks (version 6), by a protocol fixed beforehand (docs/end-to-end.md in the repository): 16 blocks a session, half crowded and half clean, 110 planted signals a block. A signal is kept if it is found in all three ON looks and the checks leave its candidate unexplained. A false candidate is one from the 19 wrong choices of ON looks that they leave unexplained. Each pipeline's matched cut is the lowest at which those are at most 0.1 a block, there and at every higher cut.

**A first run, set aside.** It read that turboSETI keeps more in both sessions (2017: -0.165 (-0.184 to -0.144); 2016: -0.120 (-0.157 to -0.072)). Looking into that result showed that its tool did not do what the protocol says: verdicts were reused at other cuts and in other blocks, the checks read each pipeline's own hits and not the same ones, and a candidate's own hits were left out by their place in a list. It supports no conclusion, for or against either pipeline, and its records are kept. How much each fault caused was not measured. Both pipelines are now judged against this search's hits at S/N 10. The signals, tolerances, cuts and reading did not change. The same 32 blocks were run again (draw 1), and a new draw (draw 2), fixed before it ran, decides.

| Draw | Session | This search's matched cut | turboSETI's | Kept by this search | Kept by turboSETI | Paired difference | Reading |
|---|---|---|---|---|---|---|---|
| 2 (decides) | 2017 | 12 | 5 | 838 | 336 | +0.285 (0.230 to 0.335) | this search's lead survives the same checks |
| 2 (decides) | 2016 | none | 5 | - | 334 | - | no matched cut for this search: its false candidates left never reach 0.1 a block |
| 1 (seen before) | 2017 | 20 | 5 | 659 | 339 | +0.182 (0.153 to 0.208) | this search's lead survives the same checks |
| 1 (seen before) | 2016 | 30 | 5 | 524 | 391 | +0.076 (0.051 to 0.101) | this search's lead survives the same checks |

Draw 2 at every cut, with the signals kept by drift range (Hz/s):

**2017 session,** 1,760 planted signals.

| Pipeline | Cut | Left a block (95% interval) | Found | Kept | Kept, 0.0-0.15 | Kept, 0.15-0.5 | Kept, 0.5-1.0 | Kept, 1.0-2.0 | Kept, 2.0-4.0 |
|---|---|---|---|---|---|---|---|---|---|
| this search | 5 | 1.875 (0.62 to 3.8) | 1,311 | 1,030 | 269 | 257 | 227 | 181 | 96 |
| this search | 6 | 0.75 (0.19 to 1.4) | 1,295 | 1,017 | 269 | 255 | 221 | 178 | 94 |
| this search | 7 | 0.3125 (0 to 0.69) | 1,263 | 994 | 266 | 248 | 216 | 174 | 90 |
| this search | 8 | 0.1875 (0 to 0.5) | 1,218 | 957 | 253 | 244 | 204 | 168 | 88 |
| this search | 10 | 0.125 (0 to 0.38) | 1,143 | 905 | 245 | 229 | 193 | 162 | 76 |
| this search | 12 | 0.0625 (0 to 0.19) | 1,057 | 838 | 231 | 209 | 182 | 145 | 71 |
| this search | 15 | 0.0625 (0 to 0.19) | 952 | 753 | 208 | 195 | 166 | 123 | 61 |
| this search | 20 | 0 (0 to 0) | 814 | 643 | 192 | 176 | 130 | 92 | 53 |
| this search | 30 | 0 (0 to 0) | 601 | 474 | 151 | 131 | 91 | 63 | 38 |
| this search | 50 | 0 (0 to 0) | 368 | 285 | 95 | 82 | 58 | 37 | 13 |
| this search | 100 | 0 (0 to 0) | 181 | 143 | 47 | 50 | 27 | 18 | 1 |
| turboSETI | 5 | 0 (0 to 0) | 411 | 336 | 153 | 117 | 57 | 9 | 0 |
| turboSETI | 6 | 0 (0 to 0) | 360 | 292 | 141 | 95 | 49 | 7 | 0 |
| turboSETI | 7 | 0 (0 to 0) | 318 | 260 | 131 | 83 | 41 | 5 | 0 |
| turboSETI | 8 | 0 (0 to 0) | 280 | 227 | 111 | 78 | 34 | 4 | 0 |
| turboSETI | 10 | 0 (0 to 0) | 224 | 181 | 90 | 63 | 26 | 2 | 0 |
| turboSETI | 12 | 0 (0 to 0) | 181 | 147 | 74 | 54 | 19 | 0 | 0 |
| turboSETI | 15 | 0 (0 to 0) | 156 | 125 | 63 | 46 | 16 | 0 | 0 |
| turboSETI | 20 | 0 (0 to 0) | 104 | 83 | 45 | 32 | 6 | 0 | 0 |
| turboSETI | 30 | 0 (0 to 0) | 58 | 45 | 30 | 15 | 0 | 0 | 0 |
| turboSETI | 50 | 0 (0 to 0) | 24 | 19 | 19 | 0 | 0 | 0 | 0 |
| turboSETI | 100 | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Found and not kept, by what the checks called it, at the matched cut (S/N 10 where there is none): this search at S/N 12, likely interference 219; turboSETI at S/N 5, interference 3, likely interference 72.

**2016 session,** 1,760 planted signals.

| Pipeline | Cut | Left a block (95% interval) | Found | Kept | Kept, 0.0-0.15 | Kept, 0.15-0.5 | Kept, 0.5-1.0 | Kept, 1.0-2.0 | Kept, 2.0-4.0 |
|---|---|---|---|---|---|---|---|---|---|
| this search | 5 | 4.75 (2 to 8.9) | 1,276 | 1,126 | 277 | 298 | 255 | 189 | 107 |
| this search | 6 | 2.938 (0.5 to 6.5) | 1,258 | 1,109 | 276 | 291 | 250 | 184 | 108 |
| this search | 7 | 1.625 (0.31 to 3.4) | 1,231 | 1,084 | 272 | 283 | 242 | 181 | 106 |
| this search | 8 | 0.9375 (0.19 to 1.9) | 1,197 | 1,051 | 261 | 280 | 232 | 175 | 103 |
| this search | 10 | 0.625 (0.12 to 1.4) | 1,111 | 972 | 251 | 260 | 211 | 159 | 91 |
| this search | 12 | 0.4375 (0.062 to 1) | 1,030 | 898 | 234 | 240 | 200 | 149 | 75 |
| this search | 15 | 0.3125 (0 to 0.75) | 923 | 805 | 213 | 226 | 181 | 120 | 65 |
| this search | 20 | 0.25 (0 to 0.56) | 789 | 688 | 200 | 199 | 146 | 96 | 47 |
| this search | 30 | 0.1875 (0 to 0.38) | 591 | 513 | 157 | 153 | 102 | 69 | 32 |
| this search | 50 | 0.125 (0 to 0.31) | 348 | 296 | 93 | 88 | 66 | 37 | 12 |
| this search | 100 | 0.125 (0 to 0.31) | 171 | 143 | 45 | 53 | 27 | 17 | 1 |
| turboSETI | 5 | 0.0625 (0 to 0.19) | 357 | 334 | 147 | 126 | 51 | 10 | 0 |
| turboSETI | 6 | 0.0625 (0 to 0.19) | 312 | 289 | 132 | 103 | 45 | 9 | 0 |
| turboSETI | 7 | 0.0625 (0 to 0.19) | 272 | 249 | 120 | 85 | 40 | 4 | 0 |
| turboSETI | 8 | 0.0625 (0 to 0.19) | 244 | 223 | 108 | 76 | 35 | 4 | 0 |
| turboSETI | 10 | 0 (0 to 0) | 195 | 177 | 89 | 60 | 24 | 4 | 0 |
| turboSETI | 12 | 0 (0 to 0) | 158 | 145 | 75 | 53 | 16 | 1 | 0 |
| turboSETI | 15 | 0 (0 to 0) | 125 | 118 | 62 | 43 | 13 | 0 | 0 |
| turboSETI | 20 | 0 (0 to 0) | 86 | 82 | 46 | 31 | 5 | 0 | 0 |
| turboSETI | 30 | 0 (0 to 0) | 48 | 46 | 28 | 18 | 0 | 0 | 0 |
| turboSETI | 50 | 0 (0 to 0) | 13 | 13 | 12 | 1 | 0 | 0 | 0 |
| turboSETI | 100 | 0 (0 to 0) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Found and not kept, by what the checks called it, at the matched cut (S/N 10 where there is none): this search at S/N 10, likely interference 139; turboSETI at S/N 5, likely interference 23.

**What a matched cut does and does not show.** The 0.1 a block is a target for each pipeline's measured rate (a point estimate), not evidence that the two pipelines' underlying rates are equal. Where none is left, the interval over blocks drawn again is 0 to 0, which says nothing about how large the rate could be. As a supplement that decides nothing, the exact two-sided 95% Poisson intervals at draw 2's matched cuts are: 2017, this search at S/N 12: 1 left in 16 blocks, 0.002 to 0.35 a block; 2017, turboSETI at S/N 5: 0 left in 16 blocks, 0.000 to 0.23 a block; 2016, turboSETI at S/N 5: 1 left in 16 blocks, 0.002 to 0.35 a block. So these blocks do not show either pipeline's rate below 0.1 with 95% confidence in either session. These intervals assume that candidates are independent and that every block has one rate. Candidates bunch in crowded blocks, so the true uncertainty is larger. Each cut is also chosen on the counts it is then given for, which tends to make the rate there look low. The readings above are by the rule fixed beforehand and do not change.

**What the counts depend on.** Draw 2's 32 blocks were run again with bookkeeping added (tools/end_to_end_checks.py). Every block gave its kept counts again, and the readings do not change.

- **2017 session.**
  - *Cut-short searches:* 2 of 16 blocks have a look whose search was cut short, which the verdicts did not carry. It can only turn "unexplained, strong" into "unexplained, weak", and both count the same.
  - *Own hits:* 642 wrong-choice candidates have hits of their own in the store. Leaving those out changed 0 verdicts, and the left counts of 0 blocks.
  - *Twins:* in the common evidence, turboSETI's member hits had no twin for 276 of 856 of its planted and 226 of 394 of its wrong-choice ones, and several for 0. This search's had none for 0 and several for 0.
  - *Match order:* where several candidates match a planted signal, the first is taken. That decides at most 1 of this search's signals at any cut (1 at its matched cut, S/N 12) and 0 of turboSETI's.
- **2016 session.**
  - *Cut-short searches:* 2 of 16 blocks have a look whose search was cut short, which the verdicts did not carry. It can only turn "unexplained, strong" into "unexplained, weak", and both count the same.
  - *Own hits:* 2,677 wrong-choice candidates have hits of their own in the store. Leaving those out changed 0 verdicts, and the left counts of 0 blocks.
  - *Twins:* in the common evidence, turboSETI's member hits had no twin for 228 of 754 of its planted and 232 of 303 of its wrong-choice ones, and several for 1. This search's had none for 0 and several for 0.
  - *Match order:* where several candidates match a planted signal, the first is taken. That decides at most 3 of this search's signals at any cut and 0 of turboSETI's.
  - *Left at S/N 30 or over:* block 63, this search, up to S/N 100: 1212.252815 MHz, -0.231 Hz/s, S/N 175, unexplained, weak; check 6 (recurrence at other targets and times): coincidence possible; check 8 (harmonics and intermodulation): coincidence possible.
  - *Left at S/N 30 or over:* block 192, this search, up to S/N 30: 1595.883351 MHz, -0.242 Hz/s, S/N 44, unexplained, weak; check 6 (recurrence at other targets and times): coincidence possible; check 7 (look-alikes in the cadence): coincidence possible; check 8 (harmonics and intermodulation): coincidence possible.
  - *Left at S/N 30 or over:* block 202, this search, up to S/N 100: 1624.997781 MHz, -0.021 Hz/s, S/N 130, unexplained, weak; check 7 (look-alikes in the cadence): coincidence possible; check 8 (harmonics and intermodulation): coincidence possible.

A turboSETI hit without a twin goes into the evidence as it is. Whether that changes its verdict was not measured, so equal treatment has a limit there. Each rerun compared its signals and wrong-choice counts with the kept ones as it ran and recorded only whether they matched; only the left counts can be compared again from the records. No rule was changed for the candidates left: they are examples, and a change to the checks would have to be tested on other blocks.

**Limits.** Sixteen blocks a session make the rates rough: one false candidate left is 0.0625 a block, and the two draws disagree on this search's 2016 rate. The checks were built around this search and the hits they read are this search's, so this is equal treatment, not a neutral judge. Two sessions from one telescope, and this project's own planted signals.

## Both pipelines through the same checks at Parkes

Does the method carry to a second telescope's sky and band? The comparison above was run again on Parkes data, by a protocol written and committed before either validation cadence's spectra were read (docs/parkes-comparison.md in the repository): the same pipelines (this search, and turboSETI as above), the same cuts, the same checks (version 6) on every candidate of both, and the same rules of reading, under protocol 2 of the end-to-end comparison. Nothing of the pipelines or of that protocol was changed for Parkes beyond adding the cadences. The common evidence the checks read, as the record gives it: this search's hits at the search's cut (S/N 10, shadow below), as the store holds them, for every candidate of both pipelines at every cut; a candidate's own hits in place of their twins by look, frequency and drift; one verdict cache a block; each look's completeness carried; a candidate's own hits in the store left out of its checks (wrong choices); a planted signal matched to the closest fitting candidate.

**The gate.** Before any validation cadence was chosen, the search's file layout was tried on a development cadence (HIP27072, never part of the result): 383 of 1,100 planted signals (0.348) were recovered in all three ON looks at S/N 30, against 0.314 needed (0.9 of Green Bank's 0.349). It passed.

**The cadences.** Two validation cadences were drawn with seed 20261207 from a list of whole Parkes runs committed before the draw (its SHA-256 begins 54560fcd6bdabcb5): HIP23452 (MJD 57859.227) and HIP1599 (MJD 57936.837), each six looks, source and reference in turn, of 239 blocks from 2,744 to 3,444 MHz. From each, 64 blocks were drawn with seed 20261207 by class alone (crowded: more than 20 hits at the cut, six looks together), and written down before any was run: from HIP23452, 32 of its 43 crowded blocks and 32 of its 196 clean; from HIP1599, all 29 of its crowded blocks, as it has fewer than 32, and 35 of its 210 clean to fill the 64. Each block had 110 planted signals, the same places, drifts and strengths for both pipelines. Their strength is in noise units only: no flux scale is known for Parkes here.

**Step 1: the real cadences.** Both cadences were first searched whole by the search as it is, and every candidate judged by the checks. Candidates at S/N 10: HIP23452, 2 (2 likely interference); HIP1599, 0; at S/N 30: HIP23452, 0; HIP1599, 0. No candidate of either real cadence is left unexplained in their 478 blocks: 0 a block in each, with an exact 95% interval of 0 to 0.015 a block.

**The result,** by cadence (never pooled). Each pipeline's matched cut is the lowest at which the wrong-choice candidates the checks leave unexplained are at most 0.1 a block, there and at every higher cut; a planted signal is kept if it is found in all three ON looks and the checks leave its candidate unexplained. The measure is this search's share kept less turboSETI's, paired by block, with a 95% interval over blocks resampled (4,000 draws). The Poisson interval and the resampled one of the left count are given beside it and decide nothing.

| | HIP23452 | HIP1599 |
|---|---|---|
| Planted signals | 7,040 (64 blocks) | 7,040 (64 blocks) |
| This search's matched cut (95% interval over blocks) | 12 (7 to 20) | 6 (6 to 6) |
| turboSETI's matched cut | 5, the lowest tried (5 to 5) | 5, the lowest tried (5 to 5) |
| Kept by this search at its cut | 3,488 (0.495) | 4,065 (0.577) |
| Kept by turboSETI at its cut | 1,342 (0.191) | 1,304 (0.185) |
| **Paired difference, 95% interval over blocks** | **+0.305 (0.290 to 0.319)** | **+0.392 (0.356 to 0.423)** |
| **Reading** | **this search's lead survives the same checks** | **this search's lead survives the same checks** |
| Left a block at the matched cut, this search: count; exact Poisson 95%; resampled | 4 in 64; 0.0625 (0.017 to 0.16); 0.0156 to 0.125 | 2 in 64; 0.0312 (0.004 to 0.113); 0 to 0.0781 |
| Left a block at the matched cut, turboSETI | 0 in 64; 0 (0 to 0.058); 0 to 0 | 0 in 64; 0 (0 to 0.058); 0 to 0 |

In both cadences, at each pipeline's own matched cut, this search keeps more planted signals than turboSETI. At Green Bank, the deciding draw of the comparison above gave +0.285 (0.230 to 0.335) in the 2017 session.

**Kept at the matched cut, by drift (Hz/s),** this search / turboSETI:

| Drift | HIP23452 | HIP1599 |
|---|---|---|
| 0.0 to 0.15 | 831 / 575 | 911 / 549 |
| 0.15 to 0.5 | 886 / 489 | 1,024 / 481 |
| 0.5 to 1.0 | 801 / 247 | 965 / 241 |
| 1.0 to 2.0 | 635 / 30 | 787 / 32 |
| 2.0 to 4.0 | 335 / 1 | 378 / 1 |

Each drift range has 1,408 signals. Of this search's lead in signals kept, 70% in HIP23452 and 67% in HIP1599 is at drifts of 0.5 Hz/s and over; above 1 Hz/s turboSETI keeps 31 of 2,816 in HIP23452 and 33 of 2,816 in HIP1599. Recovery by strength at every cut is in the record.

**Found but not kept.** At the matched cut the checks call some planted signals interference: for this search, 870 of the 4,358 found in HIP23452 (1 interference, 869 likely interference) and 1,225 of the 5,290 found in HIP1599 (1 interference, 1,224 likely interference); for turboSETI, 307 of the 1,649 found in HIP23452 (4 interference, 303 likely interference) and 375 of the 1,679 found in HIP1599 (6 interference, 369 likely interference). **Wrong-choice candidates before the checks,** at the matched cut: this search 78 (HIP23452) and 273 (HIP1599); turboSETI 66 (HIP23452) and 16 (HIP1599); after the checks, the left rows above.

**turboSETI's members with no twin.** Under the protocol, a turboSETI candidate is judged with its own hits where this search's hits have no twin of them. Many planted candidates rely on this: 866 of 2,333 in HIP23452 and 883 of 2,472 in HIP1599, of which 646 and 657 have no twin at all. Judged without those hits, turboSETI keeps 989 rather than 1,342 at cut 5 in HIP23452 and 985 rather than 1,304 at cut 5 in HIP1599. The reading above uses the larger count, the one more favourable to turboSETI.

**Time a block,** on this project's PC, with one to four of the comparison's lanes running, its own included. Mean (median) seconds:

| | HIP23452 | HIP1599 |
|---|---|---|
| This search: search | 186 (150) | 154 (145) |
| This search: candidates and checks | 446 (438) | 479 (442) |
| turboSETI: search (with its diagnostic runs, an upper bound) | 345 (331) | 336 (325) |
| turboSETI: candidates and checks | 16.5 (12.2) | 15.4 (14.5) |
| Whole block, both pipelines | 1,001 (931) | 992 (930) |

**Limits.** Two cadences, both from 2017 and in one band (2.7 to 3.4 GHz): they say whether the method carries to Parkes there, not across its bands or to another receiver. The checks were built at Green Bank: check 3 lists no band above 2.5 GHz, and check 6 counts only the two cadences' files, which share one store. The planted signals are this project's own, as at Green Bank. The common evidence is this search's hits, so this is equal treatment, not a detector-neutral one. With 64 blocks a cadence the left rates are rough: one candidate left is 0.0156 a block. The per-block records and the protocol's log of the run are kept with the comparison's store.

## An independent injector

Every recovery figure above comes from signals planted by this project's own method. To see whether that method suits this search better than turboSETI, the same signals (the same places, drifts and strengths) were planted by setigen 2.7.0 in 16 blocks of the 2017 session (half crowded, half clean, drawn by class alone), by a protocol fixed beforehand, and both pipelines were run and scored exactly as above. setigen sets each signal's strength from its own estimate of the noise, so absolute recovery can differ between the two; the question is the gap between the pipelines. setigen plants with its Doppler smearing, its model of a tone integrated over a spectrum; a first run without it is described after the tables.

| planting | S/N | this search | turboSETI | of |
|---|---|---|---|---|
| this project's | 10 | 1,156 | 228 | 1,760 |
| setigen's | 10 | 1,355 | 367 | 1,760 |
| this project's | 30 | 605 | 54 | 1,760 |
| setigen's | 30 | 859 | 123 | 1,760 |

At S/N 10, this search's share found minus turboSETI's, with this project's planting less the same with setigen's, is -0.034 (-0.049 to -0.020, blocks resampled). By the reading fixed beforehand, it is not shown that this project's planting favours this search. The gap is wider with setigen's planting, though the ratio is smaller (3.69 against 5.07): setigen's signals were found more often by both pipelines, which is expected, since its S/N is set from its own estimate of the noise. By drift range (S/N 10; this search and turboSETI, this project's planting then setigen's):

| drift (Hz/s) | this project's planting | setigen's |
|---|---|---|
| 0 to 0.15 | 316 and 108 | 351 and 174 |
| 0.15 to 0.5 | 289 and 79 | 329 and 131 |
| 0.5 to 1 | 254 and 35 | 304 and 56 |
| 1 to 2 | 202 and 6 | 242 and 5 |
| 2 to 4 | 95 and 0 | 129 and 1 |

A first run of the same 16 blocks used setigen's default, which puts each spectrum's tone where it is at the spectrum's start rather than spreading it over the channels it crosses. Both pipelines are scored against the middle of the spectrum, within 6 Hz, so setigen's fast signals sat outside the tolerance: from 1 to 4 Hz/s this search found 10 and turboSETI 0, against 297 and 6 with this project's planting. That run gave a difference of +0.317 (+0.304 to +0.332). The cause was measured on synthetic data, the change and the first run's records are logged in the protocol (docs/independent-injection.md), and nothing else was changed.

Because that change was made after the first run had been seen, a second draw of 16 other blocks (again half crowded, half clean, none of the first draw's) was fixed in the protocol, with its seed, before it ran, and planted with the same setting. Both draws come from one observation, the 2017 session: they are separate blocks, not separate observations. So a third draw, of 16 blocks of the 2016 session (HIP 17147), whose band is crowded with satellite signals, was also fixed in the protocol before it ran, with the same setting. The three draws, side by side and not pooled:

| S/N | draw | blocks | planting | this search | turboSETI | of | difference (95% interval) |
|---|---|---|---|---|---|---|---|
| 10 | first, 2017 | 16 | this project's | 1,156 | 228 | 1,760 | -0.034 (-0.049 to -0.020) |
| 10 | first, 2017 | 16 | setigen's | 1,355 | 367 | 1,760 |  |
| 10 | second, 2017 | 16 | this project's | 1,180 | 217 | 1,760 | -0.035 (-0.054 to -0.013) |
| 10 | second, 2017 | 16 | setigen's | 1,385 | 361 | 1,760 |  |
| 10 | third, 2016 | 16 | this project's | 1,105 | 221 | 1,760 | -0.055 (-0.081 to -0.030) |
| 10 | third, 2016 | 16 | setigen's | 1,331 | 351 | 1,760 |  |
| 30 | first, 2017 | 16 | this project's | 605 | 54 | 1,760 | -0.105 (-0.118 to -0.092) |
| 30 | first, 2017 | 16 | setigen's | 859 | 123 | 1,760 |  |
| 30 | second, 2017 | 16 | this project's | 599 | 53 | 1,760 | -0.136 (-0.177 to -0.105) |
| 30 | second, 2017 | 16 | setigen's | 903 | 117 | 1,760 |  |
| 30 | third, 2016 | 16 | this project's | 584 | 61 | 1,760 | -0.122 (-0.144 to -0.101) |
| 30 | third, 2016 | 16 | setigen's | 853 | 115 | 1,760 |  |

By the same reading at S/N 10, the second draw does not show that this project's planting favours this search, and the gap is again wider with setigen's planting; the third draw does not show it either, and its gap is also wider with setigen's planting. At S/N 30 every draw's interval also lies below 0.

## Scoring at the middle of the look

A fast drifting signal's frequency is measured where the search's track fits it best, near the middle of a look, so a small error in drift moves the frequency at the look's start by that error times half the look. The published scoring compares at the start, and counts some detected signals as missed. The matched blocks were read and planted again with the same signals; a block counts only if it reproduces its published result exactly. This search's recovery at S/N 10, three ON looks:

| session | blocks | as published | at mid-look | at mid-look, tolerances growing with drift |
|---|---|---|---|---|
| KIC8462852 | 121 of 121 | 8,706 | 9,115 | 9,775 |
| HIP17147 | 121 of 121 | 8,258 | 8,649 | 9,230 |
| NGC6946 | 64 of 64 | 4,702 | 4,923 | 5,264 |

Most of the difference is at 2 to 4 Hz/s (KIC8462852 786 to 1,515 of 2,662; HIP17147 751 to 1,404 of 2,662; NGC6946 438 to 815 of 1,408). The growing tolerances are ±max(6 Hz, 10 s × drift) and ±max(0.05, 0.08 × drift) Hz/s. No frozen verdict uses these scorings.

Wider tolerances could credit a signal with an event that was there anyway. Each signal's place was tested against the unplanted block's own events, under all three scorings at S/N 10 and 30, at the signal and at eight places shifted by 1.5 to 12 kHz (the signals are about 26 kHz apart): 0 matches in 201,960 tests at the signals and 0 in 1,615,680 shifted. No two signals of a block lie within twice the widest tolerances of each other, so no event can be credited to two. The test does find a match where there is one: a signal placed on an unplanted event matched it in 150 of 243 cases, the rest being events whose looks disagree in drift by more than the tolerance. Its limits: it is of this search's events, not turboSETI's; it tests the unplanted background, not an event a planted signal itself creates beside the true one; and its reach is these 306 blocks (docs/audits.md in the repository has the errors behind it).

turboSETI's hits on the same blocks were scored the same three ways. It reports each hit's frequency at the start of its look, so half a look's drift is added to compare at the middle. Recovery at S/N 10, this search then turboSETI:

| session | blocks | of | as published | at mid-look | at mid-look, tolerances growing with drift |
|---|---|---|---|---|---|
| KIC8462852 | 121 | 13,310 | 8,706 and 1,709 | 9,115 and 1,748 | 9,775 and 1,765 |
| HIP17147 | 121 | 13,310 | 8,258 and 1,550 | 8,649 and 1,577 | 9,230 and 1,605 |
| NGC6946 | 64 | 7,040 | 4,702 and 952 | 4,923 and 965 | 5,264 and 986 |

Paired by block, this search's share found minus turboSETI's, and how far that moved from the published scoring (95% intervals from the session's blocks drawn again):

| session | as published | at mid-look | change | mid-look, growing tolerances | change |
|---|---|---|---|---|---|
| KIC8462852 | +0.526 (+0.514 to +0.536) | +0.553 (+0.542 to +0.563) | +0.028 (+0.025 to +0.031) | +0.602 (+0.590 to +0.612) | +0.076 (+0.072 to +0.080) |
| HIP17147 | +0.504 (+0.485 to +0.521) | +0.531 (+0.511 to +0.550) | +0.027 (+0.024 to +0.030) | +0.573 (+0.551 to +0.593) | +0.069 (+0.064 to +0.074) |
| NGC6946 | +0.533 (+0.524 to +0.540) | +0.562 (+0.555 to +0.569) | +0.029 (+0.026 to +0.034) | +0.608 (+0.602 to +0.614) | +0.075 (+0.069 to +0.081) |

Over the three sessions this search found 5.15 times as many signals as turboSETI under the published scoring, 5.29 times at mid-look and 5.57 times with the growing tolerances. These are counts of planted signals recovered under these conditions, not sensitivities: 5.57 times as many found does not mean signals 5.57 times weaker are found. Scoring at the middle of the look does not narrow the gap between the pipelines: it gains this search more than turboSETI.

## A false-candidate control on four real cadences

The false-candidate counts above judge each block with the 19 wrong choices of three ON looks, which stand in for cadences with no signal. To see what real cadences give, four cadences of other targets, never read by this project, were chosen by a rule fixed before any of their data was read (the first four Green Bank sessions, in the order of Breakthrough Listen's target list, in the layout the search was validated on). Each was searched whole by the search as frozen, in its own time order. No candidate in them is taken to be a signal, so what they give is a false-alarm count on real cadences.

| cadence | band | blocks | candidates at S/N 30 | a block | at S/N 10 | left unexplained by the checks |
|---|---|---|---|---|---|---|
| HIP2 | L | 308 | 30 | 0.0974 | 59 | 0 |
| HIP169 | L | 308 | 11 | 0.0357 | 137 | 0 |
| HIP171 | L | 308 | 9 | 0.0292 | 466 | 0 |
| HIP194 | S | 343 | 108 | 0.315 | 525 | 0 |
| all four | | 1,267 | 158 | 0.125 | 1,187 | 0 |

The rate depends on the cadence: at S/N 30, 0.029 to 0.31 a block. Over all four it is 0.125, and drawing runs of 16 consecutive blocks again within each cadence gives 0.022 to 0.31; that describes these four observations only, and four are too few to say how much the rate varies between sessions. The candidates are bunched: all 158 at S/N 30 lie in 18 of the 1,267 blocks, 86 of them in one. 157 are in the 174 blocks where a look reached the search's limit on hits, which are the crowded ones; that the limit itself makes them is not shown.

On the three L-band cadences the rate at S/N 30 is 0.054 a block; one wrong choice of ON looks, weighted as the published rates are, gives 2.1 on the 2016 session and 0.0036 on the 2017 one. So 2016's level of false candidates is not what these L-band cadences give in their real order, but the stand-in is not a steady guide either; different sessions are compared, so this cannot separate the method from the sessions' own interference. The S-band cadence gives 0.31.

The checks called every one of the 1,187 candidates at S/N 10 and over interference (119 shown, 1,068 likely), and left none unexplained. Most of those verdicts rest on signs short of proof, chiefly zero or very low drift, look-alikes in the cadence and crowding. The tables and verdict counts were made again from the packaged records alone (identical), and the checks run again from nothing changed 0 of 1,187 verdicts; both on the same computer, so not an independent verification.

**Would the checks keep a real signal?** A zero means little if they would also explain away a signal. Following a protocol fixed beforehand, 3,520 signals were planted in the ON looks of 32 blocks of these cadences, half the blocks at the hit limit and half complete, drawn by their completeness alone, and put through the search, the cadence test and the checks as they are:

| blocks | signals counted | a hit in an ON look at S/N 30 | candidates | left unexplained | unexplained among candidates (95% over blocks) |
|---|---|---|---|---|---|
| complete | 1,760 | 646 | 605 | 447 | 0.74 (0.56 to 0.90) |
| at the hit limit | 1,760 | 489 | 421 | 86 | 0.20 (0.05 to 0.38) |
| all | 3,520 | 1,135 | 1,026 | 533 | 0.52 (0.36 to 0.67) |

Against the planted candidates they did not keep, the check cited most was known interference bands (401 times), then crowding (80), zero or very low drift (56), recurrence at other targets and times (56). A signal in a listed interference band is marked likely interference whatever it is, and the crowded blocks lie mostly in those bands; so there the checks cannot keep a real signal, by design.

By the reading fixed in the protocol (informative where the lower end of the interval for unexplained among candidates is at least 0.5), the checks kept planted signals in complete blocks, and were not shown to keep them in blocks at the hit limit. So control B's zero is informative in complete blocks, and says little in blocks at the hit limit. Planted tones are clean and do not behave like every real transmitter.

The sample takes as many capped blocks as complete ones; control B's own blocks are 14% capped. Reweighted to that mix, the checks leave 0.69 (0.52 to 0.83) of planted candidates unexplained at S/N 30.

**What each check costs.** Each check was left out in turn, from the verdicts already recorded. At S/N 30, the known-band check is the only check standing against 298 of the planted candidates the checks did not keep (101 in complete blocks, 197 capped), and the only one against 0 of control B's 158 candidates. The next most costly is crowding (27). So on these blocks the band check loses the most real-looking signals and removes almost nothing the other checks do not. This was found on control B, so it was a hypothesis there, not a result: a version of the checks with a band as context rather than a sign was fixed beforehand and tested on four new cadences, below.

## Control C: four more cadences, and the checks with a band as context

Control B suggested that the known-band check costs real-looking signals and removes almost nothing the others do not. A version of the checks that treats a listed interference band as context rather than a sign of interference (version 6), and a rule for adopting it, were fixed before four more cadences, chosen by control B's rule and never read by this project, were read (docs/control-c.md in the repository). Each was searched whole by the search as frozen, its candidates were judged by both versions, and signals were planted in 32 of its blocks as above, half at the hit limit and half complete.

| cadence | blocks | candidates at S/N 30 | a block | at S/N 10 |
|---|---|---|---|---|
| HIP400 | 308 | 33 | 0.107 | 82 |
| HIP428 | 308 | 15 | 0.0487 | 40 |
| HIP436 | 308 | 33 | 0.107 | 656 |
| HIP443 | 343 | 15 | 0.0437 | 303 |
| all four | 1,267 | 96 | 0.0758 | 1,081 |

Over all four the rate at S/N 30 is 0.076 a block (0.027 to 0.14 drawing runs of 16 consecutive blocks again), against control B's 0.125; 93 of the 96 lie in the 257 blocks at the hit limit. The checks in force left 0 unexplained at S/N 30 and 3 at S/N 10. The tables and verdict counts made again from the packaged records alone were identical, on the same computer.

Planted candidates at S/N 30 left unexplained, by version:

| blocks | candidates | the checks in force (5) | with a band as context (6) |
|---|---|---|---|
| complete | 609 | 395 | 554 |
| at the hit limit | 502 | 117 | 329 |
| all | 1,111 | 512 | 883 |

The rule, fixed before control C was read, adopts version 6 only if, at S/N 30:

| criterion | required | measured |
|---|---|---|
| planted candidates left unexplained, version 6 less 5, in blocks at the hit limit | lower end above 0 | +0.422 (0.246 to 0.585) |
| the same, weighted to control C's mix (20% of blocks at the limit) | lower end above 0 | +0.289 (0.135 to 0.456) |
| control C's real candidates left unexplained by version 6 | at most 0.02 a block, upper end at most 0.05 | 1 in 1,267 blocks, 0.0008 a block (0.0000 to 0.0023) |

The interval for real candidates resamples runs of 16 consecutive blocks within each cadence, the rule's measure. An exact Poisson upper limit, which takes blocks as independent (they are not: interference bunches), is 0.0044 a block, also under the limit.

The rule was set at S/N 30. At S/N 10, supplementary and not part of it:

| at S/N 10 | candidates | left unexplained, version 5 | version 6 |
|---|---|---|---|
| control C's real candidates | 1,081 | 3 | 18 |
| planted candidates | 2,093 | 965 | 1,649 |

So at the lower cut version 6 also keeps more of the planted signals, and leaves more of the real candidates unexplained (18 against 3, none of them strong); a search at S/N 10 would have more of them to look into.

Both hold, so **version 6 is adopted** as the checks' next version: adopted by the rule, and in force since 27 November 2026. Every candidate and verdict elsewhere in this report was judged by version 5 and is unchanged, except in this section and where both pipelines go through the same checks, which say which version they use. These are four more cadences from one telescope, and the planted signals are this project's own planting.

## What the code audits found that bears on these results

A line-by-line audit of the code (docs/audits.md in the repository) found the following. None changes a frozen verdict; each is stated here so the numbers above are read as what they are.

- **The 2016 reads' DC bins.** The 2016 session's coarse channels are 1,033,216 channels wide and its files' storage chunks 2^20; the reads blanked the receiver's DC spike at each chunk's middle, so its real DC spikes (tens of thousands of times the noise) stayed in and one ordinary channel a chunk was smoothed. None of the 4,016 false events at S/N 30 over the 19 wrong choices lies within 50 Hz of a DC channel (a spike in every look is vetoed by its OFF looks); step 10's records and verdict stand as made, and the same blocks read with the corrected rule are being compared. 2017 and 2019 are not affected.
- **False candidates a block** count the distinct candidates over all 19 wrong choices of ON looks together, not what one cadence would give; the union can be up to about 19 times one choice's rate. It is a control for comparing pipelines on the same blocks, not a calibrated false-alarm rate.
- **The false-candidate intervals** are a bootstrap over blocks within each class (a Poisson upper limit where a class has none). Where interference correlates between blocks they hold the true rate far less often than 95%: about 41% in a simulation like 2016, and no method tried fixes that. The 2016 rate's interval is therefore not a 95% interval.
- **The recovery intervals** with whole windows of neighbouring blocks resampled are a supplementary check; they too fall short of 95% when blocks correlate strongly (about 46 to 60% at a correlation of 0.95 in simulation, 80 to 90% at 0.5 to 0.8).
- **turboSETI** as run (FindDoppler's defaults) never searches zero drift, and at fast drifts its reported frequency and drift can fall outside the ±6 Hz, ±0.05 Hz/s tolerances: of 60 strong signals at 2 to 4 Hz/s it detected all, and the tolerances credit 5. The comparison is of whole pipelines, so detection, event association, the reported frequency and drift, and the matching rule all enter the difference.
- **BLISS** was run from its source at commit 2b98afe on its GPU, with its event stage ported line for line (and checked against the original on the hits it was given, not under the whole production chain). Its event stage keeps events with hits in two of the three ON looks; counting only three-ON events, its rate is still far above 0.1 a block at every cut (1.6 at S/N 100).

## Data and code availability

The observations are from the Breakthrough Listen Open Data Archive (Lebofsky et al. 2019, PASP 131, 124505). Breakthrough Listen is managed by the Breakthrough Initiatives. The code is at https://github.com/Ryan-Clinton/SignalSearchYoke (this version was built from the commit named on its page). Version 1.13, with the evidence behind every number in it (the result records, the source at its commit and how to make the tables again), is archived on Zenodo: https://doi.org/10.5281/zenodo.24709150. This version (1.14) is not deposited there. To cite version 1.13: Clinton, R. (2026). Comparing radio-signal searches on Breakthrough Listen data (Version 1.13). Zenodo. https://doi.org/10.5281/zenodo.24709150

## References

- Lebofsky, M. et al. 2019, PASP 131, 124505: The Breakthrough Listen search for intelligent life: public data, formats, reduction and archiving.
- Margot, J.-L. et al. 2023, AJ 166, 206: A search for technosignatures around 11,680 stars with the Green Bank Telescope at 1.15-1.73 GHz. doi:10.3847/1538-3881/acfda4 (the ±6 Hz, ±0.05 Hz/s tolerances).
- Enriquez, J. E. et al. 2017, ApJ 849, 104: The Breakthrough Listen search for intelligent life: 1.1-1.9 GHz observations of 692 nearby stars (turboSETI's method).
- Isaacson, H. et al. 2017, PASP 129, 054501: The Breakthrough Listen search for intelligent life: target selection of nearby stars and galaxies (the list step 12 chose from).
- turboSETI, version 2.3.2: https://github.com/UCBerkeleySETI/turbo_seti
- BLISS, commit 2b98afe: https://github.com/UCBerkeleySETI/bliss

## Revisions

- 0.1 (2026-11-18): first draft.
- 1.0 (2026-11-19): first release: the signals BLISS finds and this search misses traced stage by stage, and the detector's misses measured.
- 1.1 (2026-11-19): the code's repository, now public, linked.
- 1.2 (2026-11-19): the third session, chosen and fixed in advance (NGC 6946 at C band): every criterion held.
- 1.3 (2026-11-19): recovery at every tested cut for all three sessions, with the paired difference and blocks resampled in runs; step 12 described as meeting its criteria at the point estimate; what the injections, the false-candidate control and the comparison of whole pipelines do and do not measure.
- 1.4 (2026-11-19): recovery weighted to each session's share of crowded and clean blocks beside the sample's; the neighbouring-block check made over consecutive blocks of the session; the matched cut by one rule throughout; the blocks of each session stated.
- 1.5 (2026-11-19): checks of the planted signals: a tone in the voltages, finer sampling, the DC bin and a fixed flux, none of which moves recovery.
- 1.6 (2026-11-20): what the code audits found, stated where it bears on the results: the 2016 reads' DC bins, the false-candidate count and its intervals, turboSETI's zero drift and fast-drift reporting, how BLISS was run; the planted signals counted per session; the injection checks' small differences stated as such; references completed.
- 1.7 (2026-11-24): a false-candidate control on four real cadences of other targets, chosen by a rule fixed beforehand and searched whole, with the checks' verdicts on its candidates; and signals planted in those cadences, to show how many real-looking signals the checks keep.
- 1.8 (2026-11-25): the same signals planted by an independent injector (setigen); this search's recovery scored at the middle of the look; what each check costs, with the band check's cost stated as a hypothesis under test.
- 1.9 (2026-11-25): a second draw of blocks for the independent injector, fixed before it ran; turboSETI's recovery scored at the middle of the look beside this search's, with paired intervals by session; the test for chance matches under each scoring.
- 1.10 (2026-11-25): a third draw for the independent injector, from the 2016 session, fixed before it ran and given beside the two 2017 draws at both cuts; the same-hit control on BLISS's hits described for all ten of its blocks.
- 1.11 (2026-11-26): control C: four more real cadences by the same rule, their false candidates, signals planted in them, and the version of the checks that treats a listed band as context adopted by the rule fixed before they were read.
- 1.12 (2026-11-27): control C's counts all from its records and its records checked as one experiment; its decision made again from its package alone; the two versions of the checks at S/N 10 and the exact Poisson limit beside the rule's interval.
- 1.13 (2026-12-01): both pipelines' candidates through the same checks: a first run set aside for faults in its tool, the same blocks again, and a new draw that decides.
- 1.14 (2026-12-08): both pipelines through the same checks at Parkes: a compatibility gate on a development cadence, two validation cadences drawn by a seed fixed and committed beforehand, the real cadences' false candidates (step 1), and both pipelines through checks version 6 under protocol 2, with the result by cadence; and why step 12's rule passed over Parkes (it named the files by a pattern Breakthrough Listen's Parkes files do not have), stated.

## Records this version was written from

- data/measurements/matched-bliss.json: written 2026-11-20T05:07:08Z, commit c6388b4
- data/measurements/step10.json: written 2026-11-14T09:41:25Z, commit de48e39
- data/measurements/step12.json: written 2026-11-19T09:20:07Z, commit f161e25
- bliss_control/block_035.json: finished 2026-11-18T15:20:01Z
- bliss_control/block_049.json: finished 2026-11-20T13:30:45Z
- bliss_control/block_079.json: finished 2026-11-20T13:32:33Z
- bliss_control/block_129.json: finished 2026-11-18T15:37:02Z
- bliss_control/block_131.json: finished 2026-11-20T13:34:20Z
- bliss_control/block_139.json: finished 2026-11-20T13:36:50Z
- bliss_control/block_166.json: finished 2026-11-20T13:38:38Z
- bliss_control/block_185.json: finished 2026-11-20T13:40:41Z
- bliss_control/block_221.json: finished 2026-11-20T13:42:28Z
- bliss_control/block_231.json: finished 2026-11-20T13:44:55Z
- data/analysis/operating_points.json: written 2026-11-19T11:43:06Z, commit 21a919e
- data/analysis/injection_voltage.json: written 2026-11-20T08:04:45Z, commit 865d3e0
- data/analysis/injection_substeps.json: written 2026-11-20T01:58:16Z, commit 782bf3c
- data/analysis/injection_dc.json: written 2026-11-20T02:28:09Z, commit 03f5836
- data/analysis/injection_flux.json: written 2026-11-19T14:48:25Z, commit 4968719
- data/analysis/bliss_only/trace_summary.json: written 2026-11-19T00:54:45Z, commit 2b1b22b
- data/analysis/bliss_only/detector_misses.json: written 2026-11-19T02:28:46Z, commit 3fd7837
- data/measurements/off_null.json: written 2026-11-11T02:41:54Z, commit e5f6c77
- data/analysis/negative_controls/tables.json: written 2026-11-24T09:45:23Z, commit ac59d3c
- data/analysis/negative_controls/summary.json: written 2026-11-24T09:45:40Z, commit ac59d3c
- data/analysis/negative_controls/package_replay.json: written 2026-11-27T05:11:53Z, commit 3814dfd
- data/analysis/negative_controls/package_recheck.json: written 2026-11-24T03:24:25Z, commit 6a50490
- data/analysis/negative_controls/injection.json: written 2026-11-24T09:45:54Z, commit ac59d3c
- data/analysis/negative_controls/injection_checks.json: written 2026-11-24T09:45:59Z, commit ac59d3c
- data/analysis/negative_controls_c/tables.json: written 2026-11-26T17:07:40Z, commit 332866d
- data/analysis/negative_controls_c/summary.json: written 2026-11-26T17:41:50Z, commit 332866d
- data/analysis/negative_controls_c/injection.json: written 2026-11-26T20:05:18Z, commit 332866d
- data/analysis/negative_controls_c/verdict.json: written 2026-11-26T20:05:22Z, commit 332866d
- data/analysis/negative_controls_c/package_replay.json: written 2026-11-27T05:11:50Z, commit 3814dfd
- data/analysis/negative_controls_c/checks_context.json: written 2026-11-26T17:41:56Z, commit 332866d
- data/analysis/independent_injection/tables.json: written 2026-11-25T09:44:41Z, commit baf7f5a
- data/analysis/independent_injection/unsmeared/tables.json: written 2026-11-25T09:44:46Z, commit baf7f5a
- data/analysis/independent_injection/second/tables.json: written 2026-11-25T09:44:44Z, commit baf7f5a
- data/analysis/independent_injection/hip17147/tables.json: written 2026-11-25T11:17:57Z, commit 96ec09d
- data/analysis/midlook/tables.json: written 2026-11-25T02:41:59Z, commit f2e53ea
- data/analysis/midlook/turbo_tables.json: written 2026-11-25T09:44:02Z, commit baf7f5a
- data/analysis/midlook/association_checks.json: written 2026-11-25T02:42:19Z, commit f2e53ea
- data/analysis/parkes_gate.json: written 2026-12-07T11:45:06Z, commit 868cc11
- data/analysis/parkes_selection/draw.json: written 2026-12-07T11:40:20Z, commit a0eeaea
- data/parkes_val/analysis/parkes_false.json: written 2026-12-07T17:53:30Z, commit 52d0cf6
- data/parkes_val/analysis/parkes_comparison/draw.json: written 2026-12-07T17:52:54Z, commit 41d5473
- data/parkes_val/analysis/parkes_comparison/tables.json: written 2026-12-08T03:18:34Z, commit 4d39aa0
