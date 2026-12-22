+++
title = "An F star that faded and brightened by a quarter of a magnitude over six years: Gaia DR4 6109325588241559296"
summary = "Gaia DR4 6109325588241559296, an F star, dimmed and brightened by about a quarter of a magnitude from 2019 to 2026 while its neighbours held steady; the cause is not known."
version = "1.0"
date = 2026-12-22
commit = "73472bb40446"
pdf = "note-v1.0.pdf"
based_on = ["https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/", "https://irsa.ipac.caltech.edu/"]

[[revisions]]
version = "1.0"
date = 2026-12-22
note = "First version."
pdf = "note-v1.0.pdf"
+++
**DRAFT, not published: it awaits review.**

## Summary

Gaia DR4 6109325588241559296 (G 13.99, BP−RP 0.75; about 6,298 K and log g 4.0 by Gaia DR4, so an F star;
parallax 0.780 ± 0.014 mas) dimmed and brightened by about a quarter of a magnitude over six years. In each of
ASAS-SN's 6 g-band cameras it was 0.11 to 0.15 mag below its usual in 2020 and 0.09 to 0.12 mag above it in 2026. Its 8
neighbours of like brightness and colour did not change so. The cause is not known. This note reports the behaviour and the tests made of it; it does not
say what the star is doing.

## The swing, and its neighbours

ASAS-SN's measurements, each camera, field and band on its own usual, the median of each year with 10 measurements or more:

| Camera | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|---|---|
| bG/g |  | +0.063 | +0.132 | +0.065 | +0.018 | +0.009 | -0.002 | -0.077 | -0.110 |
| bH/g | -0.043 | +0.066 | +0.118 | +0.061 | +0.018 | +0.014 | -0.005 | -0.068 | -0.113 |
| bk/g | -0.044 | +0.050 | +0.147 | +0.076 | +0.034 | +0.039 | +0.004 | -0.053 | -0.091 |
| bl/g | -0.060 | +0.042 | +0.139 | +0.066 | +0.037 | +0.028 | +0.003 | -0.063 | -0.098 |
| bo/g | -0.067 | +0.063 | +0.123 | +0.081 | +0.014 | +0.013 | -0.007 | -0.081 | -0.117 |
| bp/g | -0.076 | +0.053 | +0.114 | +0.071 | +0.029 | +0.014 | -0.010 | -0.073 | -0.112 |

Positive is fainter. The older V-band cameras (be/V, bf/V, bg/V, bh/V) cover 2014 to 2018, when the star held steady.

**A test fixed before its neighbours were read** (`tools/gaia_f_star_control.py`, committed at c223074): up to 8 stars of Gaia DR4 within 10 arcminutes, G within
0.7 of the star's and BP−RP within 0.3, nearest first; the measure, the median of 2020's measurements less 2026's; the swing is the star's own if it is over
0.15 mag and no neighbour's is over half of it the same way. The star's is **0.233 mag**; the neighbours' are -0.028 to +0.002. Verdict: **its own**.

## Its colour, in Gaia

Gaia DR4's epoch photometry, each year's median against the star's whole median: within 0.025 in every band from 2015 to 2018; in 2020, G +0.162,
BP +0.187 and RP +0.136 (2 visits). It fades more in blue: over all 85 visits, BP changes 1.19 and RP 0.83
for each magnitude of G, BP 1.44 times as much as RP. Interstellar dust would make it 1.66 times
(Casagrande and VandenBerg 2018's coefficients, 3.374 and 2.035), grey dust 1; spots cooler than the star over more of its face would redden it too. The colour alone does
not choose between them.

## Its infrared, and what is near it

NEOWISE's W1 at the star, by visit: 12.63 in 2014 and 12.71 in
2024. A test fixed before its neighbours were read (`tools/gaia_f_star_infrared.py`) found the star's change of
0.060 mag between 2014 and 2019 to 2024 matched in part by 3 of 10 sources of like brightness nearby: verdict not settled, so much of it may be
NEOWISE's own drift. AllWISE has W1−W2 +0.04, as a star's own light gives; W3 and W4, where warm dust would show, are not detected (signal to noise under 5), so they say nothing of it. Gaia DR4 has 8 other sources within 30 arcseconds, the brightest G
17.7, 27 arcseconds away: too faint to move the star's light by this much unless its own changed many times over.

## Known before

The star is not in VSX. Maíz Apellániz and others (2023) flag it as variable in Gaia DR3's G, BP and RP from the scatter of its measurements. It is in no
other list of variable or binary stars searched at its place (VizieR's every table within 2 arcseconds, 22 December 2026). SIMBAD did not answer.

## What is not known

TESS has no light curve of it from MIT's quick-look pipeline, so a spin or spots on a scale of days is not tested. No spectrum is known. Whether it has a
companion close enough to be unresolved is not known (Gaia DR4 gives no RUWE for it). Each of these could favour or rule out dust, spots, or a
companion's light.

## Data and how it was made

The record holds this note, the ASAS-SN measurements of the star and its 8 neighbours as read (`asassn-*.csv`), Gaia's rows and epoch photometry, NEOWISE's
visits, `results.json` (every number here), the figure, `SHA256SUMS.txt` and the source at the commit below. All of it was made by `tools/fstar_note.py` at
commit 73472bb40446 of <https://github.com/Ryan-Clinton/SignalSearchYoke>, whose `check` works every number out again from the files.

![The star's nights in ASAS-SN against its 8 neighbours'](f-star-swing.png)

## How this was made

Most of the work, including the code, analysis and note, was undertaken by AI tools (Claude and ChatGPT) under my direction. I retain responsibility
for the project's objectives, its direction, and the decision to publish.

## References

- Gaia Collaboration 2016, A&A 595, A1 (the mission); Gaia Data Release 4.
- Casagrande, L. and VandenBerg, D. A. 2018, MNRAS 479, L102 (Gaia's extinction coefficients).
- Maíz Apellániz, J. and others 2023, A&A 677, A137 (variability in Gaia DR3).
- Shappee, B. J. and others 2014, ApJ 788, 48; Kochanek, C. S. and others 2017, PASP 129, 104502; Hart, K. and others 2023, arXiv:2304.03791 (ASAS-SN).
- Mainzer, A. and others 2014, ApJ 792, 30 (NEOWISE).

## Acknowledgements

This work uses data from the European Space Agency mission Gaia (<https://www.cosmos.esa.int/gaia>), processed by the Gaia Data Processing and
Analysis Consortium; from ASAS-SN; and from NEOWISE, a project of the Jet Propulsion Laboratory and the California Institute of Technology funded by NASA.
