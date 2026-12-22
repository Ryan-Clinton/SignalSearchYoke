+++
title = "A red giant's 15-day eclipse foretold for January 2027: Gaia DR4 469659419765261312"
summary = "Gaia DR4 469659419765261312, a red giant eclipsed every 904.6 days: the next 15-day eclipse foretold for 17 Jan 2027."
version = "1.0"
date = 2026-12-22
commit = "fae0582e42df"
pdf = "note-v1.0.pdf"
based_on = ["https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/"]

[[revisions]]
version = "1.0"
date = 2026-12-22
note = "First version."
pdf = "note-v1.0.pdf"
+++
**DRAFT, not published: it awaits review.**

## Summary

Gaia DR4 469659419765261312 (G 13.5, BP−RP 2.00; about 4,669 K and log g 2.1 by Gaia DR4, so a red giant) is eclipsed every 904.6 ± 0.4 days. Its main
eclipse lasts about 15 days and is 0.24 mag deep. The next is foretold for **17 Jan 2027 04:30 UTC ± 18 hours**: from about
09 Jan to 24 Jan 2027. This note gives the forecast before the eclipse, so that it can be tested.

## What was measured

1056 measurements from ASAS-SN (by the night), Gaia and ZTF, of which 19 are faint. Two eclipses a turn were fitted to all of them at once
(`gaia_rare.fitted`): a main eclipse 14.9 ± 0.4 days long and 0.244 ± 0.019 mag deep, and a second
10.2 ± 1.5 days long and 0.244 ± 0.031 mag deep, 0.227 of a turn
before it. The errors are the spread of the fits made leaving out each eclipse in turn (a jackknife). Each eclipse due in the years measured:

| Eclipse | Middle (BJD TDB − 2400000.5) | Seen |
|---|---|---|
| main | 57803.67 | observed, 4 measurements at half its depth or deeper |
| main | 58708.30 | observed, 4 measurements at half its depth or deeper |
| main | 59612.93 | observed, 3 measurements at half its depth or deeper |
| main | 60517.56 | observed, 2 measurements at half its depth or deeper |
| second | 57598.76 | observed, 2 measurements at half its depth or deeper |
| second | 58503.39 | too little, 1 measurement at half its depth or deeper |
| second | 59408.02 | too little, 2 measurements at half its depth or deeper |
| second | 60312.65 | observed, 3 measurements at half its depth or deeper |
| second | 61217.28 | not measured, 0 measurements at half its depth or deeper |

With each eclipse left out in turn, the period is 904.63, 905.06, 904.60, 904.69, 904.55 days.

Gaia also fitted an orbit to the star twice, with no use of its light: from its wobble on the sky (Orbital), 933 ± 13 days; from its velocities (SB1), 883 ± 5 days. The eclipses' period lies between the two.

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

The forecast rests on 4 main eclipses seen by ground surveys and Gaia, each in a few faint nights. Gaia's two orbits differ from each other by 3.4 of their combined errors; why is not known.  Which star of the two is eclipsed is not known.

## Data and how it was made

The record holds this note, `measurements.csv` and `fades.csv` (the measurements used), `gaia.json` (Gaia's rows), `results.json` (every number here),
the figure, `SHA256SUMS.txt` and the source code at the commit below. All of it was made by `tools/forecast_note.py` at commit fae0582e42df of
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
