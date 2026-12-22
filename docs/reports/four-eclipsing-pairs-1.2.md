+++
title = "Four eclipsing binary stars characterised with Gaia DR4 and ASAS-SN, one with a 4.3-year period"
summary = "Periods and both eclipses of four eclipsing binaries from Gaia DR4 and ASAS-SN, one a giant eclipsed every 4.3 years, next in March 2027."
version = "1.2"
date = 2026-12-22
commit = "b8248fbc9b03"
pdf = "report-v1.2.pdf"
based_on = ["https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/", "https://doi.org/10.17909/t9-r086-e880"]

[[revisions]]
version = "1.0"
date = 2026-12-19
note = "First release."
pdf = "report-v1.0.pdf"
doi = "10.5281/zenodo.25430223"

[[revisions]]
version = "1.1"
date = 2026-12-21
note = "Credits two searches of TESS by program that had picked out three of the stars first (Kostov and others 2025; IJspeert and others 2024), which 1.0 missed, with the three stars' TESS numbers and the catalogues' own rows; adds TESS's own light curves, which time both eclipses of the three shorter pairs and show which of 519576350012736640's is the deeper in TESS's band; corrects the count of stars the four were picked from to 46 (one was in VSX under its Gaia DR3 name). No measurement, period, date or conclusion of 1.0 is changed: its tables are the same, file for file."
pdf = "report-v1.1.pdf"
doi = "10.5281/zenodo.25485507"

[[revisions]]
version = "1.2"
date = 2026-12-22
note = "Gives the depth of 519576350012736640's first eclipse as the range its measurements hardly tell apart, 0.58 to 0.65 mag, where 1.1 gave 0.61 ± 0.02: none falls in the eclipse's bottom, so a flat floor and a pointed one fit as well, and the fit stopped between them where rounding left it. Each fit is now settled by fixed steps where several fit alike, which moves that star's second depth and both its floors by under nine tenths of their errors, every other date, period and prediction by under a fifth of its error, and the other depths and floors by under three tenths; says what the check holds to on another computer. No conclusion changes. Its limitations say that its measurements are all from surveys, where 1.1 said the author had not observed the stars: the author's telescope has measured the giant once since, a measurement not used."
pdf = "report-v1.2.pdf"
+++
**DRAFT of version 1.2, not published or deposited: it awaits review. The published version is 1.1.**

## Summary

**A giant star eclipsed every 1,556.1 ± 0.3 days, about 4.3 years.** Gaia DR4 1983808186729549696 (TYC 3625-1772-1) fades by 0.26 ± 0.01 mag for
13 days, and between those eclipses by 0.10 ± 0.01 mag for 17 days. Three deep eclipses were observed, in October 2017, January 2022 and April 2026. Gaia measured an
edge-on orbit of nearly the same period in another way, though the two differ by more than their errors.

**Its next eclipse is in March 2027:** the shallow one, from about 3 March to 20 March, its middle on 12 March 2027, give or take 21 hours. No complete cover of either eclipse was found.

**Three shorter eclipsing pairs,** with periods of 12.35, 20.56 and 7.76 days and both eclipses of each measured. All four stars' changes in light are
consistent with eclipsing binary systems. None of the four is in VSX, the American Association of Variable Star Observers' index of variable stars, as of 19 December 2026, but each was partly known from elsewhere.

This report has not been peer reviewed.

## What was known, and what is added

| Gaia DR4 | Known before | Added here |
|---|---|---|
| 1983808186729549696 | Its orbit (Gaia DR4), and a companion showing in its velocities (Gaia DR3). One fade, unconfirmed (Juenemann 2026, first released 17 December 2026) | That it eclipses, and repeats; the eclipses' period; the second eclipse; a comparison with Gaia's orbit; the dates to come |
| 519576350012736640 | Variable, as a possible rotating star (ASAS-SN). One fade, unconfirmed (Juenemann 2026). Picked out as one that may eclipse by a program searching TESS, unchecked and with no period (Kostov and others 2025) | Its period and both eclipses, which show that it eclipses |
| 523649593913651072 | Eclipsing, with a period of 64.40 days (Gaia DR4). Picked out by the same program, unchecked (Kostov and others 2025) | A corrected period; both eclipses |
| 2198402757348761344 | Eclipsing, with no period (Gaia DR4); "dubious" (ATLAS); an eclipsing candidate, with no period in the part of the catalogue VizieR holds (IJspeert and others 2024) | Its period; both eclipses |

"Added" means as far as the searches listed under Limits could tell. The measurements are Gaia's and ASAS-SN's, and TESS's in the section on its light.

