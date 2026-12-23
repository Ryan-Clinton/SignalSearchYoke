+++
title = "An F star that faded and brightened by a quarter of a magnitude over six years: Gaia DR4 6109325588241559296"
summary = "Gaia DR4 6109325588241559296, an F star, dimmed and brightened by about a quarter of a magnitude from 2019 to 2026 while its neighbours held steady; the cause is not known."
version = "1.1"
date = 2026-12-23
commit = "fe89f19bc33f"
pdf = "note-v1.1.pdf"
doi = "10.5281/zenodo.25573205"
based_on = ["https://gea.esac.esa.int/archive/", "https://asas-sn.osu.edu/", "https://irsa.ipac.caltech.edu/"]

[[revisions]]
version = "1.0"
date = 2026-12-23
note = "First version."
pdf = "note-v1.0.pdf"
doi = "10.5281/zenodo.25548220"

[[revisions]]
version = "1.1"
date = 2026-12-23
note = "Gaia DR4's orbit of the star's light centre (1,555 days, significance 22) added: 1.0 said Gaia gave no RUWE and left a companion unknown, missing that DR4 fits the star's motion as an orbit, which is why it has no RUWE. TESS's light from its images, searched for a period of its own from 0.2 to 13 days, added."
pdf = "note-v1.1.pdf"
doi = "10.5281/zenodo.25573205"
+++
## Summary

Gaia DR4 6109325588241559296 (G 13.99, BP−RP 0.75; about 6,298 K and log g 4.0 by Gaia DR4, so an F star;
parallax 0.780 ± 0.014 mas) dimmed and brightened by about a quarter of a magnitude over six years. In each of
ASAS-SN's 6 g-band cameras it was 0.11 to 0.15 mag below its usual in 2020 and 0.09 to 0.12 mag above it in 2026. The change is specific to this source: its 8
neighbours of like brightness and colour, measured by the same cameras, did not change so. Gaia DR4 finds its light centre going round an orbit of about
1,555 days, so it most likely has a companion. Whether the swing is the F star's own light, the companion's or matter's round them, or
something of the measurements at this one place is not known, nor is the cause. This note reports the behaviour and the tests made of it; it does not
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
0.15 mag and no neighbour's is over half of it the same way. The star's is **0.233 mag** (349 and 1143 measurements); the neighbours' are
-0.028 to +0.002. The test's verdict, in its own words, is "its own": the change is specific to the source and not shared by its neighbours. ASAS-SN's six
cameras are not six surveys: they share a pipeline and a place on the sky, so what they agree on is the source, not necessarily the star.

| Neighbour (Gaia DR4) | G | BP−RP | Away (arcmin) | Measurements 2020 / 2026 | 2020 less 2026 (mag) |
|---|---|---|---|---|---|
| 6109325519522080512 | 13.76 | 0.76 | 2.0 | 352 / 1137 | -0.002 |
| 6109323079980635264 | 13.42 | 0.89 | 3.0 | 355 / 1135 | +0.002 |
| 6109336067961767936 | 14.54 | 0.83 | 3.1 | 350 / 1151 | +0.000 |
| 6109336067961772160 | 14.45 | 0.82 | 3.2 | 353 / 1154 | -0.005 |
| 6109324007693574656 | 14.06 | 0.90 | 4.0 | 353 / 1155 | -0.003 |
| 6109324420010426240 | 14.34 | 0.81 | 4.4 | 356 / 1149 | -0.004 |
| 6109324248211729920 | 14.40 | 0.91 | 4.7 | 352 / 1150 | -0.028 |
| 6109324862389835264 | 13.77 | 1.02 | 5.2 | 355 / 1139 | -0.012 |

## Its colour, in Gaia

