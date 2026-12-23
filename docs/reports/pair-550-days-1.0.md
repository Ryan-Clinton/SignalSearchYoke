+++
title = "An eclipse every 550 days foretold for June 2027: Gaia DR4 370895959591587712"
summary = "Gaia DR4 370895959591587712, a Sun-like star eclipsed every 550.07 days: the next eclipse foretold for 20 Jun 2027."
version = "1.0"
date = 2026-12-23
commit = "fe89f19bc33f"
pdf = "note-v1.0.pdf"
doi = "10.5281/zenodo.25573236"
based_on = ["https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/", "https://www.ztf.caltech.edu/"]

[[revisions]]
version = "1.0"
date = 2026-12-23
note = "First version."
pdf = "note-v1.0.pdf"
doi = "10.5281/zenodo.25573236"
+++
## Summary

Gaia DR4 370895959591587712 (G 13.6, BP−RP 0.95; about 5,496 K and log g 4.1 by Gaia DR4, a star much like the Sun,
about 836 pc away by its parallax) faded by about 0.67 mag for about 1.5 days 5 times between 2013 and 2022, in ASAS-SN's, Gaia's and ZTF's
measurements, every 550.07 ± 0.02 days. It is most likely a pair of stars eclipsing each other on a wide orbit. The next eclipse is foretold for
**20 Jun 2027 01:02 UTC ± 5 hours**. This note gives the forecast before the eclipse, so that it can be tested.

## What was measured

