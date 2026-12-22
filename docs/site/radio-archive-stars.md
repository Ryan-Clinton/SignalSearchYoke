+++
title = "Unusual Gaia DR4 stars in Breakthrough Listen's radio beams: a census and a one-beam test"
description = "Which unusual Gaia DR4 stars lie in Breakthrough Listen's Green Bank and Parkes beams, and a one-beam test for Parkes' 13-beam recordings with no OFF look."
author = "Ryan Clinton, independent researcher"
date = 2026-12-22
updated = 2026-12-22
subject = "gaia"
based_on = ["https://gea.esac.esa.int/archive/", "https://seti.berkeley.edu/opendata", "https://asas-sn.osu.edu/"]
+++
**Status:** Ongoing research: not yet in a published report; counts as of 22 December 2026. No star's radio recording has yet been searched for this work. Independent research, not peer reviewed.

SignalSearchYoke has two halves: a search of Breakthrough Listen's open radio recordings for narrowband signals, and a
search of Gaia's fourth data release (DR4) for stars that behave in ways that are hard to explain. This page is where
they meet. It asks which stars that Gaia shows to be unusual happen to lie inside a radio beam that Breakthrough
Listen recorded, and what it would take to search those recordings fairly.

It is ongoing work, begun on 18 December 2026. **No radio data were read for the census, and no star's recording has
yet been searched.** Most of the recordings cannot take this project's usual test, and the test built to stand in for
it failed its own measurement, as described below.

## The question

Gaia DR4 (2 December 2026) gives light curves, and for many stars spectra and positions over time, for 5.5 years of
observations. The plan ([gaia-dr4-proposal.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/gaia-dr4-proposal.md))
asks, in order:

1. Which stars inside a recorded radio beam, the intended target or not, are strange in Gaia, in any way, and is there
   anything unexplained in their recordings?
2. Was any of them recorded while Gaia saw it changing?
3. Do strange stars' recordings differ from those of ordinary stars?

Being odd in Gaia is not known to make a radio signal more likely: the third question would test for a difference,
not assume one.

**Others have been here.** Wlodarczyk-Sroka and others (2020) placed 288,315 Gaia DR2 stars inside the beams of 1,327
Breakthrough Listen targets; SETI Commons' bycatch search lists every reliable DR4 star near every public Green Bank
and Parkes pointing; Breakthrough Listen's Exotica catalogue points at anomalies on purpose. What was not found, in a
day's looking, is DR4's new measurements used to pick out strange stars in recorded beams, then searched by a pipeline
of measured sensitivity. That is an absence from a day's looking, not a claim to be first.

## The census: which stars, which recordings

`tools/gaia_census.py` read the archive's 859,127 file records
([gaia-census.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/gaia-census.md)).