Gaia DR4's epoch photometry, with the project's filter for it (`gaia_curves.sound`: at least 5 detectors, an error not 5 times the usual unless the change is
5 errors itself, and the days Gaia's scan law makes doubtful left out), which keeps 82 of 85 visits; of 2020's 2, it keeps
2. Each year's median against the star's whole median: within 0.023 in every band from 2015 to 2018; in 2020, G +0.161,
BP +0.186 and RP +0.136 (2 visits). It fades more in blue: over the 77 visits with all three bands, BP changes 1.20 and RP 0.83 for each magnitude
of G, BP **1.44** times as much as RP (1.39 to 1.50, the middle 68 per cent of 2000 resamplings of whole visits).
Without 2020's visits it is 1.44 (1.38 to 1.49). For a sense of scale,
Casagrande and VandenBerg's (2018) mean coefficients for Gaia's bands, 3.374 and 2.035, would give 1.66 for interstellar dust; their coefficients depend on the star's
temperature, so this is an illustration, not a prediction for this star. Grey dust would give 1, and spots cooler than the star over more of its face would redden it too. The
colour alone does not choose between them.

## Its infrared, and what is near it

NEOWISE's W1 at the star, by visit: 12.63 in 2014 and 12.71 in
2024. A test fixed before its neighbours were read (`tools/gaia_f_star_infrared.py`), worked out again here from the exposures it read, finds the star's change of
0.060 mag between 2014 and 2019 to 2024 matched in part by 3 of 10 sources of like brightness nearby: verdict not settled, so much of it may be
NEOWISE's own drift. AllWISE has W1−W2 +0.04, as a star's own light gives; W3 and W4, where warm dust would show, are not detected (signal to noise under 5), so they say nothing of it. Gaia DR4 has 8 other sources within 30 arcseconds, the brightest G
17.7, 27 arcseconds away: too faint to move the star's light by this much unless its own changed many times over.

## Known before

The star is not in VSX. Maíz Apellániz and others (2023) flag it from the scatter of Gaia DR3's measurements, flag VVV for G, BP and RP; their row gives each band's spread beyond the instrument's at G 189, BP 124, RP 77 times its uncertainty; Gaia DR3's own
variability flag for it is NOT_AVAILABLE. Their row is kept in `catalogues.json`. What this note adds is the swing's shape over twelve years, its test against
its neighbours, and its colour. It is in no
other list of variable or binary stars searched at its place (VizieR's every table within 2 arcseconds, 22 December 2026). SIMBAD did not answer.

## A companion, in Gaia's orbit

Gaia DR4 fits the motion of the star's light centre as an orbit (nss_two_body_orbit, solution type Orbital), which is why it gives no RUWE for it: a period of
**1,555 ± 37 days**, eccentricity 0.35 ± 0.05, inclination 147 ± 6° (so
33° from face-on, far from edge-on), and a light-centre orbit of 0.483 ± 0.022 mas, 0.62 au at its parallax; significance
22.0, goodness of fit 0.95. Its closest approaches fall at MJD 56,904, 58,459, 60,015, 61,570. Gaia's masses (nss_masses, ORBITAL_M1), which rest on models of the star and are not measured by the orbit, put the star at 1.03 Suns (0.88 to 1.11) and its companion at 0.24 Suns at least (at most 1.89), with a flux ratio of 0.00 to 0.96 allowed.
Gaia lists no variability-induced motion for it (nss_vim_fl: 0 rows).

So the star most likely has a companion on an orbit of about four years. Two cautions. Gaia's measurements run to early 2020, and its own light shows the
swing already under way in them (G +0.12 in 2019, +0.16 in 2020); a star whose light changes beside an unresolved neighbour can make its light
centre move with the change, and an orbit a little shorter than Gaia's years of measurements does not rule that out. It is not tested here. And the yearly medians show no plain repeat of 2020's fading one period on: one period after
2020's faintness (+0.114 to +0.147 in the g cameras), in 2024, they are at -0.010 to +0.004, and one period before it, in 2016, the V cameras are at
+0.021 to +0.023. The period is about 4.26 years, not four, and a year's median smooths over what happens within it, so a link between the
swing and the place round the orbit is not ruled out. This was looked at after the orbit was found, not tested by a rule fixed beforehand. Whether the
companion, or matter round it, has to do with the swing is not known.

## What is not known

TESS has no light curve of it from MIT's quick-look pipeline. Its light made from TESS's full images (sectors 11, 38, 65, 102; `tools/gaia_f_star_tess.py`, a test fixed before the light was read, b4468bb) shows no periodic change of its own between 0.2 and 13 days against its 8 neighbours: verdict "none shown". Its strongest period from 0.2 to 13 days is 0.362 days, 2.7 thousandths of a magnitude, smaller than every neighbour's strongest, which are at 12.7 to 13.0 days, near TESS's own orbit; Spots and rotation are not ruled out: with much sky in TESS's pixels at G 14 a change below its noise would not show, nor one slower than 13 days, one that comes and goes, or one that differs between sectors. `tess_images.json` is that test's record as it stood, its periods and verdict kept, not its light: `check` reads them from it and does not work them out again. No spectrum is known: velocities would test Gaia's orbit, and a spectrum through the swing would tell dust from spots or a companion's light.

## What changed in 1.1

Gaia DR4's orbit of the star's light centre (1,555 days, significance 22) added: 1.0 said Gaia gave no RUWE and left a companion unknown, missing that DR4 fits the star's motion as an orbit, which is why it has no RUWE. TESS's light from its images, searched for a period of its own from 0.2 to 13 days, added. Every other number is as in 1.0 (doi:10.5281/zenodo.25548220), worked out from the same frozen files.

## Data and how it was made

The record holds this note, the ASAS-SN measurements of the star and its 8 neighbours as read (`asassn-*.csv`), Gaia's rows and epoch photometry
(`gaia.json`, `gaia_epochs.csv`), Gaia DR4's orbit and masses for the star (`gaia_orbit.json`), the TESS images' test (`tess_images.json`), NEOWISE's good exposures at the star (`neowise.csv`), every exposure the infrared test read (`neowise_test_rows.json`),
AllWISE's row (`allwise.json`), the catalogue rows found at its place (`catalogues.json`), `results.json` (every number here), the figure, `SHA256SUMS.txt`
and the source at the commit below. All of it was made by `tools/fstar_note.py` at
commit fe89f19bc33f of <https://github.com/Ryan-Clinton/SignalSearchYoke>, whose `check` works every number out again from the files.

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