## Method

**Choosing the stars.** Gaia DR4 has light curves of 20 measurements or more for 2,368,401 stars north of declination -5 degrees with median G from 10.5 to 14. A star was kept if its greatest fading, in all three of Gaia's bands, was as rare as 1 in 10,000 among stars of like
brightness, colour and crowding: 202 stars. Of those, 46 looked single in Gaia's images and were not in VSX. These four were picked from the 46 by eye, for sound periods and interest. They are not a complete sample of anything. Gaia's light chose the
stars and gave first guesses, but was not used in the timing.

**The measurements.** All are from ASAS-SN. Those with a quality flag, or an error over 15%, were left out, as was any camera, field and filter with fewer than 60. Each camera, field and filter was set on its own median.

| Gaia DR4 | ASAS-SN measurements | Used | Nights | From and to |
|---|---|---|---|---|
| 1983808186729549696 | 7,599 | 5,192 | 1,402 | 16 December 2014 to 15 December 2026 |
| 519576350012736640 | 3,600 | 2,297 | 823 | 17 December 2014 to 18 December 2026 |
| 523649593913651072 | 7,695 | 5,271 | 1,345 | 17 December 2014 to 18 December 2026 |
| 2198402757348761344 | 3,426 | 1,904 | 710 | 16 December 2014 to 13 December 2026 |

**The fit.** One shape, straight in and out with a flat floor no longer than the whole, was fitted to all of a star's eclipses. Errors come from fitting again to whole eclipses drawn at random with repeats. Where no measurement falls in an eclipse's bottom, a flat floor and a pointed one fit as well, and a fit can stop anywhere between them; so the floor's share of the eclipse is stepped from 0 to 98 per cent, the rest fitted again at each step by the same robust misfit, and the depth is given as the range of depths whose misfit is within one unit of the measurements' own scatter of the best (the profile's rule of 1 in chi-square, with the scatter taken from the fit, since ASAS-SN's stated errors are too small), where that is wider than its error. The range is the depths the measurements hardly tell apart, not a confidence interval. Each error comes from the random draws, every one of them fitted the same way as the fit itself.

**The giant is treated apart,** since it has had few eclipses. One counts as seen only if its nights' medians were down by at least half the depth, and by 3 times the usual scatter, on three nights or more. Each is then timed by itself, and the period and its error come from
those times. Times are BJD (TDB) in the fits and tables, and UTC as seen from Earth in the predictions.

## The giant: 1983808186729549696