**The recordings.** 97,690 at Green Bank and Parkes whose place can be trusted. 67,439 of them are Parkes' Galactic
plane survey, recorded by a receiver with 13 beams at once, each beam of each scan counted. Most southern records in
the archive have a wrong declination ([SETI Commons' pointing audit](https://github.com/torlakciksahin/seticommons/tree/HEAD/searches/bl-pointing-audit)),
so a southern record is used only with that audit's check or correction, or when it is a survey field whose beams sit
where they should (beams 2 to 7 lie 29.1 arcminutes from beam 1, beams 8 to 13 lie 50.8). Left out: 199,868 files of
southern records nobody has checked, 12,753 of beams out of place, 3,070 known to be wrong and 647 with no place, time
or frequency. So the counts are lower limits.

**The stars.** Not this project's own choice: all 46,337 stars of the run list of a published
[catalogue of Gaia DR4 dip candidates](https://doi.org/10.5281/zenodo.25324447), four lists from the
[gaia-dr4-anomalies](https://github.com/YourKey/gaia-dr4-anomalies) project, and the 81 ZTF dippers of Tzanidakis and
others (2025). *In a beam* means within half the half-power width of its centre, at the frequency of at least one of
the recording's sub-bands.

| List | Stars | In a beam | In a beam aimed at a named target |
|---|---|---|---|
| Dip catalogue, run list | 46,337 | 8,799 | 111 |
| of these, its best class (Tier A) | 714 | 144 | 1 |
| Smooth one-sided dimmings | 1,807 | 398 | 5 |
| Dips over 0.15 mag | 5,229 | 1,211 | 12 |
| ZTF dippers (Tzanidakis and others 2025) | 81 | 5 | 1 |

Together 12,432 different stars. Of the dip catalogue's 8,799, 8,766 have a file of fine channels (about 3 Hz) and
2,689 were recorded on two nights or more. The lists were made in different ways from the same Gaia measurements, so a
star on two is not two independent findings, and none of the classes has been checked here except through the light
curves below.

**Every Gaia star, listed or not.** A second count
([gaia-everyone.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/gaia-everyone.md)) takes every DR4
source in a beam: 583,730,743 over 1,963 square degrees. The 6,182,543 brighter than G 15 were scored by light, motion,
emission lines, place in the colour-brightness diagram and infrared, each against stars of like brightness, colour and
crowding. *Odd* means among the rarest 1 in 1,000 of its group, so about that many are odd by design. 109 are odd in two
ways or more, and 21 of those are single in Gaia's images, on none of the published lists held here, not in VSX and
given no variable class by Gaia. Every one was looked up: most are pairs, hot stars with discs of gas or dim, cool
stars nearby, and 2 are thick with warm dust and not explained here. None of them is a sign of anything artificial.

## Recorded while dim

The dip catalogue's event times are its first and last marked measurements, not a dip's beginning and end, so they
cannot say whether a recording fell in a dip. The light curves can. `tools/gaia_curves.py` read 284 stars, judging
each by its best-placed recording; a measurement more than 30 days from the recording says nothing about it.

| What Gaia saw on either side of the recording | Stars |
|---|---|
| Dim on both sides | 8 |
| The same, but in an eclipsing pair with a period shorter than the gap | 11 |
| Dim on one side, normal on the other | 25 |
| Normal on both sides | 101 |

Dim on both sides is not proof that the star stayed dim between. These stars were picked partly for having marked
measurements on both sides, so 8 in 284 is not a rate.

## The ranked list

`tools/gaia_rank.py` ranked those 8 with 70 of the stars the telescopes were aimed at. Four are left once known
variables, close doubles and jumps missing from the colour bands are set aside. All four come from the dip catalogue's
run list.

| | Gaia DR4 | G | What is odd | Seen from the ground (ASAS-SN)? |
|---|---|---|---|---|
| 1 | 5888663397135458688 | 14.8 | Faded by 0.034 mag at two visits 24 days apart, once in 5.5 years; and its motion shows an unseen companion on a 1,889 ± 231 day orbit, nearly edge-on | Can't tell |
| 2 | 5699333095409343488 | 15.0 | Faded by 0.08 mag for at least 166 days, and again by 0.07 later, bluer light more than redder | Yes, both times |
| 3 | 5875673182657899392 | 15.5 | 0.037 mag fainter at two visits 31 days apart, and 0.10 fainter four months later | Can't tell |
| 4 | 5986431283857170688 | 13.4 | Its motion bent by something unseen; its fadings ordinary | Yes: it repeats every 102 days |

**None is a discovery or a confirmed anomaly.** The order is by kind of evidence, not merit. ASAS-SN sees the second
star's fadings at the same two times, though a third or more of the light in its pixels is other stars'. The fourth is a slow variable star that no list checked here has. The first
and third are neither confirmed nor ruled out.

The first star's two oddities do not go together. Its orbit, drawn 200,000 times from Gaia's errors, puts the
companion's crossings near MJD 58153 and 59010; the fading was at 58364 to 58387, and 3 draws of 160,000 come within 60
days of it. So the companion was not in front when the star faded (corrected on 19 December 2026, after an earlier
reading of the orbit's correlations in the wrong order). Among stars of its brightness and colour, 32 have an edge-on orbit and as deep a fading: it is one of a
few dozen, not one of a kind.

**The method's checks.** The other four of the 8 dim-on-both-sides stars are known (an R Coronae Borealis star in the
Large Magellanic Cloud, two eclipsing pairs listed by OGLE, a listed variable), and were found again. One had been
listed here as odd until OGLE's period of 795.4 days was found to match its two fadings; the error is kept beside the
correction.

## Why the usual ON-OFF test cannot be used

This project's radio search calls a candidate only when a signal is in every ON look at the target and in no OFF look
elsewhere ([how it works](../doppler-drift-search/), [radio interference](../radio-interference/)). Nearly all the
census's stars are in Parkes' Galactic plane fields. Of the 3,922 named field centres, 2,932 were recorded once, with
no OFF look. **The ON-OFF test cannot be used on them.**

What could stand in for part of it is the receiver itself: all 13 beams record at once, 29 arcminutes or more apart and
14 arcminutes wide. A signal from the sky should be in the beam pointing at it and no other; interference from the
ground usually reaches several.

## The one-beam test

Built on 19 December 2026 (`tools/multibeam.py`,
[multibeam.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/multibeam.md)), and kept apart from the
ON-OFF search, whose rules it does not change.

### The rule

Each of the 13 beams is searched by this project's own search over the same 3.5 MHz block of channels.

1. **A block is inconclusive**, and nothing in it passes, unless all 13 beams are present, aligned, live and searched
   to the end. The search stops listing at 2,000 hits a beam, so a beam that reaches that has not been searched to the
   end.
2. **Every hit's own line**, its start and its drift, is measured in the spectra of the other 12 beams, whether or not
   the search listed anything there.
3. The hit is in **one beam** when no other beam shows more along that line than noise and what could leak in through
   the receiver's [published coma lobe](https://www.parkes.atnf.csiro.au/research/multibeam/instrument/description.html):
   4% of its strength in an inner beam, 8% in an outer one, before scaling by each beam's noise.

The idea is multibeam coincidence matching, worked out for FAST (Luan and others 2023). Their rule accepts a signal in
up to four touching beams; it is not used here, because Parkes' beams do not touch.

A check of the beam itself was written down before the scans it was measured on were read: passes in the same beam
that drift alike, lie a whole number of kilohertz apart, or wander along one line are tied, as the interference that
settled BLC1 was (Sheikh and others 2021). A tied pass is held back and counted, not called interference.

### What it was worth on development data

A first draw of 12 days, fixed before any was read, gave 23 drifting passes in one beam, all in beam 7 of one scan.
Six lay whole kilohertz apart and drifted together: one unsteady clock and its multiples. The rule by itself would have
let all 23 through; that is why the beam check exists. Of 4,200 signals planted in all 13 beams, as strongly
as each would show them, the search found 4,083 and the rule kept 4,025 in one beam: 99% of what the search finds.

An earlier version of these figures (1,155 real hits, 4 passing) was withdrawn, for faults the record lists.

### The measurement fixed beforehand: it failed

The test was then measured on 62 scans drawn at random on 34 of the days none of the rules was made from, fixed by the
files' addresses, sizes and server tags before any was read
([the sample](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/multibeam-validation.json)). In each
block, 140 signals were planted. The criterion: fit to use on a star if no more than 2 scans have a drifting pass that
is neither tied nor in a beam in trouble, and 90% or more of the strong plain, level and curved signals found are kept.

| | |
|---|---|
| Blocks read, and unusable | 186, and 66 |
| Drifting passes, untied, in no troubled beam | 35, in 21 scans |
| Strong (300) plain, level and curved signals found, then kept untied | 3,598, then 3,573 (99%; the mark was 90%) |

**21 scans against a limit of 2: the test as written is not fit to use on a star.** It keeps real signals, and lets
too much else through; the failed criterion is the result. Looked at again, 28 of the 35 passes reach 5 times the
noise when the other 12 beams are added together along the same track, where 0.3% of 1,995 empty places do: weak
interference in every beam, which a rule looking at one other beam at a time misses.

### Since then

These are development data: the scans the rule failed on, so a pass here would prove nothing, and a failure settles
it.

- **21 December 2026.** The other beams added together, and two channels of movement needed for a drift: together they
  leave 13 scans of 21. Real signals are not lost: 801 of 810 strong ones kept (98.9%). The limit is 2.
- **22 December 2026.** All six of beam 12's remaining passes were recorded on one of Breakthrough Listen's machines,
  which records beam 12's upper half, and some passes recur at the same frequency on different days. A rule rejecting a
  pass whose frequency comes back within 100 Hz on another day takes 9 of the 17 left, at a cost of 3.0% of real
  signals, and still leaves 6 scans. Not enough.

No unread day is left to prove a new rule on: the survey's days were used to make the rules and to measure them. A new
rule must be made on some days' scans and measured on unread scans of other days. The limit is not raised, and no beam
is left out to make it pass.

## Before any star's recording is searched

1. A rule that passes a measurement like the one above.
2. A pass that comes back in another recording of the same field (363 fields have two or more whole scans in the
   upper half of the band). It is never a candidate by itself.
3. Beam responses for each feed, from public data, before anything is said in watts about what the test would have
   seen.
4. The star's beam and the rule written down before the recording is read.

## What this cannot show

- Gaia's nearest measurement is typically days from a recording, so a signal tied to an event of hours or days would
  usually be missed.
- The radio search looks for narrow signals drifting up to 4 Hz/s. Adding Gaia does not let it find broadband or pulsed
  ones.
- The stars in recorded beams are not a fair sample of the sky.
- One dish cannot say which star in its beam sent a signal, so a signal would be counted once, with every star it could
  have come from.
- An unexplained star or signal is a candidate for others to observe, not a discovery.

## The code

| Step | Tool |
|---|---|
| The census, the light curves, the ranked list | [gaia_census.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_census.py), [gaia_curves.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_curves.py), [gaia_rank.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_rank.py) |
| The ranked stars in ASAS-SN; the first star's orbit | [gaia_ground.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_ground.py), [gaia_orbit.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_orbit.py) |
| Every Gaia star in the beams, scored | [gaia_everyone.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_everyone.py) |
| The one-beam test, the look in all 13 beams, the recurring-frequency rule | [multibeam.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/multibeam.py), [multibeam_look.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/multibeam_look.py), [multibeam_recur.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/multibeam_recur.py) |
| The search each beam goes through | [searching.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/searching.py) |

The stellar side of the work is on [Finding fading stars in Gaia DR4](../gaia-dr4-fading-stars/); the radio search's
benchmark against turboSETI and BLISS is the published report [Comparing radio-signal searches](../comparing-searches/).
Back to [the SignalSearch section](../).

## How to cite this page

Clinton, R. (2026). Unusual Gaia DR4 stars in Breakthrough Listen's radio beams: a census and a one-beam test.
SignalSearchYoke, ryanclinton.uk. https://ryanclinton.uk/astro/signalsearch/radio-archive-stars/ (first published 22
December 2026).

This page describes ongoing work and is not a deposited report. The radio search it would use is measured in
*Comparing radio-signal searches on Breakthrough Listen data*, version 1.13,
[doi:10.5281/zenodo.24709150](https://doi.org/10.5281/zenodo.24709150).


Every version of this page's source, with its date: [its history on GitHub](https://github.com/Ryan-Clinton/SignalSearchYoke/commits/main/docs/site/radio-archive-stars.md). The GitHub links on this page follow the current version; a published report's own commit and tag are in [reproducing the research](../reproducing-the-research/).

## References

- Gaia DR4, [ESA's Gaia archive](https://gea.esac.esa.int/archive/).
- Breakthrough Listen's [open data archive](https://seti.berkeley.edu/opendata) (Green Bank and Parkes).
- [ASAS-SN Sky Patrol](https://asas-sn.osu.edu/); VSX (AAVSO); OGLE's variable-star lists; AllWISE.
- Gaia DR4 dip candidate catalogue, [doi:10.5281/zenodo.25324447](https://doi.org/10.5281/zenodo.25324447).
- [gaia-dr4-anomalies](https://github.com/YourKey/gaia-dr4-anomalies).
- Tzanidakis and others (2025), [arXiv:2508.03964](https://arxiv.org/abs/2508.03964), ZTF dippers.
- Wlodarczyk-Sroka and others (2020), [arXiv:2006.09756](https://arxiv.org/abs/2006.09756), Gaia stars in Breakthrough
  Listen's beams.
- Breakthrough Listen's Exotica catalogue, [arXiv:2006.11304](https://arxiv.org/abs/2006.11304).
- SETI Commons: [pointing audit](https://github.com/torlakciksahin/seticommons/tree/HEAD/searches/bl-pointing-audit) and
  [bycatch search](https://github.com/torlakciksahin/seticommons/tree/HEAD/searches/bl-bycatch-eirp-limits).
- The Parkes 21 cm multibeam receiver, [instrument description](https://www.parkes.atnf.csiro.au/research/multibeam/instrument/description.html).
- Luan and others (2023), [arXiv:2301.10890](https://arxiv.org/abs/2301.10890), multibeam coincidence matching for FAST.
- Sheikh and others (2021), [arXiv:2111.06350](https://arxiv.org/abs/2111.06350), the analysis of BLC1.