5514 measurements (ASAS-SN 949, Gaia 70, ZTF 4495; ASAS-SN's by the night), of which 19 are faint. Two eclipses a turn were fitted to all of them at once
(`gaia_rare.fitted`): a main eclipse 1.45 ± 0.30 days long and 0.67 ± 0.06 mag deep, and a second
0.42 ± 0.30 mag deep, 0.455 of a turn before it, which rests on 1 turn seen, so is barely fixed. The errors are the
spread of the fits made leaving out, in turn, each turn in which a main eclipse was seen, with all its measurements (a jackknife): how much the answer leans on any one
eclipse, not an independent test. Each eclipse due in the years measured, with its measurements: within it; where the fit has it at half its depth or more; showing a fade
(at least 0.15 mag and 4 errors below usual); and against it (where half its depth is due, an error under an eighth of the depth, and less than a quarter of the depth seen):

| Eclipse | Middle (BJD TDB − 2400000.5) | Verdict | Within | Half depth due | Fade shown | Against | Measured by | Faded in |
|---|---|---|---|---|---|---|---|---|
| main | 56625.45 | observed | 1 | 1 | 1 | 0 | ASAS-SN | ASAS-SN |
| main | 57175.52 | not measured | 0 | 0 | 0 | 0 | – | – |
| main | 57725.58 | observed | 4 | 4 | 4 | 0 | Gaia | Gaia |
| main | 58275.65 | not measured | 0 | 0 | 0 | 0 | – | – |
| main | 58825.71 | observed | 1 | 0 | 1 | 0 | ASAS-SN | ASAS-SN |
| main | 59375.78 | observed | 10 | 5 | 5 | 0 | ZTF | ZTF |
| main | 59925.85 | observed | 1 | 0 | 1 | 0 | ASAS-SN | ASAS-SN |
| main | 60475.91 | not measured | 0 | 0 | 0 | 0 | – | – |
| main | 61025.98 | not measured | 0 | 0 | 0 | 0 | – | – |
| second | 56375.26 | not measured | 0 | 0 | 0 | 0 | – | – |
| second | 56925.33 | not measured | 0 | 0 | 0 | 0 | – | – |
| second | 57475.39 | not measured | 0 | 0 | 0 | 0 | – | – |
| second | 58025.46 | not measured | 0 | 0 | 0 | 0 | – | – |
| second | 58575.52 | not measured | 0 | 0 | 0 | 0 | – | – |
| second | 59125.59 | observed | 7 | 7 | 7 | 0 | ASAS-SN, ZTF | ASAS-SN, ZTF |
| second | 59675.65 | not measured | 0 | 0 | 0 | 0 | – | – |
| second | 60225.72 | too little | 1 | 0 | 0 | 0 | ASAS-SN | – |
| second | 60775.78 | not measured | 0 | 0 | 0 | 0 | – | – |
| second | 61325.85 | not measured | 0 | 0 | 0 | 0 | – | – |

None due is contradicted, but every main eclipse seen was used to find the period: none was seen that had not been. With each such turn left out, the period is
550.062, 550.065, 550.065, 550.042, 550.069 days.

**The eclipse's length.** Two stars of the Sun's mass on a circular orbit of this period would be 1.66 au apart and pass each other at about
33 km/s, so a central eclipse of two Sun-sized stars would last about 1.0 days, near the 1.45 seen. That is a check that a
pair of ordinary stars can make such eclipses, not a measurement of the stars.

## Other periods and chance

From the project's record (telescope-targets.md, 22 and 23 December 2026, `gaia_rare.py period`, not worked again here): of every period from 1.5 to 1,500 days, no other
leaves every fade inside an eclipse with none contradicted. Half this period (275.0 days), the next best, has a normal measurement in the middle of an eclipse and leaves two
fades unexplained; 183.3, 137.5 and 91.7 days leave three or four. 550 days is close to a year and a half (547.9 days), and half the eclipses fall in June, when the star is
little measured. Fades made up on nights when it was measured and normal, as many as the real ones, gave no period free of contradiction in 250 sets put at random times
and in 250 put at the real fades' times of year. With none in 250, the chance of such a period under each of those two ways of making up fades is under
about 1.2%, at 95% confidence, not none; that is a bound on these made-up fades, not a probability that the star is a pair. Those sets went through the
first search only, not the fit of the whole shape. The records are the project's (telescope-targets.md), quoted here, not worked again by `check`.

**The night left out, and why a fade is 0.15 mag.** ASAS-SN has the star 0.10 mag down at MJD 61247, not in an eclipse due. On the same images one of its
20 neighbours was down as much, and their spread was 0.05 mag, where it was 0.04 or less at the real fades. Those neighbours were 0.10 mag down by a
fault of the images on 14 of 19,937 nights, and 0.15 down on 2, so a night must be 0.15 mag down to count as a fade. That is a reason to leave the night
out, not proof that the star did not fade then (telescope-targets.md, 23 December 2026). A period twice this one, with two like eclipses a turn, is not ruled out and foretells the same dates.

## The forecast

| Eclipse | Middle (UTC) | ± hours | Begins | Ends |
|---|---|---|---|---|
| main | 20 Jun 2027 01:02 | 5 | 19 Jun 2027 07:38 | 20 Jun 2027 18:27 |
| main | 21 Dec 2028 02:29 | 5 | 20 Dec 2028 09:04 | 21 Dec 2028 19:53 |
| main | 24 Jun 2030 04:10 | 6 | 23 Jun 2030 10:46 | 24 Jun 2030 21:35 |
| main | 26 Dec 2031 05:38 | 6 | 25 Dec 2031 12:13 | 26 Dec 2031 23:02 |

The errors assume the period stays as fitted, and the cycle count is right. The June 2027 eclipse falls in a short night in the north; the December 2028 one in a long one.

## Known before

Gaia DR3 already listed it as variable (its variability summary, Gaia Collaboration 2022, VizieR I/358/varisum, row in `gaia.json`), with every class
flag of its specialised searches at 0, eclipsing pairs among them. Gaia DR4 lists it as variable, with no eclipsing-binary solution and no orbit. What
this note adds is the period and the forecast, not that the star varies. It is in none of the catalogues asked at its place, within 5 arcseconds, through VizieR's
copy at the Center for Astrophysics on 23 December 2026: VSX, the GCVS, ASAS-SN's, ZTF's (Chen and others 2020), TESS's eclipsing binaries (Prša and others 2022),
ATLAS's (Heinze and others 2018), WISE's (Chen and others 2018), ASAS-3's, Catalina's (Drake and others 2014), the Multiple Star Catalogue (Tokovinin 2018) and the
WDS. SIMBAD did not answer.

## Limits

The forecast rests on 5 main eclipses, each seen in a few faint nights or visits. Which star is eclipsed, and whether the second eclipse is real, are not
known. A fade that is not an eclipse, repeating by chance near this period, is unlikely by the test above but not ruled out.

## Data and how it was made

The record holds this note, `measurements.csv` and `fades.csv` (the measurements used), `surveys.csv` (each measurement's survey, in order), `gaia.json` (Gaia's rows), `results.json` (every number here), the figure,
`SHA256SUMS.txt` and the source code at the commit below. All of it was made by `tools/pair550_note.py` at commit fe89f19bc33f of
<https://github.com/Ryan-Clinton/SignalSearchYoke>, whose `check` works every number out again from the files.

![The measurements near the main eclipse, folded at the period, with the fitted shape](pair-550-days-eclipse.png)

## How this was made

Most of the work, including the code, analysis and note, was undertaken by AI tools (Claude and ChatGPT) under my direction. I retain responsibility
for the project's objectives, its direction, and the decision to publish.

## References

- Gaia Collaboration 2016, A&A 595, A1 (the mission); Gaia Data Release 4.
- Shappee, B. J. and others 2014, ApJ 788, 48; Kochanek, C. S. and others 2017, PASP 129, 104502; Hart, K. and others 2023, arXiv:2304.03791 (ASAS-SN).
- Bellm, E. C. and others 2019, PASP 131, 018002 (ZTF).
- Chen, X. and others 2018, ApJS 237, 28; Chen, X. and others 2020, ApJS 249, 18; Drake, A. J. and others 2014, ApJS 213, 9; Heinze, A. N. and others 2018, AJ 156,
  241; Prša, A. and others 2022, ApJS 258, 16; Tokovinin, A. 2018, ApJS 235, 6 (catalogues asked).

## Acknowledgements

This work uses data from the European Space Agency mission Gaia (<https://www.cosmos.esa.int/gaia>), processed by the Gaia Data Processing and
Analysis Consortium; from ASAS-SN (Shappee and others 2014; Kochanek and others 2017; Hart and others 2023); from the Zwicky Transient Facility; and
VizieR (CDS, Strasbourg), through its copy at the Center for Astrophysics.