![The giant's brightness over its whole orbit, and its two eclipses](1983808186729549696.png)

The three deep eclipses' middles, each timed by itself, were at BJD 2458048.82 ± 0.60, 2459604.80 ± 0.49 and 2461160.99 ± 0.34.

![Each of the giant's eclipses by itself, with ASAS-SN's own errors, and the shallow one due in 2022](giant-eclipses-one-by-one.png)

| Eclipse | Middle, BJD | Nights before | On the way down | At the floor | On the way up | After |
|---|---|---|---|---|---|---|
| Deep, 22 October 2017 | 2458048.82 ± 0.60 | 3 | 1 | 3 | 2 | 3 |
| Deep, 25 January 2022 | 2459604.80 ± 0.49 | 1 | 2 | 4 | 0 | 0 |
| Deep, 30 April 2026 | 2461160.99 ± 0.34 | 0 | 3 | 1 | 1 | 6 |
| Shallow, 3 September 2018 | 2458364.54 ± 0.59 | 2 | 2 | 1 | 2 | 5 |
| Shallow, due 7 December 2022 | 2459920.64 ± 0.68 | 4 | 2 | 0 | 1 | 2 |

The columns count nights with a measurement within 16 days of the middle. No deep eclipse has good cover of its way back up, and that of 2022 has none, so its time rests on the way down and the floor.

**The shallow eclipse's return in 2022, as a check.** This was done after the fact, with the 2022 nights kept out. The eclipse's shape and time come from 2018 alone, and its period from the deep eclipses, since two stars on one orbit repeat both at the same rate. That puts one at 7 December 2022. ASAS-SN has 8 nights
within 15 days of it, none used in the prediction. On the only one due well inside the eclipse, 2 December 2022, the star was down by 0.058 mag, where 0.058 ± 0.012 was predicted. Over all 8 nights the squared misfit, in standard errors, is
4 for the prediction and 37 for no eclipse. This rests mostly on one night, so it supports the prediction without proving it. March 2027 is the full test.

**None of the shorter periods tried fits.** If the true period were 1556 days divided by a whole number, up to 78, deep eclipses would have fallen between those seen. For every one of those, at least one such window had three nights or more due well inside it, and no fading.

**Gaia's orbit is close, but does not match within the errors.** From the star's movement and velocity Gaia finds 1,578 ± 11 days, eccentricity 0.54, seen at 91.4 ± 1.6 degrees, where 90 is edge-on. An eclipse is what such an orbit should give. But its
period is 22 ± 11 days longer than the eclipses', and it has the stars cross 11.5 ± 3.2 days after the deep eclipse and 15.1 ± 4.6 days before the shallow one. With the shape fitted here, errors taken as normal,
and the correlations Gaia gives for its own, the nominal probability of the three together differing by this much by chance is about 0.00005. Errors that neither side has allowed for would make it less remarkable. The cause is not known. Gaia's measurements cover only about one and a quarter turns, so its orbit may be less certain than stated. The eclipses' period rests on fewer assumptions.

**Gaia's own light agrees.** The one fade in Juenemann's catalogue, on 19 October 2017, fell 3.1 days before the middle of a deep eclipse that lasts 6.6 days each way.

## The three shorter pairs

| Gaia DR4 | G | Period, days | Eclipse at phase 0, HJD (UTC) | Depth, mag | Second eclipse, mag | Known before |
|---|---|---|---|---|---|---|
| 519576350012736640 | 12.3 | 20.56435 ± 0.00003 | 2457015.833 ± 0.004 | 0.58 to 0.65 | 0.70 ± 0.06 at phase 0.577 | ASAS-SN's list, as ASASSN-V J013719.92+673209.6: a rotating star, uncertain, no period. One unconfirmed fade in Juenemann 2026. Kostov and others 2025: may eclipse, unchecked |
| 523649593913651072 | 12.2 | 12.35408 ± 0.00001 | 2457021.264 ± 0.002 | 0.64 ± 0.01 | 0.56 ± 0.01 at phase 0.727 | Gaia DR4: eclipsing, 64.40 days. Kostov and others 2025: may eclipse, unchecked |
| 2198402757348761344 | 13.8 | 7.75832 ± 0.00001 | 2457011.165 ± 0.006 | 0.56 ± 0.02 | 0.18 ± 0.02 at phase 0.572 | Gaia DR4: eclipsing, no period. ATLAS: "dubious", 61.5 days. IJspeert and others 2024: candidate, no period in VizieR's part of it |

![Brightness of 519576350012736640 over its whole orbit, and its two eclipses](519576350012736640.png)

![Brightness of 523649593913651072 over its whole orbit, and its two eclipses](523649593913651072.png)

![Brightness of 2198402757348761344 over its whole orbit, and its two eclipses](2198402757348761344.png)

None of the second eclipses is half way round: they are 0.6 to 2.8 days from it. In a circular orbit of these periods only the light's travel time would shift them, by minutes, so the orbits are not circles. Which eclipse of 519576350012736640 is the deeper ASAS-SN does not settle; TESS does, below. Phase 0 is the better covered one in ASAS-SN. The fade of it in Juenemann's
catalogue fell 2.7 hours before the middle of one of these eclipses, which last 5.9 hours each way.

## TESS's own light

TESS's light of the three shorter pairs, from MIT's Quick-Look Pipeline, was not used in the fits above. Each kind of eclipse was timed in it by itself, starting from ASAS-SN's period and time, by
the method of `tools/gaia_tess_times.py`: all of a kind's eclipses fitted together, each used only where it shows by itself, 5 errors deep. The middle is compared with ASAS-SN's at the same eclipse,
the error being both together. Depths are in TESS's red light, and include any neighbour's light within its 21-arcsecond pixels, so they need not match ASAS-SN's.

| Gaia DR4 | TIC | Eclipse | Eclipses in TESS | Period in TESS, days | Period from ASAS-SN, days | ASAS-SN's error over TESS's | TESS minus ASAS-SN at the fitted middle, minutes | Depth in TESS, mag |
|---|---|---|---|---|---|---|---|---|
| 519576350012736640 | 278856234 | at phase 0 | 6 | 20.564319 ± 0.000011 | 20.564350 ± 0.000031 | 3 | -1 ± 8 | 0.579 ± 0.007 |
| 519576350012736640 | 278856234 | second | 11 | 20.564339 ± 0.000005 | 20.564350 ± 0.000031 | 6 | -3 ± 9 | 0.668 ± 0.012 |
| 523649593913651072 | 283142658 | at phase 0 | 7 | 12.354090 ± 0.000005 | 12.354078 ± 0.000009 | 2 | -1 ± 3 | 0.600 ± 0.005 |
| 523649593913651072 | 283142658 | second | 7 | 12.354073 ± 0.000006 | 12.354078 ± 0.000009 | 2 | -2 ± 3 | 0.543 ± 0.004 |
| 2198402757348761344 | 329760374 | at phase 0 | 21 | 7.758335 ± 0.000002 | 7.758320 ± 0.000013 | 8 | -1 ± 11 | 0.721 ± 0.006 |
| 2198402757348761344 | 329760374 | second | 20 | 7.758334 ± 0.000003 | 7.758320 ± 0.000013 | 4 | 3 ± 9 | 0.309 ± 0.004 |

The six fitted middles agree with ASAS-SN's ephemerides within 0.6 nominal combined errors. Each of the 72 timed eclipses was also compared by itself with
ASAS-SN's ephemeris: 72 are within 2 nominal combined errors of it, and the furthest is 1.9 away. The errors are combined as if independent, though ASAS-SN's epoch and period errors may be correlated. TESS's periods agree with ASAS-SN's within
1.2 errors, and their errors are 1.5 to 7.6 times smaller (the table). The depth's error is from the
scatter of the eclipses timed. In TESS's red light the deeper eclipse of 519576350012736640 is the second: 0.668 ± 0.012 mag against 0.579 ± 0.007,
and so in 4 of the 4 sectors that saw both kinds. That is in TESS's band; ASAS-SN's green light alone did not settle it.

## Are these the right periods?

**A blind search finds them.** A search of ASAS-SN's light for the box-shaped dip that fits best at any period from 2 to 100 days, given no first guess, returned 20.565, 12.354 and 7.758 days for the three shorter pairs, in the order of the table above.

**Other periods do worse.** For each period the light was folded, and two eclipses of the measured lengths were put wherever they caught the most faded measurements (nights, for the giant).

| Gaia DR4 | Period tried | Days | Faded ones caught | Normal ones in the same places |
|---|---|---|---|---|
| 1983808186729549696 | This report | 1,556.10 | 19 of 21 | 2 |
| 1983808186729549696 | Gaia DR4's orbit | 1,577.88 | 10 of 21 | 23 |
| 1983808186729549696 | Half of it | 778.05 | 19 of 21 | 20 |
| 1983808186729549696 | Twice it | 3,112.20 | 14 of 21 | 1 |
| 519576350012736640 | This report | 20.56 | 36 of 38 | 18 |
| 519576350012736640 | Half of it | 10.28 | 36 of 38 | 95 |
| 519576350012736640 | Twice it | 41.13 | 23 of 38 | 8 |
| 523649593913651072 | This report | 12.35 | 203 of 204 | 35 |
| 523649593913651072 | Gaia DR4, eclipses | 64.40 | 25 of 204 | 53 |
| 523649593913651072 | Half of it | 6.18 | 203 of 204 | 216 |
| 523649593913651072 | Twice it | 24.71 | 145 of 204 | 17 |
| 2198402757348761344 | This report | 7.76 | 81 of 99 | 18 |
| 2198402757348761344 | ATLAS | 61.53 | 7 of 99 | 14 |
| 2198402757348761344 | Half of it | 3.88 | 81 of 99 | 76 |
| 2198402757348761344 | Twice it | 15.52 | 53 of 99 | 11 |

The published periods miss most of the fading. Half of each period catches as much, but has the star at its usual brightness in many of the same places (20, 95, 216 and 76 times), where it should have been eclipsed. Twice each period misses
29 to 46% of the fading.

## Limits

- **Whether these results are new is not proven.** Checked on 19 and 20 December 2026: VSX, VizieR's lists of variable, eclipsing and binary stars at each position, Zenodo, arXiv, the text of the closest papers found, and
  two searches of TESS by program (Kostov and others 2025; IJspeert and others 2024), which version 1.0 missed and which had picked out three of the stars first. SIMBAD, down on 19 December, has an entry for the giant only. A paper
  that names these stars another way could have been missed.
- **The errors depend on the simple shape fitted.** Real eclipses have rounded edges, and no physical model of the stars was used.
- **Depths are not corrected for neighbours.** By Gaia's G magnitudes, other stars within 16 arcseconds give about 4% of the light or less. That is an estimate: ASAS-SN's aperture and filters differ.
- **ASAS-SN's two filters, V and g, are fitted together.** Depths in the two may differ a little.
- **No masses or sizes are given.** That would need the companions' velocities, and none were found published.
- **All the measurements are from surveys** (Gaia, ASAS-SN and TESS). The author's telescope has measured the giant once, outside eclipse, since 20 December 2026; that measurement is not used here. ASAS-SN has a few measurements a night at most, so the eclipses' shapes are rough.

## For observers

The giant is at RA 22h 41m 31.4s, Dec +47° 38′ 2″ (J2000), magnitude 12.5 in g and 11.9 in V. One careful measurement a night from late February to the end of March 2027, always through the same
filter, would show whether the eclipse comes when predicted, and give its shape. At 0.1 mag it needs nights that agree with each other to 1 or 2 per cent, so a few nights well before the eclipse are worth having. The next deep eclipse is centred on 3 August 2030, give or take 14 hours.
The dates of all four to the end of 2029, and the giant's in 2030, are in `predicted.csv`.

## Data and code

This is a draft: nothing of it is deposited, and the record below is what a deposit would hold.

- `measurements.csv`: every ASAS-SN measurement used in the fits, as magnitudes from the star's usual. `gaia.json`: the rows of Gaia DR4 used.
- `results.json`: every number in this report. `eclipses.csv`, `giant_eclipses_timed_alone.csv` and `predicted.csv`: the same as tables; `eclipses.csv`'s `depth_min_mag` and `depth_max_mag` are the range of depths the measurements hardly tell apart, not a confidence interval.
- `hlsp_qlp_tess_ffi_*.fits`: MIT's light curves from TESS of the three shorter pairs, as MAST serves them, the latest version of each sector.
- `earlier_catalogues.tsv`: the rows of Kostov and others' and IJspeert and others' catalogues for those three, as VizieR gives them.
- `environment.txt`: the software's versions. `SHA256SUMS.txt`: a checksum of each file. `LICENCES.txt`: whose each file is, and its terms.
- `SignalSearchYoke-source-COMMIT.zip`: the source code at the commit below, made by `git archive` with the package, so its checksum is listed too.

All of it was made in one run by `tools/eclipse_report.py` at commit b8248fbc9b03 of <https://github.com/Ryan-Clinton/SignalSearchYoke>. The same script's `check` works every number out again from the files alone, and on the computer it was made on every number comes out the same. On another, the fits made again to eclipses drawn at random can stop at other points where several fit equally, so `check --elsewhere` holds each number to what that can move, by limits fixed before: counts exactly; a number given with an error to a twentieth of that error (a fifth for 519576350012736640, whose measurements miss the bottom of both eclipses, so its fits have two near-equal floors); errors and other spreads of fits to a twentieth of themselves (a fifth for the giant's shallow eclipse, which rests on one eclipse, and for 519576350012736640); and any other number to a millionth or to 1 part in 1,000, whichever is less. `check` also refuses a package with a file missing, changed or not listed in `SHA256SUMS.txt`, a source zip not of the commit below, or tables that are not `results.json`'s. The stars were chosen with `tools/gaia_north.py`.

## How this was made

Most of the work, including the code, analysis and report, was undertaken by AI tools (Claude and ChatGPT) under my direction. I retain responsibility for the project's objectives, strategic direction, development
standards, quality assurance and publication decisions. I am not a professionally trained astrophysicist. The work has had extensive AI-assisted review but no formal peer review.

## References

- Gaia Collaboration, Gaia Data Release 4 (2026), and Data Release 3: Vallenari and others 2023, A&A 674, A1. This work has made use of data from the European Space Agency (ESA) mission Gaia, processed by the Gaia
  Data Processing and Analysis Consortium (DPAC).
- ASAS-SN: Shappee and others 2014, ApJ 788, 48; Kochanek and others 2017, PASP 129, 104502; Hart and others 2023, arXiv:2304.03791. Variable star list: Jayasinghe and others 2018 to 2021, VizieR II/366.
- Juenemann, F. 2026, Gaia DR4 dip candidate catalogue, release v1.0.1, doi:10.5281/zenodo.25384688.
- Heinze and others 2018, AJ 156, 241 (ATLAS variable stars).
- Kostov, V. B. and others 2025, ApJS 279, 50 (VizieR J/ApJS/279/50).
- IJspeert, L. W. and others 2024, A&A 691, A242.
- TESS: Ricker and others 2015, JATIS 1, 014003. Quick-Look Pipeline: Huang and others 2020, RNAAS 4, 204 and 206; Kunimoto and others 2021, RNAAS 5, 234; light curves doi:10.17909/t9-r086-e880. This paper includes data collected by the TESS mission, obtained from MAST.
- Watson and others 2006, the International Variable Star Index (VSX).
