+++
title = "Eclipsing binaries found from Gaia DR4 fades, confirmed with ASAS-SN and TESS"
description = "Eclipsing binary stars found from fades in Gaia DR4 photometry: four in a published report, and more that TESS has settled since, each with how sure."
date = 2026-12-22
updated = 2026-12-22
subject = "eclipsing"
author = "Ryan Clinton, independent researcher"
based_on = ["https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/", "https://doi.org/10.17909/t9-r086-e880"]
+++
**Status:** Four stars are published research (report version 1.2, [doi:10.5281/zenodo.25539040](https://doi.org/10.5281/zenodo.25539040)); the pairs settled since are ongoing research, marked as such. Independent research, not peer reviewed.

**Most stars that fade in Gaia's fourth data release fade because a companion star passes in front of them. This page
is about those: the eclipsing binaries the SignalSearchYoke search has found from Gaia DR4 fades, how each was
confirmed, and how sure each is.** Four are in a published report. More have been settled since with TESS, and that
work is ongoing.

The search began as a hunt for stars that fade for no known reason, the kind of thing
[the fading-star page](../gaia-dr4-fading-stars/) describes. Eclipsing binaries are what it mostly finds. They are set
aside first, so that what is left is worth looking at, and on the way they become results of their own: periods
nobody had published, second eclipses, and periods others had wrong.

## The four of the published report

[Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN](../four-eclipsing-pairs/), version 1.2
([doi:10.5281/zenodo.25539040](https://doi.org/10.5281/zenodo.25539040)), published 22 December 2026 (first published 19 December 2026).

**How they were chosen.** Gaia DR4 has light curves of 20 measurements or more for 2,368,401 stars north of
declination -5 degrees with median G from 10.5 to 14. A star was kept if its greatest fading, in all three of Gaia's
bands, was as rare as 1 in 10,000 among stars of like brightness, colour and crowding: 202 stars. Of those, 46 looked
single in Gaia's images and were not in VSX. These four were picked from the 46 by eye, for sound periods and interest,
so they are not a complete sample of anything. Gaia's light chose them; the timing is from
[ASAS-SN](https://asas-sn.osu.edu/)'s nightly photometry from December 2014 to December 2026.

| Gaia DR4 | TIC | G | Period, days | Depth, mag | Second eclipse, mag |
|---|---|---|---|---|---|
| [1983808186729549696](../tyc-3625-1772-1/) (TYC 3625-1772-1) | | 11.5 | 1,556.1 ± 0.3 | 0.26 ± 0.01 | 0.10 ± 0.01 |
| 519576350012736640 | 278856234 | 12.3 | 20.56435 ± 0.00003 | 0.58 to 0.65 | 0.70 ± 0.06 at phase 0.577 |
| 523649593913651072 | 283142658 | 12.2 | 12.35408 ± 0.00001 | 0.64 ± 0.01 | 0.56 ± 0.01 at phase 0.727 |
| 2198402757348761344 | 329760374 | 13.8 | 7.75832 ± 0.00001 | 0.56 ± 0.02 | 0.18 ± 0.02 at phase 0.572 |

All four stars' changes in light are consistent with eclipsing binary systems. None of the four is in VSX, as of 19
December 2026, but each was partly known from elsewhere (below).

**The giant**, 1983808186729549696, is eclipsed every 1,556.1 days, about 4.3 years, and its next eclipse is in March
2027. It has [a page of its own](../tyc-3625-1772-1/).

### How the three shorter pairs were confirmed

Each was confirmed three ways, none of which leans on the others.

**ASAS-SN's light, fitted.** One shape, straight in and out with a flat floor, was fitted to all of a star's eclipses,
with errors from fitting again to whole eclipses drawn at random with repeats.

**A blind search.** A search of ASAS-SN's light for the box-shaped dip that fits best at any period from 2 to 100 days,
given no first guess, returned 20.565, 12.354 and 7.758 days, the same periods.

**Other periods do worse.** Folded at half each period, the light catches as many faded measurements but has the star
at its usual brightness in many places where it should be in eclipse (95, 216 and 76 times, against 18, 35 and 18 at
the report's periods). Twice each period misses 29 to 46% of the fading. The periods others had published miss most
of it: Gaia DR4's 64.40 days for 523649593913651072 catches 25 of 204 faded measurements, and ATLAS's 61.53 days for
2198402757348761344 catches 7 of 99.

**TESS's own light, not used in the fits.** MIT's Quick-Look Pipeline light curves were timed afterwards, each kind of
eclipse by itself, and compared with ASAS-SN's prediction:

| Gaia DR4 | Eclipse | Eclipses in TESS | Period in TESS, days | TESS minus ASAS-SN, minutes | Depth in TESS, mag |
|---|---|---|---|---|---|
| 519576350012736640 | at phase 0 | 6 | 20.564319 ± 0.000011 | -1 ± 8 | 0.579 ± 0.007 |
| 519576350012736640 | second | 11 | 20.564339 ± 0.000005 | -3 ± 9 | 0.668 ± 0.012 |
| 523649593913651072 | at phase 0 | 7 | 12.354090 ± 0.000005 | -1 ± 3 | 0.600 ± 0.005 |
| 523649593913651072 | second | 7 | 12.354073 ± 0.000006 | -2 ± 3 | 0.543 ± 0.004 |
| 2198402757348761344 | at phase 0 | 21 | 7.758335 ± 0.000002 | -1 ± 11 | 0.721 ± 0.006 |
| 2198402757348761344 | second | 20 | 7.758334 ± 0.000003 | 3 ± 9 | 0.309 ± 0.004 |

The six fitted middles agree with ASAS-SN's within 0.6 nominal combined errors, and each of the 72 timed eclipses lies
within 2 of them, the furthest 1.9 away. TESS's periods agree with ASAS-SN's within 1.2 errors, and are 1.5 to 7.6 times
more precise. TESS also settles what ASAS-SN could not: **the deeper eclipse of 519576350012736640 is the second**,
0.668 ± 0.012 mag against 0.579 ± 0.007 in TESS's red light, and so in 4 of the 4 sectors that saw both kinds. TESS's
depths include any neighbour's light within its 21-arcsecond pixels, so they need not match ASAS-SN's. How this TESS
work is done is on [the TESS checks page](../tess-eclipse-checks/).

![The brightness of Gaia DR4 519576350012736640 (TIC 278856234) from ASAS-SN, folded on its 20.56-day period, with close views of both eclipses](https://ryanclinton.uk/astro/signalsearch/four-eclipsing-pairs/519576350012736640-1280.png)

![The brightness of Gaia DR4 523649593913651072 (TIC 283142658) from ASAS-SN, folded on its 12.35-day period, with close views of both eclipses](https://ryanclinton.uk/astro/signalsearch/four-eclipsing-pairs/523649593913651072-1280.png)

![The brightness of Gaia DR4 2198402757348761344 (TIC 329760374) from ASAS-SN, folded on its 7.76-day period, with close views of the deep eclipse and the much shallower second one](https://ryanclinton.uk/astro/signalsearch/four-eclipsing-pairs/2198402757348761344-1280.png)

**Orbits that are not circles.** None of the second eclipses is half way round: they are 0.6 to 2.8 days from it. In a
circular orbit of these periods only the light's travel time would shift them, by minutes.

### What was known of them before

| Gaia DR4 | Known before | Added by the report |
|---|---|---|
| 1983808186729549696 | Its orbit (Gaia DR4), a companion in its velocities (Gaia DR3), one unconfirmed fade (Juenemann 2026) | That it eclipses and repeats; the period; the second eclipse; the dates to come |
| 519576350012736640 | A possible rotating star (ASAS-SN, as ASASSN-V J013719.92+673209.6). One unconfirmed fade (Juenemann 2026). Picked out as one that may eclipse, unchecked and with no period (Kostov and others 2025) | Its period and both eclipses, which show that it eclipses |
| 523649593913651072 | Eclipsing, with a period of 64.40 days (Gaia DR4). Picked out by the same program, unchecked (Kostov and others 2025) | A corrected period; both eclipses |
| 2198402757348761344 | Eclipsing, no period (Gaia DR4); "dubious" (ATLAS); an eclipsing candidate with no period in the part of the catalogue VizieR holds (IJspeert and others 2024) | Its period; both eclipses |

Version 1.0 of the report missed the two TESS searches by program, Kostov and others (2025) and IJspeert and others
(2024), which had picked out three of the stars first. Version 1.1 credits them, with the catalogues' own rows. No
measurement, period or conclusion of 1.0 changed.

## The pairs TESS has settled since (ongoing)

After the report, the fading-star search graded every star with a confirmed Gaia fade by what explains it, in the
words of [the project's workflow](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/stellar-workflow.md#how-sure-the-words).
TESS enters the grades in two:

- **firm: eclipses in TESS**: TESS's eclipses, timed and found without the fade, put one at Gaia's fade, and TESS's
  pixels are consistent with the star itself.
- **joint fit**: TESS's eclipses fit a period only with Gaia's fade among them. That is not an independent test of the
  fade, since the fade helped choose the period.

As [status.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/status.md) stood on 22 December 2026,
09:26 UTC, of the 529 graded stars, **42 are firm by eclipses in TESS** (41 short fades, 1 long) and **4 are joint
fits**. None of this is published; it is ongoing work, with the evidence in
[gaia-fades.md](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/gaia-fades.md#what-tess-saw-of-the-stars-with-no-explanation).

### The first eleven

The first stars TESS explained were among those the earlier searches had left unexplained. Eleven were timed from
TESS's light (as recorded on 20 and 21 December 2026):

| Gaia DR4 | G | Period, days | Depth, mag | Eclipses timed |
|---|---|---|---|---|
| 1924613916658248448 | 13.6 | 52.67121 ± 0.00003 | 0.15 | 2 |
| 2179905157832275200 | 13.2 | 46.75047 ± 0.00004 | 0.14 | 5 |
| 1854638896424423680 | 13.8 | 41.28087 ± 0.00013 | 0.12 | 2 |
| 2055833345183903616 (HD 192584) | 8.9 | 23.71448 ± 0.00001 | 0.08 | 7 |
| 3106148836991583232 (TYC 4804-1840-1) | 11.9 | 16.57219 ± 0.00001 | 0.06 | 3 |
| 2164429462967689728 (TYC 3593-1280-1) | 9.6 | 14.72684 ± 0.00001 | 0.10 | 12 |
| 4281050197511817472 | 13.3 | 5.6587 ± 0.0003 | 0.09 | 3 |
| 3326962760761583360 (HD 47754) | 8.8 | 1.971084 | 0.11 | 28 |
| 2013159546557433344 | 12.5 | 120.8970 ± 0.0002 | 0.14 | 3 |
| 3331393517745132416 | 13.5 | 39.51844 ± 0.00005 | 0.05 | 3 |
| 2023476195457529984 | 8.9 | 4.787722 | 0.17 | 12 |

For all eleven the missing light is consistent with the star itself, and Gaia's fade falls in one of the eclipses
foretold. Two rest on a joint fit: 1924613916658248448 and 4281050197511817472, with two and three eclipses in TESS.
For 1924613916658248448, Gaia's orbit of 52.54 ± 0.14 days, found without its light, stands beside the period.

None of this makes them new. HD 192584 was listed as an eclipsing pair in 2021 with the same period (IJspeert and
others, checked by eye), so only its closer timing is added. 1924613916658248448, 1854638896424423680,
2164429462967689728 and 4281050197511817472 are among the stars that might eclipse in Kostov and others' unchecked
list, and 2179905157832275200 is a candidate with wrong periods in IJspeert and others (2024).

### HD 215323: two kinds of eclipse

Gaia DR4 2001993868526631680 (HD 215323, G 9.1) has a deep eclipse of 0.27 mag lasting 7.6 hours and a shallow one of
0.06 mag lasting 12.4 hours, 0.4810 of the way round, every 20.497504 ± 0.000009 days. Gaia's fade is in a shallow
one, foretold to under a minute, and TESS's pixels give each kind to the star itself. Gaia's velocities, refitted at
the eclipses' period, give eccentricity 0.402 ± 0.007: Gaia DR4's own two-star orbit, 41.2173 days, is a false
period. Whether the orbit is slowly turning is not shown: the two kinds' periods differ by 0.000054 ± 0.000007 days
as timed on 22 December 2026, but that difference comes from one scattered eclipse dropping out, not from new
eclipses. It has been suggested to [TelescopeYoke](https://github.com/Ryan-Clinton/telescopeyoke), a 150 mm telescope
in Northern Ireland, for timings of both kinds.

### More found by mending the search

The search first took every dip as one kind, so an eccentric pair whose two eclipses are alike in depth but unevenly
spaced got no period. Split into two kinds (21 December 2026), seven stars gained a period, all found again with the
fade held back and all on the star itself by the pixels: 463091555772722048 (13.742 days), 1965025641912948608
(23.730), 2166919410125451392 (23.539), 2289960052650767872 (34.938), 2006736886828139904 (32.935),
3404700122630822784 (5.787) and 2013300352763085312 (21.890). In six the fade is in the shallower kind.

Four more blind spots were mended the same evening, and six stars moved to eclipses in TESS, among them
1918111370531708544 (34.1088 days, where a survey's 11.369 was a third of it), 2054562103578195456 (35.797 days) and
2030984210609775616 (42.818 days, where a survey's 5.353 is an eighth).

### Once-measured fades that are eclipses

Gaia measured some fades only once. Of 229 that no other survey caught at the time, 88 repeat at a period the ground
surveys find; a control with each fade moved 3 to 50 days gives 4, so about 84 are eclipsing pairs. TESS timed 71 of
the 88 by 22 December 2026, every one agreeing with the ground's period, the same or a simple fraction of it. 28 of the
88 are in a checked list of eclipsing pairs and 51 only in Kostov's unchecked one. Four, on the star itself by TESS's
pixels, are in none of the lists searched: 1821669559232536832 (5.70376 days), 1758643972178692096 (4.75188),
3104794032506396672 (10.8792) and 1891377741734339200 (33.9253). Not being listed does not make them new.

## Withdrawn, in conflict, and someone else's light

The negative results are kept beside the findings:

- **1924613916658248448 was named as unexplained, then withdrawn,** because the made-up fades it was tested against
  were unfair. TESS has since seen it eclipse at just the period Gaia's orbit pointed to, and it came back on that new
  evidence, as a joint fit.
- **Some stars are eclipsing pairs whose eclipses miss Gaia's fade.** 2173856572572222080 is a real pair of 0.952 days,
  but Gaia saw it faint 6.2 and 4.5 hours before an eclipse, where none is due; it stays not explained. 2167162161669967360
  eclipses every 134.43 days in TESS, and Gaia's fade is 57 days from one. An eclipsing pair does not explain a fade
  that falls outside its eclipses.
- **2163449213987812480's dips are a neighbour's.** TESS's pixels put the missing light on a hot star about 80
  arcseconds away, whose own light curve shows the eclipses. Gaia, which sees the two apart, saw the first fade by
  itself, so its fade is not explained.

## Long-period pairs from the ground

Some pairs found from Gaia's fades have periods of years, which TESS's sectors cannot settle, and the ground surveys
time them. Besides the published giant, these are ongoing: 469659419765261312, a very red giant eclipsed every 904.6
± 0.4 days, next on 17 January 2027 ([its page](../gaia-469659419765261312/)); and 2060571037709464064, a red star in
Cygnus eclipsed in two kinds every 1,075.17 ± 0.08 days, whose orbit Gaia also found, seen edge on.

## Limits

- **"Not in the lists" is not "new".** VizieR, SIMBAD, VSX, Zenodo and arXiv were asked and the answers kept with their
  dates, but no list has everything, and some replies were cut short.
- **Errors rest on a simple eclipse shape**, straight in and out with a flat floor; no physical model of the stars.
- **No masses or sizes** are given for the report's four: that needs the companions' velocities.
- **The pixel check can be wrong** where a neighbour under a pixel away could give the light: about 1% of such cases
  in the project's own tests.
- **One depth is a range.** None of 519576350012736640's measurements falls in the bottom of its first eclipse, so a
  flat floor and a pointed one fit as well: version 1.2 gives that depth as 0.58 to 0.65 mag, where 1.1 gave 0.61 ± 0.02.
- **Ongoing work is not reviewed.** Only the four of the report are published.

## Data you can use

The [version 1.2 record on Zenodo](https://zenodo.org/records/25539040) holds, for the report's four stars:

| File | What it holds |
|---|---|
| [`measurements.csv`](https://zenodo.org/records/25539040/files/measurements.csv?download=1) | every ASAS-SN measurement used in the fits, as magnitudes from the star's usual |
| [`eclipses.csv`](https://zenodo.org/records/25539040/files/eclipses.csv?download=1) | each eclipse's epoch (BJD TDB and HJD UTC), period, depth, length and flat floor, with errors |
| [`giant_eclipses_timed_alone.csv`](https://zenodo.org/records/25539040/files/giant_eclipses_timed_alone.csv?download=1) | the giant's eclipses timed one by one |
| [`predicted.csv`](https://zenodo.org/records/25539040/files/predicted.csv?download=1) | the predicted eclipses of all four to the end of 2029, and the giant's in 2030 |
| [`results.json`](https://zenodo.org/records/25539040/files/results.json?download=1) | every number in the report |
| [`gaia.json`](https://zenodo.org/records/25539040/files/gaia.json?download=1) | the rows of Gaia DR4 used |
| `hlsp_qlp_tess_ffi_*.fits` | MIT's TESS light curves of the three shorter pairs, the latest version of each sector |
| [`earlier_catalogues.tsv`](https://zenodo.org/records/25539040/files/earlier_catalogues.tsv?download=1) | Kostov and others' and IJspeert and others' rows for those three |
| [`SignalSearchYoke-source-5e52912.zip`](https://zenodo.org/records/25539040/files/SignalSearchYoke-source-5e52912.zip?download=1) | the code at the commit the report was made from, with checksums and licences |

[`tools/eclipse_report.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/eclipse_report.py) made
it, and its `check` works every number out again from the files. The ongoing work's tools, from
[`tools/gaia_fades.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_fades.py) to
[`tools/gaia_tess_pixels.py`](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/tools/gaia_tess_pixels.py),
are in the repository, in the order
[the workflow](https://github.com/Ryan-Clinton/SignalSearchYoke/blob/main/docs/stellar-workflow.md) gives.

**Related pages:** [the report](../four-eclipsing-pairs/) · [TYC 3625-1772-1](../tyc-3625-1772-1/) ·
[checking eclipses with TESS](../tess-eclipse-checks/) · [the fading-star search](../gaia-dr4-fading-stars/) ·
[the eclipses to watch in 2027](../observing-2027/) · [the SignalSearch front page](../)

The Zenodo records are under the Creative Commons Attribution 4.0 licence (CC BY 4.0): reuse them with credit to the record.

## How to cite this page

Clinton, R. (2026). Eclipsing binaries found from Gaia DR4 fades, confirmed with ASAS-SN and TESS. SignalSearchYoke,
ryanclinton.uk. https://ryanclinton.uk/astro/signalsearch/eclipsing-binaries-gaia-dr4/ (first published 22 December
2026).

For the four published stars, cite the report: Clinton, R. (2026). *Four eclipsing binary stars characterised with
Gaia DR4 and ASAS-SN, one with a 4.3-year period*, version 1.2. Zenodo.
[https://doi.org/10.5281/zenodo.25539040](https://doi.org/10.5281/zenodo.25539040)


Every version of this page's source, with its date: [its history on GitHub](https://github.com/Ryan-Clinton/SignalSearchYoke/commits/main/docs/site/eclipsing-binaries-gaia-dr4.md). The GitHub links on this page follow the current version; a published report's own commit and tag are in [reproducing the research](../reproducing-the-research/).

## References

- Gaia Collaboration, Gaia Data Release 4 (2026), and Data Release 3: Vallenari and others 2023, A&A 674, A1. This work
  has made use of data from the European Space Agency (ESA) mission Gaia, processed by the Gaia Data Processing and
  Analysis Consortium (DPAC). [Gaia archive](https://gea.esac.esa.int/archive/).
- ASAS-SN: Shappee and others 2014, ApJ 788, 48; Kochanek and others 2017, PASP 129, 104502; Hart and others 2023,
  arXiv:2304.03791. Variable star list: Jayasinghe and others 2018 to 2021, VizieR II/366.
- TESS: Ricker and others 2015, JATIS 1, 014003. Quick-Look Pipeline: Huang and others 2020, RNAAS 4, 204 and 206;
  Kunimoto and others 2021, RNAAS 5, 234; light curves
  [doi:10.17909/t9-r086-e880](https://doi.org/10.17909/t9-r086-e880), obtained from MAST.
- Kostov, V. B. and others 2025, ApJS 279, 50 (VizieR J/ApJS/279/50).
- IJspeert, L. W. and others 2024, A&A 691, A242.
- Heinze and others 2018, AJ 156, 241 (ATLAS variable stars).
- Juenemann, F. 2026, Gaia DR4 dip candidate catalogue, release v1.0.1,
  [doi:10.5281/zenodo.25384688](https://doi.org/10.5281/zenodo.25384688).
- Watson and others 2006, the International Variable Star Index (VSX).
- Clinton, R. 2026, Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN, version 1.2,
  [doi:10.5281/zenodo.25539040](https://doi.org/10.5281/zenodo.25539040).
