+++
title = "Finding fading stars in Gaia DR4 epoch photometry: method, tests and results"
description = "Searching Gaia DR4 light curves for stars that dim: fixed rules, planted-fade tests, ASAS-SN, ZTF and TESS checks, and what is still not explained."
author = "Ryan Clinton, independent researcher"
date = 2026-12-22
updated = 2026-12-22
subject = "gaia"
image = "gaia-funnel.png"
based_on = ["https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/", "https://www.ztf.caltech.edu/", "https://doi.org/10.17909/t9-r086-e880"]
+++
**Status:** Ongoing research: not yet in a published report; counts as of 22 December 2026. Independent research, not peer reviewed.

Gaia's fourth data release (DR4, 2 December 2026) gives, for the stars it released them for, each brightness measurement one by one (its epoch photometry). Hidden in
them are stars that dimmed. Most dim for ordinary reasons: a companion star passing in front, a known kind of
variable, a fault in the measurement. This search is for the few left once all of those have been tried. It began on
20 December 2026 and is ongoing: what follows is the method, how it was tested, and where the counts stood on 22
December 2026. None of it is a published finding yet, and none of it has been peer reviewed.

The working record, every step and correction in order, is
[gaia-fades.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/gaia-fades.md); the steps, and the
words for how sure a result is, are in
[stellar-workflow.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/stellar-workflow.md).


## Key findings

