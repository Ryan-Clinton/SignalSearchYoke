+++
title = "Checking Gaia DR4 eclipsing binaries with TESS: eclipse timing and pixel-level source location"
description = "How TESS light curves and images test eclipsing binaries found from Gaia DR4 fades: which period, when each eclipse falls, and which star dims."
date = 2026-12-22
updated = 2026-12-22
subject = "eclipsing"
author = "Ryan Clinton, independent researcher"
based_on = ["https://doi.org/10.17909/t9-r086-e880", "https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/"]
+++
**Status:** The method and its tests; the four published stars' TESS timings are from the report version 1.1, [doi:10.5281/zenodo.25485507](https://doi.org/10.5281/zenodo.25485507); the rest is ongoing research. Independent research, not peer reviewed.

**Gaia caught a star fading. Was it an eclipse, and if so, whose? TESS, which watches
each patch of sky it observes for weeks at a time, with gaps between, rather than on a few passes, can often answer both. This page is how SignalSearchYoke uses TESS to test
eclipsing binaries found from Gaia DR4 fades: finding the period, timing the eclipses to the minute, and locating the
star that dims in TESS's pixels, with the checks that say how far each step can be trusted.**

Part of this is published, in the TESS section of the report
[Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN](../four-eclipsing-pairs/) (version 1.1,
[doi:10.5281/zenodo.25485507](https://doi.org/10.5281/zenodo.25485507)). The rest is ongoing work, recorded with its
dates in [gaia-fades.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/gaia-fades.md#what-tess-saw-of-the-stars-with-no-explanation)
and run in the order of [the stellar workflow](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/stellar-workflow.md),
steps 9 to 13.

## Why TESS

Gaia passes a star about 86 times in the years it watched, in pairs, so four in five dips of 10 days go by unseen. A
fade Gaia did catch is a moment, not a light curve. Surveys that look every few nights (ASAS-SN, ZTF) or for weeks at a
time (TESS, in the sectors it observed) are what turn a moment into an eclipse with a period. TESS's light has two things the ground surveys lack: it
watches without the nightly gaps, so an eclipse can be seen whole, and its images can be taken apart pixel by pixel.

Its weakness is the pixel itself. **A TESS pixel is 21 arcseconds wide**, so the light in it can belong to several
stars, and a dip in a star's light curve may be a neighbour's eclipse. Every check below is built around that.

## Step one: what TESS watched

[`tools/gaia_tess.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_tess.py) asks TESS about
each star by place and brightness. For the 150 stars with no explanation from the ground searches, on 20 December
2026: 149 had an answer, 146 were covered, and 115 have a light curve from MIT's Quick-Look Pipeline (QLP), watched
for 85 days each in the middle case. In 103 a dip as deep as Gaia's would have shown. **34 show a dip** that is in the
light as measured and in the light with slow changes taken out, and not beside a gap.

### Light curves made from the images

For the 31 that TESS covered but MIT made no light curve of, one is made from TESS's images
([`tools/gaia_tess_images.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_tess_images.py)):
the 3 by 3 pixels round the star, less the sky, with moments of scattered light left out. Tried on 12 stars that have
both kinds of light curve, it found 6 of their 7 dips, and every false one was 0.034 mag deep or less, so only dips
deeper than 0.04 are used from it.

Since that limit was chosen on those 12, it was tested again on others: dips of known depth and length planted in the
images themselves, in 60 sectors of stars not among the 12. Of the 102 planted where TESS watched whole, 58 of 62 of
0.06 mag or more were found, 16 of 21 of 0.04, and none of 0.02, from 3 to 24 hours long, each as deep as it went in.
The same sectors with nothing planted show dips of 0.04 or more 1.4 times in 100 days, some of them real. **So one dip
from the images is a lead, and a period needs several.**

### Eclipses that detrending removes

A dip at first counted only if the light with slow changes taken out had it too, and that takes out eclipses of ten
hours and more: one star's eclipses of 0.20 mag lasting 40 hours, seen twice, were gone from it. A dip in the light as
measured now counts where the light is level and quiet either side and is seen coming back on both sides before any
pause of 4 hours or more. 51 of 2,007 such dips count.

## Which period?

[`tools/gaia_tess_period.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_tess_period.py)
asks which periods, from half a day to 2,000 days, put TESS's dips and Gaia's fade in one eclipse. **Each eclipse a
period foretells is judged by itself:** one well measured and absent rules the period out, however many others came.
The first version counted normal measurements over all eclipses together, and so could pass a period with a whole
eclipse missing; that was mended.

**Two kinds of eclipse.** An eccentric pair's two eclipses can be alike in depth but unevenly spaced, and a search that
takes every dip as one kind finds no period for it. Where one kind leaves no period settled, the dips are split at the
widest step in depth, the kind holding Gaia's fade is searched by itself, and a period counts only if the other kind's
dips all fall at one place round it. Seven stars gained a period this way, all found again with the fade held back.

**Is the fade a test, or did it choose the period?** The search is run again with Gaia's fade, and every measurement
within a day of it, held back. For nine of the first eleven stars TESS explained it finds the same period from TESS
and the ground alone, so Gaia's fade is a test of it. Where it does not, the result is called a **joint fit**: the
fade helped choose the period, so it is not an independent test.

**Chance.** With Gaia's fade put at 100 made-up times, a settled period is still found 1 to 4 times for six of the
stars, so the fade agrees with TESS's dips by more than luck. For two others it is 89 and 22 times: there the fade
says little, and the period rests on TESS's own eclipses.

**Where it stops.** A star with a single TESS dip is not explained by it: in 13 stars TESS caught only one, and up to
75 periods are left.

## When? Timing eclipses to the minute

[`tools/gaia_tess_times.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_tess_times.py) fits
every eclipse of a kind together on the measurements themselves, and **times an eclipse only where it shows by itself,
5 errors deep**. Before that rule, an eclipse that was watched but did not happen could be fitted with no depth and
move the period; that case is kept as a test.

Getting the clock right matters at this precision:

- TESS gives the times of its full images for the middle of each chip, so light curves made from the images are put
  right for each star, by up to 41 seconds a sector.
- MIT's light curves come right already: QLP puts each star there from TESS's own path, and the sectors it got wrong in
  2024 (74 to 79) are held in its corrected version 2. Until 21 December 2026 a correction was added to MIT's as well;
  taken off, every middle moved by under 0.35 minutes and every period by less than its error.
- All times are at the Sun's centre of mass, in TDB. Gaia's are put there from TCB (about 20 seconds), and ASAS-SN's
  and ZTF's too.

**Two light curves, one answer.** The same eclipses timed from MIT's light curves and from light curves made from the
images agree for all seven stars with both, by 1.5 errors or less: the middles by 0.03 to 1.5 minutes, the periods
within their errors. For HD 215323, MAST's own light curves from the images (TESS-SPOC) give both kinds of eclipse
within half a minute of these (−0.24 ± 0.60 and +0.15 ± 0.41 minutes).

### Checked against a published ephemeris

In the report, TESS's light of three shorter pairs was timed afterwards, starting from ASAS-SN's period and time, and
not used in the fits. Each kind of eclipse was timed by itself:

| Gaia DR4 | TIC | Eclipse | Eclipses in TESS | Period in TESS, days | Period from ASAS-SN, days |
|---|---|---|---|---|---|
| 519576350012736640 | 278856234 | at phase 0 | 6 | 20.564319 ± 0.000011 | 20.564346 ± 0.000031 |
| 519576350012736640 | 278856234 | second | 11 | 20.564339 ± 0.000005 | 20.564346 ± 0.000031 |
| 523649593913651072 | 283142658 | at phase 0 | 7 | 12.354090 ± 0.000005 | 12.354078 ± 0.000009 |
| 523649593913651072 | 283142658 | second | 7 | 12.354073 ± 0.000006 | 12.354078 ± 0.000009 |
| 2198402757348761344 | 329760374 | at phase 0 | 21 | 7.758335 ± 0.000002 | 7.758320 ± 0.000013 |
| 2198402757348761344 | 329760374 | second | 20 | 7.758334 ± 0.000003 | 7.758320 ± 0.000013 |

The six fitted middles agree with ASAS-SN's ephemerides within 0.6 nominal combined errors. Each of the 72 timed
eclipses was also compared by itself: all 72 are within 2 nominal combined errors, the furthest 1.9 away. TESS's
periods agree with ASAS-SN's within 1.2 errors, with errors 2 to 8 times smaller. TESS also settled which eclipse of
519576350012736640 is the deeper, in its red light, in 4 of the 4 sectors that saw both kinds: the second, 0.668 ±
0.012 mag against 0.579 ± 0.007. The errors are combined as if independent, though ASAS-SN's epoch and period errors
may be correlated.

![The brightness of Gaia DR4 519576350012736640 (TIC 278856234) from ASAS-SN folded on its 20.56-day period, with close views of its two eclipses, whose depths TESS later told apart](https://ryanclinton.uk/astro/signalsearch/four-eclipsing-pairs/519576350012736640-1280.png)

## Which star? Locating the eclipse in TESS's pixels

[`tools/gaia_tess_pixels.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_tess_pixels.py)
takes TESS's images in eclipse from those just outside it, and puts the missing light on each star Gaia lists nearby.
The star that can account for the missing light, in place and in amount, is the one that dims. For the first eleven
stars TESS explained, the missing light is consistent with the star itself, within 0.22 pixels (0.1 is the least
error allowed), in every sector looked at, and with no other star Gaia lists.

### How often it names the wrong star

That rests on a star's image in TESS being round, which it is not quite. So it was tested
([`tools/gaia_tess_inject.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_tess_inject.py),
21 December 2026). For the 50 stars the check calls the star itself, eclipses were planted in their own cutouts, drawn
with TESS's measured image of a star at that place on the chip (the published models, read with the TESS_PRF
package), at times where no real eclipse is:

- **Planted in the star:** named, and named alone, in all 67 tries.
- **Planted in a neighbour (396 tries):** the star was wrongly named alone 4 times: 3 of 70 with the neighbour under
  half a pixel away, 1 of 141 from half a pixel to one, and none of 185 farther.

So a star called itself is wrong in about 1% of such cases, all where a neighbour under a pixel away could give the
light; beyond a pixel, never in these tries. The four wrong calls are in two stars, and in their real eclipses the
neighbours would have to lose more than all their light, so those two calls stand.

### When it is a neighbour

The check earns its keep when the answer is no. 2163449213987812480 has only 39% of the light in its TESS pixel. Its
images show dips of 0.02 to 0.05 mag, changing from sector to sector; timed by hand, 16 in sectors 55 and 56 keep
3.0964 days, and the pixels put the missing light on another star 3.9 pixels (about 80 arcseconds) away, a hot star of
G 10.0. That neighbour's own QLP light curve (TIC 329961654), folded at the period, shows the eclipses at 0.13 to 0.14
mag in every sector from 55 to 83. Gaia, which sees the two apart, saw 2163449213987812480 fade by itself, so its fade
is not explained by the neighbour's eclipses.

### Other teams' light curves

Five stars' TESS light came only from this project's sums of the images round them, neighbours and all. MAST holds
other teams' light curves made other ways (TGLC, CDIPS, TESS-SPOC, QLP and eleanor), and each was folded on this
project's timing
([`tools/gaia_tess_others.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_tess_others.py)).
All four graded eclipses in TESS are borne out: 2023476195457529984 (0.170 here; 0.138 to 0.164 in QLP, CDIPS and
TESS-SPOC), HD 215323 (0.268 here; 0.182 to 0.228), 3331393517745132416 (0.052 here; 0.048 to 0.070) and
2013159546557433344 (0.141 here; TESS-SPOC 0.144 and QLP 0.100 in two sectors, while one QLP sector covering an eclipse
shows nothing, 0.001 ± 0.0004: a sector still to look at).

## What TESS must show to explain a fade

Timing and pixels are put together in one rule (`tess_says` in
[`tools/gaia_fades_confidence.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_fades_confidence.py)):

1. Every faint time of Gaia's fade falls in an eclipse, each kind of eclipse with its own pixels saying it is the
   star's.
2. The fade is no deeper than twice what such an eclipse can take off the star, TESS's depth put back by the star's
   own share of the light in its pixel.
3. One faint time in an eclipse does not explain another a day later, and an eclipse of 0.005 mag does not explain a
   fade of 0.6.

A star that passes is graded **firm: eclipses in TESS**, or **joint fit** where the period needed the fade. A star
whose own eclipses in TESS leave Gaia's fade out is **in conflict**, with its earlier grade kept beside, and looked at
again. An eclipsing pair whose eclipses miss Gaia's fade stays **not explained**: the fade is then something more. As
[status.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/status.md) stood on 22 December 2026, 42
stars are firm by eclipses in TESS and 4 are joint fits. The words are defined in
[the workflow](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/stellar-workflow.md#how-sure-the-words).

## Limits

- **The pixels are consistent with the star, not proof.** The measured error rate is about 1% where a neighbour lies
  under a pixel away.
- **TESS's depths include neighbours' light**, so they need not match Gaia's or ASAS-SN's, and light curves made from
  the images take in all of 3 by 3 pixels.
- **Short coverage limits long periods.** A single dip leaves many periods open, and some stars' sectors have no light
  curve yet: 56 stars with covered sectors had none from MIT when read again.
- **A joint fit is not an independent test**, and is never reported as one.
- **The steps have had blind spots,** four of them found and mended on 21 December 2026; others may remain.
- **Ongoing work is not reviewed.** Only the report's TESS section is published; a corrected version of that report is
  being prepared and reviewed, and until then its numbers here are those of version 1.1.

## Data you can use

The [version 1.1 record on Zenodo](https://zenodo.org/records/25485507) holds the TESS light curves the report timed,
as MAST serves them, the latest version of each sector (`hlsp_qlp_tess_ffi_*.fits`): TIC 278856234 in sectors 18, 24,
25, 52, 58, 78, 79, 85 and 86; TIC 283142658 in sectors 18, 24, 58 and 78; TIC 329760374 in sectors 16, 17, 56, 57,
76, 83 and 84. Beside them are `eclipses.csv` (each eclipse's epoch, period, depth and length from ASAS-SN, with
errors), `predicted.csv` (the eclipses to come), `measurements.csv` (every ASAS-SN measurement used), `results.json`
(every number in the report, the TESS timings among them), `earlier_catalogues.tsv` (Kostov and others' and IJspeert
and others' rows for the three stars), and the source code at the commit the report was made from. The TESS steps
for the ongoing work are in the repository's tools, linked above, with their tests.

**Related pages:** [the eclipsing binaries found from Gaia DR4 fades](../eclipsing-binaries-gaia-dr4/) ·
[the report](../four-eclipsing-pairs/) · [the fading-star search](../gaia-dr4-fading-stars/) ·
[TYC 3625-1772-1](../tyc-3625-1772-1/) · [reproducing the research](../reproducing-the-research/) ·
[the SignalSearch front page](../)

The Zenodo records are under the Creative Commons Attribution 4.0 licence (CC BY 4.0): reuse them with credit to the record.

## How to cite this page

Clinton, R. (2026). Checking Gaia DR4 eclipsing binaries with TESS: eclipse timing and pixel-level source location.
SignalSearchYoke, ryanclinton.uk. https://ryanclinton.uk/astro/signalsearch/tess-eclipse-checks/ (first published 22
December 2026).

For the published TESS timings, cite the report: Clinton, R. (2026). *Four eclipsing binary stars characterised with
Gaia DR4 and ASAS-SN, one with a 4.3-year period*, version 1.1. Zenodo.
[https://doi.org/10.5281/zenodo.25485507](https://doi.org/10.5281/zenodo.25485507)


Every version of this page's source, with its date: [its history on GitHub](https://github.com/Ryan-Clinton/SignalSearchYoke/commits/main/docs/site/tess-eclipse-checks.md). The GitHub links on this page follow the current version; a published report's own commit and tag are in [reproducing the research](../reproducing-the-research/).

## References

- TESS: Ricker and others 2015, JATIS 1, 014003. This page includes data collected by the TESS mission, obtained from
  MAST.
- Quick-Look Pipeline: Huang and others 2020, RNAAS 4, 204 and 206; Kunimoto and others 2021, RNAAS 5, 234; light
  curves [doi:10.17909/t9-r086-e880](https://doi.org/10.17909/t9-r086-e880).
- Gaia Collaboration, Gaia Data Release 4 (2026), and Data Release 3: Vallenari and others 2023, A&A 674, A1. This work
  has made use of data from the European Space Agency (ESA) mission Gaia, processed by the Gaia Data Processing and
  Analysis Consortium (DPAC). [Gaia archive](https://gea.esac.esa.int/archive/).
- ASAS-SN: Shappee and others 2014, ApJ 788, 48; Kochanek and others 2017, PASP 129, 104502; Hart and others 2023,
  arXiv:2304.03791.
- Kostov, V. B. and others 2025, ApJS 279, 50 (VizieR J/ApJS/279/50).
- IJspeert, L. W. and others 2024, A&A 691, A242.
- Clinton, R. 2026, Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN, version 1.1,
  [doi:10.5281/zenodo.25485507](https://doi.org/10.5281/zenodo.25485507).
