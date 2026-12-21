# The stellar work: how it runs, and the words for how sure

How the Gaia, TESS and ground-survey tools fit together: which runs after which, what each reads and writes, which
environment it needs, and what a result may be called. The findings themselves are in
[gaia-fades.md](gaia-fades.md), [gaia-everyone.md](gaia-everyone.md) and [gaia-census.md](gaia-census.md); the counts as
they stand are in [status.md](status.md), written from the records by `tools/status.py`. Each tool's own docstring
(`python tools/NAME.py --help` or the top of the file) is the authority on its options; this page is the map.

## Environments

| Packages | For | Recorded versions |
|---|---|---|
| `requirements.txt` | the radio search; nothing here | `docs/environments/core-windows.txt` |
| `requirements-stellar.txt` | every tool below and its tests | Gaia's tables: `docs/environments/gaia-windows.txt`; ASAS-SN, ZTF, TESS and the eclipse report: `docs/environments/gaia-ground-windows.txt` |

Without these packages the stellar tests skip rather than fail. GitHub's `stellar` job installs them and fails if any
stellar test is skipped ([CONTRIBUTING.md](../CONTRIBUTING.md)).

## Where the records are

Everything a tool writes goes under `data/analysis/gaia_overlap/` (the fades under `fades/`), which git ignores. The
servers' answers are kept beside them, so a rerun reads what is held and asks only for what is missing. The records are
not published; what can be reproduced from the repository alone is in
[reproducing-results.md](reproducing-results.md#the-stellar-work).

The outside services: Gaia DR4's tables (ESA's archive), ASAS-SN Sky Patrol (one star at a time, about 500 a day: a
run that hits the limit leaves the rest for the next run), ZTF (IRSA), TESS (MAST: MIT's quick-look light curves and the
images), and VizieR, SIMBAD, VSX and Zenodo for whether a star is already listed.

## The stars that faded: the pipeline, in order

Each step reads the files of the steps above it. A step run again rewrites its own file only; the steps below it are
not run by themselves, so after changing a step run every step below it that reads its file, ending with the grades.

| # | Step | Command | Reads | Writes (in `fades/`) |
|---|---|---|---|---|
| 1 | The northern stars, scored (the census side, below) | `gaia_everyone.py ... north`, `gaia_north.py` | Gaia DR4 | their tables |
| 2 | The stars that faded, their light curves, what each did | `gaia_fades.py list`, `curves`, `rank`, `neighbours` | step 1's tables | `list.json`, `ranked.json`, `neighbours.json` |
| 3 | What the ranking can find (made-up fades in real measuring times) | `gaia_inject.py run` | `ranked.json` | `found.json` |
| 4 | A period for each short fade, in Gaia, ASAS-SN and ZTF | `gaia_fades_period.py` | `ranked.json` | `periods.json` |
| 5 | Whether Gaia's blue and red support each fade | `gaia_fades_bands.py` | `periods.json` | `bands.json`, `spurious.json` |
| 6 | Other ways to a period for the rest: dips at any phase, every fade at once, Gaia's orbits, repeats at an orbit's period, Gaia alone | `gaia_fades_dips.py`, `gaia_fades_events.py`, `gaia_fades_orbits.py`, `gaia_fades_repeats.py`, `gaia_fades_alone.py` | `periods.json`, `ranked.json` | `dips.json`, `events.json`, `orbits.json`, `orbit_rows.json`, `repeats.json`, `alone.json` |
| 7 | How often the searches explain a fade by chance (shuffled measurements) | `gaia_fades_control.py` | steps 4 and 6 | `control.json` |
| 8 | One grade for every star, whichever search gave the period | `gaia_fades_confidence.py` | steps 4 to 6 | `confidence.json` |
| 9 | What TESS watched and saw | `gaia_tess.py`, then `gaia_tess_raw.py`; `gaia_tess_images.py` for stars MIT's light curves leave out | `ranked.json` | `tess.json` |
| 10 | The periods TESS's dips leave open | `gaia_tess_period.py` | `tess.json` | `tess_periods.json`, `tess_chance.json` |
| 11 | The eclipses timed to the minute | `gaia_tess_times.py` | `tess_periods.json` | `tess_times.json` |
| 12 | Which star the dimming comes from, by TESS's pixels | `gaia_tess_pixels.py` | `tess_times.json` | `tess_pixels.json` |
| 13 | TESS's word into the grades; the stars in conflict looked at again; the grades again | `gaia_tess_after.py` (runs 12 for changed stars, `gaia_fades_confidence.py tess`, `gaia_tess_conflicts.py`, then the grades again) | steps 8, 11, 12 | `confidence.json`, `conflicts.json` |
| 14 | Fades Gaia measured only once: seen by another survey at the moment? Then steps 4, 6 and 8 for them (`single`); and the once-measured fades no other survey measured, all of Gaia's bands supporting them, searched for dips and graded (`alone`) | `gaia_fades_single.py`; `gaia_fades_period.py single`; `gaia_fades_dips.py single`; `gaia_fades_confidence.py single`; `gaia_fades_dips.py alone`; `gaia_fades_confidence.py alone` | `ranked.json` | `single.json`, `periods_single.json`, `dips_single.json`, `confidence_single.json`, `dips_alone.json`, `confidence_alone.json` |
| 15 | Long fades from the ground | `gaia_fades_ground.py` | `ranked.json` | `ground.json` |
| 16 | Is the star already listed? | `gaia_known.py [all] SOURCE_ID ...` | Gaia's place | `../known.json` |
| 17 | The page of where things stand | `status.py` | `confidence.json`, `ranked.json`, the shared observing folder | `docs/status.md` |