![The funnel of the Gaia DR4 fading-star search: 2,479,160 stars with enough measurements, 1,598,684 single in Gaia's images, 13,720 that faded by the rules, 3,834 not in VSX, 892 of no kind Gaia names, and 529 with a fade a second measurement confirms](figures/gaia-funnel.svg)

- **The funnel:** 2,479,160 stars with enough measurements, down to 892 that faded by fixed rules and that neither VSX
  nor Gaia names; 529 of them have a fade a second Gaia measurement confirms.
- **The rules were tested** on ordinary stars with nothing added (0.8% pass the first rule) and on fades planted in
  real light curves.
- **As of 22 December 2026,** 114 short fades and 35 long ones are not explained by the searches so far, which is
  not a discovery: it is where the searches stop.
- **Ranking stars by rarity** mostly finds eclipsing binaries: of the 489 it called oddest by fading, 451.

## Why ranking stars by rarity finds eclipsing binaries

The obvious way to look for strange stars is to rank each by how rarely stars like it fade as far. This project tried
that first, and it does not find a star like Tabby's star (KIC 8462852). Of the 489 stars that ranking called oddest
by fading, 451 are eclipsing binaries to Gaia: in the stars this search reads, the rarest places in the distribution are full of them.

It also misses the events it was meant to find: with made-up dips put into real stars' measurements, it found 4% of
the 10-day dips of 0.2 mag that Gaia measured. A trial on Tabby's star showed the same from the other side: Gaia has
93 G measurements of it, the faintest 1.7% down, and against about 5,000 roughly main-sequence variables within 3
degrees it ranks 652nd by its deepest dip
([the trial](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/gaia-dr4-proposal.md)).

So the search was turned round: set the known kinds aside first, and fix the bar before looking.

## The funnel and its fixed rules

The stars are those north of −5 degrees and brighter than G 14. A star is listed when:

- its faintest measurement is 10 times its usual scatter or more below its usual light, in G, in Gaia's blue band (BP)
  and in its red band (RP) alike, and 0.05 mag or more in G;
- Gaia's images show a single star;
- it is not in VSX, the list of known variable stars, and Gaia gives it no class of variability.

| | Stars |
|---|---|
| With enough measurements to judge | 2,479,160 |
| of them single in Gaia's images | 1,598,684 |
| that faded so | 13,720 |
| and not in VSX | 3,834 |
| and of no kind Gaia names | **892** |

They are stars to look at, not discoveries. Of the 892, 529 have a fade that a second Gaia measurement confirms. In
485 the fade was seen within a day (a short fade); in 44 the star was faint again on a visit more than a day later (a
long fade). Gaia alone does not show that those 44 stayed faint between visits: two short eclipses would look the
same, and the ground surveys tell them apart. Faults are looked for from the start: of 659 confirmed fades with 5
neighbouring stars or more measured at the same moments, in none did a fifth of the neighbours dim.

## How the rules were tested

**Ordinary stars with nothing added.** The real measurements of 4,795 random northern stars were put through the rules
unchanged. Their summaries come back as Gaia published them, and 0.8% pass the first rule.

**Fades planted in real light curves.** Made-up fades were put into the same stars' measurements, at Gaia's own
observing times (`tools/gaia_inject.py`). "A measurement falls in it" means at half its depth or more.

| Put in | A measurement falls in it | Found by the ranking, of those | Found by the new rule, of those |
|---|---|---|---|
| A dip of 2 days, 0.2 mag | 4% | 2% | 74% |
| A dip of 10 days, 0.1 mag | 21% | 0% | 54% |
| **A dip of 10 days, 0.2 mag** | 22% | 4% | **74%** |
| A dip of 10 days, 1 mag | 21% | 54% | 87% |
| A dip of 200 days, 0.2 mag | 100% | 4% | 74% |
| A steady fade over all the years, 0.2 mag | 100% | 66% | 0% |
| A flare of 2 hours, 0.2 mag | 0.2% | 45% | 0% |

Taken on through the later checks, the cost is in the second measurement: of 10-day dips of 0.2 mag that a
measurement falls in, 74% are taken by the rule and 40% confirmed by a second measurement, and the other checks cost
almost nothing. The stars this loses are not thrown away; they are the once-measured queue below. A made-up fade
cannot be asked what VSX or Gaia's classes would have made of it, so that loss is not in these figures, and they are
the most to be hoped for.

## Explaining each fade

Every confirmed fade goes through searches for an ordinary explanation, each its own tool:

- **A period from the fade** (`gaia_fades_period.py`): timed from the middle of Gaia's fade, is the star faint
  whenever a period says so, in Gaia, ASAS-SN and ZTF? Periods up to 200 days for eclipses of hours, 20 to 2,000 days
  for eclipses of days.
- **Dips at any phase**, **every fade at once**, **repeats at the period of Gaia's orbit**, and **Gaia's orbit putting
  the stars in line at the fade** (`gaia_fades_dips.py`, `gaia_fades_events.py`, `gaia_fades_repeats.py`,
  `gaia_fades_orbits.py`), the orbit found from the star's motion with no use of its light.
- **Blue and red support** (`gaia_fades_bands.py`). Gaia measures the bands with different detectors, so a real fade
  should fall in both. Support does not prove a fade is the star's own: a fault in all three bands would pass.

The good measurements of every survey count against an eclipse, whether or not that survey sees one.

**The control is the whole chain** (`gaia_fades_control.py`). Real stars' visits are shuffled whole and put through
every search and the grading. Of 200 such stars, 194 came out with no explanation and none as seen to repeat, so fewer
than about 1.5 in 100 would earn that grade by chance. It shows what shuffled light does, not what a star that truly
changes in some other way does.

## Cross-checks against ASAS-SN, ZTF and TESS

ASAS-SN and ZTF watch the northern sky every few nights, and see what Gaia's visits miss: Gaia passes a star about 86
times in the years it watched, in pairs, so four in five 10-day dips go by unseen.

TESS watches continuously for weeks, and is the firm test. A TESS pixel is 21 arcseconds wide, so three questions
follow:

- **Which period?** (`gaia_tess_period.py`). Each eclipse a period foretells is judged by itself: one well measured
  and absent rules the period out, however many others came.
- **When?** (`gaia_tess_times.py`). Every eclipse is fitted together. The same eclipses timed from MIT's quick-look
  light curves (QLP) and from light made here from TESS's images agree by 1.5 errors or less for all seven stars with
  both.
- **Which star?** (`gaia_tess_pixels.py`). The light missing in eclipse is placed among the stars Gaia lists nearby.
  The check was itself tested with eclipses drawn with TESS's measured star images (`gaia_tess_inject.py`): put in the
  star, it was named alone in all 67 tries; put in a neighbour, the star was wrongly named in 4 of 396 tries, all with
  the neighbour under a pixel away.

Light made from the images (`gaia_tess_images.py`) found planted dips 58 times in 62 at 0.06 mag or more, 16 in 21 at
0.04 and never at 0.02, so only dips deeper than 0.04 mag are used from it. Where a star's light rests on this
project's own sums, other teams' light curves (TGLC, CDIPS, QLP, TESS-SPOC, eleanor) bear out all four eclipsing stars
graded so.

## The grades, and what each means

Every star has one grade (`gaia_fades_confidence.py`), whichever search gave its period. The words are used in this
sense only:

| Grade | Means | Does not mean |
|---|---|---|
| **firm: seen to repeat** | two surveys or more, each alone, see eclipses at the period, Gaia's fade being one; or Gaia's orbit has the period and a survey sees an eclipse besides | that every fade of the star is explained |
| **firm: eclipses in TESS** | TESS's eclipses, found without the fade, put one at Gaia's fade, and the pixels are consistent with the star itself | that the pixels prove whose the light is |
| **joint fit** | TESS's eclipses fit a period only with Gaia's fade among them | an independent test: the fade helped choose the period |
| **provisional** | one survey alone, Gaia's orbit lined up, or only a possible period | an explanation to report as found |
| **a companion in Gaia's window** | every pass of the fade had a near-equal companion at the edge of Gaia's window along the scan | that the star did not fade: the likelier cause, not the only one |
| **not explained** | nothing tried so far explains it | inexplicable, or new |

The companion grade came from tests fixed before they ran (`gaia_scan_companions.py`). The first failed. A second
lead, found after looking, was fixed and tested afresh on 400 other stars not chosen for their fades, and passed: 161
had more of their edge passes deep than of their other passes, 113 fewer (p 0.002). Only then were two stars given the
grade.

## The stars measured only once, kept apart

351 stars faded only on single Gaia measurements. One measurement can be a fault, so they are kept out of the graded
counts and checked first against what ASAS-SN or ZTF saw at that moment (`gaia_fades_single.py`). As of 22 December
2026, 14 were seen by another survey at the moment, 15 were faint in another within a day, 11 were not seen, 41 are
likely artefacts, and for 270 no other survey measured the star then, 229 of them with all of Gaia's bands supporting
the fade.

Those 229 were searched for dips at any phase and graded: 88 repeat. With each fade moved 3 to 50 days as a control, 4
do. So about 84 of the 88 are eclipsing binaries whose eclipse Gaia caught, and some 4 are luck, which ones not known.
TESS has since timed 71 of the 88, every one agreeing with the ground's period. Of the 88, 28 are in a checked list of
eclipsing binaries and 6 in none of the lists searched; four of those six are timed in TESS with the eclipses on the
star itself. They are eclipsing binaries the lists searched do not hold, not new ones.

## Where the search stands, as of 22 December 2026

Written from the records by `tools/status.py`
([status.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/status.md)), never by hand:

| Grade | Short fades | Long fades |
|---|---|---|
| firm: seen to repeat | 259 | 3 |
| firm: eclipses in TESS, the fade in one | 41 | 1 |
| joint fit: eclipses in TESS at a period that needed the fade | 4 | 0 |
| provisional: one survey | 17 | 0 |
| provisional: Gaia's orbit | 25 | 0 |
| provisional: possible | 23 | 5 |
| a companion in Gaia's window | 2 | 0 |
| not explained | 114 | 35 |
| **all** | **485** | **44** |

The grades say what explains a fade, not whether the star is new; that is asked separately (`gaia_known.py`). The
counts move as steps are run again, and each change is written beside the star's finding with its date.

## What "not explained" does and does not mean

"Not explained" is the end of the searches so far. It says what has been tried and why each failed; it does not say
the star is inexplicable, or that something new has been found.

**Stars come off the list as the searches go on.** The 33 short fades of 0.08 mag or more left not explained were each
given Gaia's dated velocities, the infrared, a century of Harvard's photographic plates (DASCH) and every table in
VizieR. One turned out to be a published young star: 2068318948239115008 is VOS 321, one of Vioque and others' new
Herbig stars (2022), so its dips are a young star's, not a new kind of thing.

**Claims are withdrawn in the open.** Four stars once named here as repeating at Gaia's orbital period were withdrawn
when a fair comparison showed 158, 82, 58 and 91 sets of made-up fades in 1,000 doing as well. The claim and its
withdrawal both stay in the record.

**Not listed is not new.** A star not in the lists asked may still be in a paper, or a list not searched.

## Some of the stars

A star gets a page of its own here when there is a reviewed finding to say.

- **Gaia DR4 4474736351929729024**, a giant that lost 40% of its light in April and May 2017, with no repeat in 1,127
  nights since ([its page](../gaia-4474736351929729024/)).
- **Gaia DR4 469659419765261312**, a very red giant eclipsed every 904.6 ± 0.4 days, next centred on 17 January 2027,
  04:30 UTC ± 18 hours ([its page](../gaia-469659419765261312/)).
- **NGC 957 167** (Gaia DR4 458026719880692096), a hot star fading again since about August 2026
  ([its page](../ngc-957-167/)).
- **Gaia DR4 1983808186729549696**, eclipsed every 1,556 days, in the published report
  [Four eclipsing binary stars](../four-eclipsing-pairs/).

The settled eclipsing binaries are gathered on [their own page](../eclipsing-binaries-gaia-dr4/), and the TESS method
on [TESS eclipse checks](../tess-eclipse-checks/). Stars worth watching go as suggestions to
[TelescopeYoke](https://github.com/Ryan-Clinton/telescopeyoke), a 150 mm telescope in Northern Ireland; the coming
eclipses are on [Observing in 2027](../observing-2027/). The same Gaia tables feed the search for
[unusual stars in the radio archive](../radio-archive-stars/).

## Limitations

- **Gaia's few visits.** Four in five 10-day dips go unseen, and no rule mends that.
- **Dips under 0.1 mag are mostly missed**, and Tabby's star has many of those. Steady fades are invisible to the new
  rule.
- **The north only, brighter than G 14**, single stars only; a star in a close pair is left out whatever it does.
- **The pixel check is wrong about 1% of the time** where a neighbour lies under a pixel away.
- **Four short fades rest on a joint fit**, not an independent test.
- **The lists asked are incomplete**: SIMBAD's servers were down for much of the work, and some VizieR replies were cut
  short.
- **The records are not published.** What can be reproduced from the repository alone is in
  [reproducing-results.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/reproducing-results.md#the-stellar-work);
  see also [reproducing the research](../reproducing-the-research/).

## The code

Open-source Python; each tool's docstring is the authority on its options.

| Step | Tool |
|---|---|
| The fades, their light curves, the ranking; planted fades | [gaia_fades.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_fades.py), [gaia_inject.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_inject.py) |
| Periods, dips, colours, the control | [gaia_fades_period.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_fades_period.py), [gaia_fades_dips.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_fades_dips.py), [gaia_fades_bands.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_fades_bands.py), [gaia_fades_control.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_fades_control.py) |
| The grades | [gaia_fades_confidence.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_fades_confidence.py) |
| TESS | [gaia_tess.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_tess.py), [gaia_tess_period.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_tess_period.py), [gaia_tess_times.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_tess_times.py), [gaia_tess_pixels.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_tess_pixels.py), [gaia_tess_inject.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_tess_inject.py) |
| Once-measured fades; a companion in the window | [gaia_fades_single.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_fades_single.py), [gaia_scan_companions.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_scan_companions.py) |
| Already listed?; the status page | [gaia_known.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_known.py), [status.py](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/status.py) |

Back to [the SignalSearch section](../).

## How to cite this page

Clinton, R. (2026). Finding fading stars in Gaia DR4 epoch photometry: method, tests and results. SignalSearchYoke,
ryanclinton.uk. https://ryanclinton.uk/astro/signalsearch/gaia-dr4-fading-stars/ (first published 22 December 2026).

This page describes ongoing work and is not a deposited report. The published report it links to: *Four eclipsing
binary stars characterised with Gaia DR4 and ASAS-SN*, version 1.2,
[doi:10.5281/zenodo.25539040](https://doi.org/10.5281/zenodo.25539040).


Every version of this page's source, with its date: [its history on GitHub](https://github.com/Ryan-Clinton/SignalSearchYoke/commits/main/docs/site/gaia-dr4-fading-stars.md). The GitHub links on this page follow the current version; a published report's own commit and tag are in [reproducing the research](../reproducing-the-research/).

## References

- Gaia DR4: epoch photometry, orbits and velocities, [ESA's Gaia archive](https://gea.esac.esa.int/archive/).
- [ASAS-SN Sky Patrol](https://asas-sn.osu.edu/); the [Zwicky Transient Facility](https://www.ztf.caltech.edu/),
  through IRSA.
- TESS: MIT's Quick-Look Pipeline (QLP), [doi:10.17909/t9-r086-e880](https://doi.org/10.17909/t9-r086-e880); TESS
  images and TGLC, CDIPS, TESS-SPOC and eleanor light curves, through MAST.
- VSX (AAVSO), SIMBAD and VizieR; AllWISE and NEOWISE; [DASCH](https://dasch.cfa.harvard.edu/), Harvard's plates.
- Kostov and others (2025) and IJspeert and others (2024), eclipsing binary candidates in TESS.
- Vioque and others (2022), new Herbig stars.
- An [ASAS-SN search for dimming stars](https://arxiv.org/abs/2507.19594).
