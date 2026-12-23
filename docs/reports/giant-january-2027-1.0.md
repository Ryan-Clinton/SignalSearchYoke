+++
title = "A red giant's 15-day eclipse foretold for January 2027: Gaia DR4 469659419765261312"
summary = "Gaia DR4 469659419765261312, a red giant eclipsed every 904.6 days: the next 15-day eclipse foretold for 17 Jan 2027."
version = "1.0"
date = 2026-12-23
commit = "1569ac72b75d"
pdf = "note-v1.0.pdf"
doi = "10.5281/zenodo.25548218"
based_on = ["https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/"]

[[revisions]]
version = "1.0"
date = 2026-12-23
note = "First version."
pdf = "note-v1.0.pdf"
doi = "10.5281/zenodo.25548218"
+++
## Summary

Gaia DR4 469659419765261312 (G 13.5, BP−RP 2.00; about 4,669 K and log g 2.1 by Gaia DR4, so a red giant) is eclipsed every 904.6 ± 0.4 days. Its main
eclipse lasts about 15 days and is 0.24 mag deep. The next is foretold for **17 Jan 2027 04:30 UTC ± 18 hours**: from about
09 Jan to 24 Jan 2027. This note gives the forecast before the eclipse, so that it can be tested.

## What was measured

1056 measurements from ASAS-SN (by the night), Gaia and ZTF, of which 19 are faint. Two eclipses a turn were fitted to all of them at once
(`gaia_rare.fitted`): a main eclipse 14.9 ± 0.4 days long and 0.244 ± 0.019 mag deep, and a second
10.2 ± 1.5 days long and 0.244 ± 0.031 mag deep, 0.227 of a turn
before it. The errors are the spread of the fits made leaving out, in turn, each turn of the orbit in which a main eclipse was seen, with all its measurements
(a jackknife): how much the answer leans on any one eclipse, not an independent test of it. Each eclipse due in the years measured, with its measurements:
within it; where the fit has it at half its depth or more; showing a fade (at least 0.15 mag and 4 errors below usual, the rule of the verdict); and against it
(where half its depth is due, an error under an eighth of the depth, and less than a quarter of the depth seen):

| Eclipse | Middle (BJD TDB − 2400000.5) | Verdict | Within | Half depth due | Fade shown | Against |
|---|---|---|---|---|---|---|
| main | 57803.67 | observed | 5 | 4 | 4 | 0 |
| main | 58708.30 | observed | 6 | 4 | 2 | 0 |
| main | 59612.93 | observed | 5 | 3 | 3 | 0 |
| main | 60517.56 | observed | 3 | 2 | 2 | 0 |
| second | 57598.76 | observed | 3 | 2 | 2 | 0 |
| second | 58503.39 | too little | 5 | 1 | 0 | 0 |
| second | 59408.02 | too little | 3 | 2 | 0 | 0 |
| second | 60312.65 | observed | 6 | 3 | 2 | 0 |
| second | 61217.28 | not measured | 0 | 0 | 0 | 0 |

With each such turn left out, the period is 904.63, 905.06, 904.60, 904.69, 904.55 days.

**Two nights left out.** Two single faint nights of ASAS-SN's, at 58718.64 (0.19 mag) and 58768.26 (0.18 mag), fall in neither eclipse
(the fit has 0.00 and 0.00 mag there) and were left out of the fit; they are in the record as `left_out.csv`. Whether they are
the star's or the survey's is not known. As fades they would make a third group, which a fit of two eclipses a turn cannot take; kept as ordinary measurements,
1 of them within the 16.0 days either side of an eclipse that the fit reads, the period is 904.63 days and January's middle moves by
+0.0 hours. A third kind of dimming, if they are the star's, is not ruled out.

**Other periods.** A period of a half or a third of this one would put eclipses between those seen. Within a quarter of an eclipse's length of those times,
for 1/2: 8 measurements, 0 showing a fade and 4 sure ones of usual brightness; for 1/3: 14 measurements, 0 showing a fade and 10 sure ones of usual brightness.
A period twice this one, or more, would need the eclipses seen in successive turns to be alike and still foretells one in January. The forecast is conditional on
the cycle count and on the period staying as it was.

Gaia also fitted an orbit to the star twice, with no use of its light: from its wobble on the sky (Orbital), 933 ± 13 days; from its velocities (SB1), 883 ± 5 days. Taking each error at its word, the eclipses' period differs from the first by 2.1 and from the second by 3.9 of their combined errors, and the two orbits from each other by 3.4. Why they differ is not known; the eclipse in January, timed, would test the period the eclipses give.

## The forecast

| Eclipse | Middle (UTC) | ± hours | Begins | Ends |
|---|---|---|---|---|
| main | 17 Jan 2027 04:30 | 18 | 09 Jan 2027 18:11 | 24 Jan 2027 14:49 |
| main | 09 Jul 2029 19:46 | 26 | 02 Jul 2029 09:28 | 17 Jul 2029 06:05 |
| main | 31 Dec 2031 10:41 | 35 | 24 Dec 2031 00:23 | 07 Jan 2032 21:00 |
| main | 23 Jun 2034 02:00 | 43 | 15 Jun 2034 15:41 | 30 Jun 2034 12:18 |

The errors assume the period stays as fitted.

## Known before

The star is not in SIMBAD (asked 20 December 2026) or in VSX, and is in none of the lists of eclipsing stars searched at its place (VizieR's every
table within 2 arcseconds, through its Harvard copy, 22 December 2026). ATLAS's catalogue of variable stars (Heinze and others 2018) lists it, as
"dubious", with no period near this one. Gaia DR4's orbits are listed above.

## Limits

The forecast rests on 4 main eclipses seen by ground surveys and Gaia, each in a few faint nights.  Which star of the two is eclipsed is not known.

## Data and how it was made

The record holds this note, `measurements.csv` and `fades.csv` (the measurements used), `left_out.csv` and `left_out_fades.csv` (the two nights left
out), `gaia.json` (Gaia's rows), `results.json` (every number here),
the figure, `SHA256SUMS.txt` and the source code at the commit below. All of it was made by `tools/forecast_note.py` at commit 1569ac72b75d of
<https://github.com/Ryan-Clinton/SignalSearchYoke>, whose `check` works every number out again from the files.

![The measurements near each eclipse, folded at the period, with the fitted shapes](giant-january-2027-eclipses.png)

## How this was made

Most of the work, including the code, analysis and note, was undertaken by AI tools (Claude and ChatGPT) under my direction. I retain responsibility
for the project's objectives, its direction, and the decision to publish.

## References

- Gaia Collaboration 2016, A&A 595, A1 (the mission); Gaia Data Release 4.
- Heinze, A. N. and others 2018, AJ 156, 241 (ATLAS's variable stars).
- Shappee, B. J. and others 2014, ApJ 788, 48; Kochanek, C. S. and others 2017, PASP 129, 104502; Hart, K. and others 2023, arXiv:2304.03791 (ASAS-SN).
- Bellm, E. C. and others 2019, PASP 131, 018002 (ZTF).

## Acknowledgements

This work uses data from the European Space Agency mission Gaia (<https://www.cosmos.esa.int/gaia>), processed by the Gaia Data Processing and
Analysis Consortium; from ASAS-SN (Shappee and others 2014; Kochanek and others 2017; Hart and others 2023); and from the Zwicky Transient Facility.