Tools for one star at a time, run when a star needs them: `gaia_eclipse.py` (when an eclipsing star next fades, from
ASAS-SN's years), `gaia_rare.py` (a star seen to fade a few times; `watch` asks for new measurements of the watched
stars and is run at the start of each spell of work), `gaia_orbit.py`, `gaia_velocity.py`, `gaia_sb2_orbit.py` and
`gaia_widths.py` (Gaia's orbits, velocities and line widths), `gaia_crossing.py` (one giant's crossing), and `gaia_fades_infrared.py` (AllWISE's colours of the unexplained short fades against the eclipsing pairs among the same fades: dust shining in the infrared; `infrared.json`), and `gaia_fades_plates.py` (Harvard's DASCH plates of the same stars, about 1885 to 1990, from DASCH's public web API: a century's fading, as Tabby's star's was first claimed; `plates.json`, the curves in `fades/dasch/`).

**Validation steps, run before a step's result is leaned on:** step 3 (what the ranking finds), step 7 (how often a
grade is earned by chance), `gaia_tess_inject.py` (needs the `TESS_PRF` package; how often the pixel check names a star whose neighbour did the
eclipsing: with eclipses drawn with TESS's measured star images, on 21 December 2026, the star was always named when
it dims, and a neighbour was wrongly named the star in 4 of 396 tries, all under a pixel away), and `gaia_tess_times.py compare` (the same eclipses timed from MIT's light curves and
from the images), `gaia_window.py` (is a star's Gaia period one its scanning makes? the window of the times its velocities were measured, and the periods noise finds at those times; `everyone/window.json`), and `gaia_tess_others.py` (other teams' TESS light curves, TGLC, CDIPS, QLP, TESS-SPOC and eleanor, of the stars whose eclipses rest on light made here from the images: are the same eclipses there? `tess_others.json`).

## The census side

`gaia_overlap.py` (stars reported strange that lie in a radio beam), `gaia_census.py` (the census of them),
`gaia_curves.py` (was a star dim when it was recorded), `gaia_rank.py` (a first ranked list), `gaia_everyone.py` (every
Gaia star in a recorded beam, scored by light, motion, spectrum, place and infrared; `north` for the northern sky),
`gaia_north.py` (stars a small telescope in Britain can measure, searched for eclipses and odd light) and
`gaia_ground.py` (the ranked stars in ASAS-SN). Their findings are in [gaia-census.md](gaia-census.md) and
[gaia-everyone.md](gaia-everyone.md).

## From a finding to the telescope and to a report

- **The telescope.** A star worth a night gets a request in the shared folder (`observing/requests/ssy-GAIAID.json` in
  the private repository `common`; its README is the format), with every event, its error and the nights of usual
  brightness wanted. A request is a suggestion: TelescopeYoke weighs it with its own programmes, and Ryan agrees each
  night's plan at the start of the night. When a star's dates change, the request file changes with
  [telescope-targets.md](telescope-targets.md). TelescopeYoke's measurements come back in `observing/results/`;
  `tools/status.py` counts what they are worth. Their times are UTC at mid-exposure: turn them into BJD (TDB) before
  refining an ephemeris.
- **A report.** `tools/eclipse_report.py` makes a whole package from a clean commit and checks it
  ([reproducing-results.md](reproducing-results.md#the-stellar-work)); where it stands is in
  [publishing.md](publishing.md).

## How sure: the words

These words are used in the records, the docs and the reports, each in this sense only.

| Word | Means | Does not mean |
|---|---|---|
| **firm: seen to repeat** (`repeating`) | two surveys or more, each alone, see eclipses at the period, at different eclipses, Gaia's fade being one; or Gaia's orbit has the period and a survey sees an eclipse besides | that every fade of the star is explained: a fade at another time stays open |
| **firm: eclipses in TESS** | TESS's eclipses, timed and found without the fade, put one at Gaia's fade, and the pixels are consistent with the star itself | that the pixels prove whose the light is: the check's own error rate is measured (above), and a neighbour under a pixel away can still be mistaken for it |
| **joint fit** (`period fitted with the fade`) | TESS's eclipses fit a period only with Gaia's fade among them | an independent test of the fade: the fade helped choose the period |
| **provisional** (`one survey`, `orbit`, `possible`) | one survey alone, or Gaia's orbit lined up, or only a possible period | an explanation to report as found |
| **in conflict** (`conflicted`) | the star's own eclipses in TESS leave Gaia's fade out | that the fade is wrong: it is looked at again (`gaia_tess_conflicts.py`) |
| **not explained** | nothing tried so far explains it; why is kept with it | inexplicable, or new: unexplained is the end of the searches, not a discovery |
| **consistent with** | the measurements allow it, and say what else they allow | shown or proved |
| **not in the lists** | the lists asked (named, with the date and server) do not have it | undiscovered: no list searched has everything (`gaia_known.py`) |
| **a good measurement** (TelescopeYoke) | the run's photometry passed its checks | a night of usual brightness: that needs the length and the other conditions in [status.md](status.md) |
| **inconclusive** (TelescopeYoke) | the run could not have shown a fade of the depth given | that the star did or did not fade |

A grade changes only by a rerun of the steps above it, and the change is written where the star's finding is, with
the date and what moved it. A grade's history is kept in the text; the current grade is whatever the records say now.
