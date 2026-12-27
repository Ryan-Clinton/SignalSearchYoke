# The stellar anomaly pipeline (Gaia DR4, TESS, ASAS-SN, ZTF): how it runs, and the words for how sure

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
Some steps keep each star's answer and pass over a star they have: running one again does not by itself work out
afresh what has changed above it. [Running steps again](#running-steps-again) says which do, and what to do.

| # | Step | Command | Reads | Writes (in `fades/`) |
|---|---|---|---|---|
| 1 | The northern stars, scored (the census side, below) | `gaia_everyone.py fetch`, `light`, `infrared`, `score`, each with `north`; `gaia_north.py light`, `vsx`, `pick`, `study`; `gaia_pairs_strange.py` (the unlisted eclipsing pairs, marked by what is strange about each); `gaia_named_nss.py` (Gaia DR4's non-single-star solutions for every star the docs name, as one table: [gaia-dr4-solutions.md](gaia-dr4-solutions.md)); `gaia_south_infrared.py` (the south's two unlisted pairs with rare infrared: W3 point-like, and Spitzer at 2 arcseconds); `gaia_unlisted_catalogues.py` (the unlisted eclipsing pairs of either sky read in nine catalogues); `gaia_unlisted_release.py` (`make`, `check`: those pairs of both skies as a data release, queue item 8); `gaia_long_periods_dr4.py` (the fade periods over 200 days, or with `all` of any length, against Gaia DR4's orbits made without the light); `gaia_fade_orbit_conflicts.py` (the fade stars whose period disagrees with a DR4 velocity orbit: which period TESS's dips keep); `gaia_unlisted_tess.py` (whether TESS's dips bear out Gaia's eclipse period for each of those pairs, against periods 3% off); `gaia_unlisted_tess_near.py` (those TESS did not bear out: near misses, a period within 0.3% keeping every dip, or wrong); `gaia_unlisted_tess_own.py` (TESS's own period for them, by a blind search against scrambled dips; `scrambles`, each star against 19 scramblings of its own dips); `gaia_f_star_tess.py` (the southern F star's TESS light from the images, for a spin or spots, against its neighbours); `gaia_f_star_skymapper.py` (the colour of its fade in SkyMapper's six bands, against the same neighbours); `gaia_period_release.py` (the 87 pairs whose Gaia eclipse period TESS shows wrong, as a table), `catalogues` (the other catalogues that list each), `make` (the data release, in publish/drafts/gaia-periods) and `check` (the table made again from a release folder alone); `gaia_outer_orbits.py` (whether the light-centre orbits are false wobbles made by the eclipses, and the outer orbits kept as likely third stars); `gaia_triples.py` (their outer orbits tested by TESS's eclipse times); `gaia_fade_gas.py` (NGC 957 167's Paschen lines in Gaia's spectra through its 2015 fade); `gaia_pairs_periods.py` (which period TESS's eclipses keep where Gaia's orbit and eclipses disagree); `gaia_f_star_infrared.py` (6109325588241559296's W1 in NEOWISE against its neighbours); `gaia_f_star_control.py` (6109325588241559296's slow swing against its neighbours in ASAS-SN); `gaia_south_ground.py` (the southern stars held faint over visits, in ASAS-SN; `gaia_south_ground.py tess`, 6108480750996101248's period in TESS); `gaia_pairs_environment.py` (hidden neighbours Gaia found beside the unlisted pairs, against pairs in VSX; `gaia_pairs_environment.py blended`, Gaia's counts of blended passes; `blended all`, the same for every unlisted pair, marked or not); `gaia_pairs_timed.py` (the pairs left not settled, timed in TESS's light at the orbit's and the eclipses' periods); `gaia_pairs_second.py` (a second pair's period looked for between eclipses); `gaia_third_eclipse.py` (dips in 1866912508511597056's light its inner pair does not explain); `gaia_third_reach.py` (whether its third star can eclipse the pair at all, from DR4's orbits; with STAR INNER, a star with only the light centre's orbit, its conjunctions dated; `screen`, every likely triple of both skies); `gaia_third_ground.py ephemeris` and `look` (5609723138263632256's past conjunctions in ASAS-SN, the inner eclipses left out by TESS's ephemeris), `windows` and `all` (the same for the screen's 16 sharp triples); `gaia_one_eclipse.py` (which likely triples' eclipse periods rest on one eclipse Gaia caught, and whether those fall at the outer orbit's conjunctions); `gaia_s12_timing.py` (974684558008130944's period from the ground's measurements in its eclipses); `gaia_faint_nights.py` (1861222084858776576's faint nights against the other stars the same cameras measured); `gaia_two_sets_search.py` (two sets of TESS dips, each keeping a period, looked for where TESS settled none; `gaia_two_sets_search.py fit`, the periods found put to the eclipse fit and Gaia's fade; `gaia_two_sets_search.py pixels`, whose pixels those eclipses come from); `gaia_two_sets.py` (whose pixels each of 1999901841509457536's two sets of TESS dips comes from; `gaia_two_sets.py timed`, each set timed in TESS's light); `gaia_s10_timing.py` (the weakly explained fades' periods fitted to every survey's eclipses; `gaia_s10_timing.py scaled`, the range widened by the reduced chi-squared), `control` (the same measure on the stars beside it) | Gaia DR4 | their tables |
| 2 | The stars that faded, their light curves, what each did | `gaia_fades.py list`, `curves`, `rank`, `neighbours` | step 1's tables | `list.json`, `ranked.json`, `neighbours.json` |
| 3 | What the ranking can find (made-up fades in real measuring times) | `gaia_inject.py sample`, then `check`, then `run` | step 1's tables of the north and Gaia's bulk measurements (`sample` keeps a random sample's in `../inject/curves/`; `check` asks whether Gaia's own summaries come back from them, and is passed before `run` is leaned on) | `../inject/found.json` (not in `fades/`) |
| 4 | A period for each short fade, in Gaia, ASAS-SN and ZTF | `gaia_fades_period.py` (`single`: step 14) | `ranked.json` | `periods.json` |
| 5 | Whether Gaia's blue and red support each fade | `gaia_fades_bands.py` | `periods.json` | `bands.json`, `spurious.json` |
| 6 | Other ways to a period for the rest: dips at any phase, every fade at once, Gaia's orbits, repeats at an orbit's period, Gaia alone | `gaia_fades_dips.py` (`single`, `alone`: step 14), `gaia_fades_events.py`, `gaia_fades_orbits.py` (and `gaia_third_star.py`: one star's fade at an orbit's crossing, asked of its other turns), `gaia_fades_repeats.py`, `gaia_fades_alone.py` | `periods.json`, `ranked.json` | `dips.json`, `events.json`, `orbits.json`, `orbit_rows.json`, `repeats.json`, `alone.json` |
| 7 | How often the searches explain a fade by chance (shuffled measurements) | `gaia_fades_control.py` | steps 4 and 6 | `control.json` |
| 8 | One grade for every star, whichever search gave the period | `gaia_fades_confidence.py` (`tess`: step 13; `single`, `alone`: step 14) | steps 4 to 6 | `confidence.json` |
| 9 | What TESS watched and saw | `gaia_tess.py` (`again STAR ...` for sectors since), then `gaia_tess_raw.py`; `gaia_tess_images.py` for stars MIT's light curves leave out (its own checks: `check` on stars that have a light curve, `planted` with dips put into the images) | `ranked.json` | `tess.json` |
| 10 | The periods TESS's dips leave open | `gaia_tess_period.py`; `chance` for `tess_chance.json` | `tess.json` | `tess_periods.json`, `tess_chance.json` |
| 11 | The eclipses timed to the minute | `gaia_tess_times.py` (`compare`: validation, below) | `tess_periods.json` | `tess_times.json` |
| 12 | Which star the dimming comes from, by TESS's pixels | `gaia_tess_pixels.py` | `tess_times.json` | `tess_pixels.json` |
| 13 | TESS's word into the grades; the stars in conflict looked at again; the grades again | `gaia_tess_after.py [EARLIER]` (runs 12 for the stars new to the pixels, with a second kind they lack, or whose period differs from the timing the pixels were last asked about, then `gaia_fades_confidence.py tess`, `gaia_tess_conflicts.py`, then the grades again) | steps 8, 11, 12; the earlier timing: EARLIER if given, else `tess_times_pixelled.json`, which it keeps after each full run (without either it says a changed period cannot be seen) | `confidence.json`, `conflicts.json`, `tess_times_pixelled.json` |
| 14 | Fades Gaia measured only once: seen by another survey at the moment? Then steps 4, 6 and 8 for them (`single`); and the once-measured fades no other survey measured, all of Gaia's bands supporting them, searched for dips and graded (`alone`) | `gaia_fades_single.py`; `gaia_fades_period.py single`; `gaia_fades_dips.py single`; `gaia_fades_confidence.py single`; `gaia_fades_dips.py alone`; `gaia_fades_confidence.py alone` | `ranked.json` | `single.json`, `periods_single.json`, `dips_single.json`, `confidence_single.json`, `dips_alone.json`, `confidence_alone.json` |
| 15 | Long fades from the ground | `gaia_fades_ground.py` | `ranked.json` | `ground.json` |
| 16 | Is the star already listed? | `gaia_known.py [all] SOURCE_ID ...` | Gaia's place | `../known.json` |
| 17 | The page of where things stand | `status.py` (refuses to write over a page made from records this machine lacks, unless `--partial`) | `confidence.json`, `ranked.json`, `single.json`, `confidence_single.json`, `dips_alone.json`, `confidence_alone.json`, `confidence_alone_moved.json`, `rules.json`, the shared observing folder | `docs/status.md`, with each record's checksum |

Tools for one star at a time, run when a star needs them: `gaia_eclipse.py` (when an eclipsing star next fades, from
ASAS-SN's years), `gaia_rare.py` (a star seen to fade a few times; `watch` asks for new measurements of the watched
stars and is run at the start of each spell of work), `gaia_orbit.py`, `gaia_velocity.py`, `gaia_sb2_orbit.py` and
`gaia_widths.py` (Gaia's orbits, velocities and line widths), `gaia_crossing.py` (one giant's crossing), and `gaia_fades_infrared.py` (AllWISE's colours of the unexplained short fades against the eclipsing pairs among the same fades: dust shining in the infrared; `infrared.json`), and `gaia_fades_plates.py` (Harvard's DASCH plates of the same stars, about 1885 to 1990, from DASCH's public web API: a century's fading, as Tabby's star's was first claimed; `plates.json`, the curves in `fades/dasch/`).

**Validation steps, run before a step's result is leaned on:** step 3 (what the ranking finds), step 7 (how often a
grade is earned by chance), `gaia_tess_inject.py` (needs the `TESS_PRF` package; how often the pixel check names a star whose neighbour did the
eclipsing: with eclipses drawn with TESS's measured star images, on 21 December 2026, the star was always named when
it dims, and a neighbour was wrongly named the star in 4 of 396 tries, all under a pixel away), and `gaia_tess_times.py compare` (the same eclipses timed from MIT's light curves and
from the images), `gaia_elsewhere.py` (the not explained asked of services beyond CDS: ExoFOP's TESS objects of interest, ALeRCE's ZTF alerts and classes, SkyBoT's known bodies at each fade as Gaia saw it; `fades/elsewhere.json`, S27), `gaia_second_way.py` (`held`: the forest fitted on half the crowd, the other half scored by both and planted events in it, `second_way/held.json`; a second way to odd stars, beside the search's rules: light-curve's measures of a random crowd's Gaia curves, an isolation forest fitted on the crowd alone, each score ranked among stars of like brightness and measurements; the crowd's oddest of no known kind, and the fades scored by the same forest; `second_way/`, S24), `gaia_triage.py` (an order to look at stars in, never a rule that chooses them: a PineForest on the same measures, told the grades already given, checked on held-out stars plainly and within cells of like brightness, depth and visits, against a plain isolation forest and amplitude alone; `beside` its held-out order set beside Gaia DR4's map of behaviour, `fades/triage_beside_map.json`, S26; `fades/triage_s19.json`), `gaia_fade_times.py` (fades on the same dates across the sky: each list's faint visits binned by day and by six-hour spin, places 10 degrees apart counted against draws of the same stars' ordinary visits, so the scanning law is in both; a star whose fade rests only on such a date is suspect; `fades/fade_times.json`), `gaia_ztf_dips.py` (Tzanidakis and others' ZTF dip search on our own ZTF light: `--dwarfs` the same over 3,000 northern dwarfs of G 14 to 17 drawn at random, with their own 81 candidates as stars that must come back, `fades/ztf_dips_dwarfs.json`, S19; deviation from each band's biweight level, r peaks borne out in g, their dip score and skewness cut, each dip set beside Gaia's faint visits; planted skew-normal dips at real times; `fades/ztf_dips.json`), `gaia_orbit_light.py` (every star of the fade lists against OpenOrbit's whole catalogue, read locally after `gaia_open_orbits.py get`, and each not explained star's fades timed against its orbit's conjunctions, against random times; `fades/openorbit_ours.json`, `fades/openorbit_conjunctions.json`, S25), `gaia_behaviours.py` (each explained star's other fades in Gaia set against the period that explains one, in an eclipse, at half phase or outside, against chance; `fades/behaviours.json`, S17; `ground`: those fades in ASAS-SN and ZTF at the same moment, `behaviours_ground.json`; `fold`: each survey folded at each fade's phase, `behaviours_fold.json`; `slow`: yearly changes in G and BP - RP of every graded star against ordinary stars, `behaviours_slow.json`; `timing`: the explained eclipsers' eclipse times season by season in ASAS-SN and ZTF, a curved O - C against the seasons shuffled, `behaviours_timing.json`; `timing long`: the periods over 30 days, each eclipse timed by itself, `behaviours_timing_long.json`), `gaia_gams.py` (GAMS's weighing of DR4's orbits, below the main-sequence or triple limit, for the graded stars and for the orbits OpenOrbit disputes against every northern GAMS row; `fades/gams.json`, S25), `gaia_orbit_rv.py` (where DR4 and OpenOrbit fit different periods to one wobble, APOGEE DR17's visit velocities fitted with a circular orbit at each, calibrated on the stars where they agree against a decoy period; `dr4` the same with Gaia DR4's own epoch velocities, independent where DR4's orbit did not use them; `rejected` the DR4 orbits OpenOrbit flags or lacks, against a decoy; `ooonly` OpenOrbit's sound orbits that DR4 gives no solution, the same way; `north/openorbit_vs_dr4_rv.json`, `openorbit_vs_dr4_rv_gaia.json`, `openorbit_rejected_rv_gaia.json`, `openorbit_only_rv_gaia.json`, S25), `gaia_triple_timing.py` (eclipse times by ZTF season for the eclipsing pairs whose wobble has another period, against the line-of-sight curve OpenOrbit's orbit foretells, shuffled seasons as the control; `north/triple_timing.json`, S25), `gaia_open_orbits.py` (every star the docs name against OpenOrbit's and GAMS's fresh fits of DR4's epoch astrometry: which orbits agree with DR4's, which each lacks, and 89 to 100 day orbits near the ecliptic poles marked; `open_orbits.json`, S21), `gaia_guard.py` (the northern stars the close-double guard scored 0 although G fell 0.3 mag or more, judged again visit by visit with gaia_fades.py's rules, a fade kept only where BP and RP were faint at the same visit, S19; `fades/guard/`), `gaia_quadruples.py` (a second set of eclipses beneath the first: a box search of TESS's light for both pairs of Kostov's known quadruples, the first period's eclipses taken out and its harmonics set aside, before the search is run on our own pairs; `quadruples.json`, S22), `gaia_known_more.py` (stars already in VSX that do something more: Gaia's light folded on VSX's period, the phase model taken out, a fade left only where BP and RP are faint too, S18; `fades/known_more/`), `gaia_unsupervised.py` (where our stars sit in Gaia DR4's map of behaviour, `vari_unsupervised`, against a random sample of it, S20), `gaia_signal_pixels.py` (which star a periodic signal between eclipses comes from, a sine fitted to each TESS pixel, S7), `gaia_fades_environment.py` (hidden neighbours Gaia found in its own images about each short fade's star, DR4 GaiaSourceEnvironment, by the colours' verdict and the detectors' flags; `environment.json`), `gaia_fades_scan.py` (did a close companion fall in or out of Gaia's window on the passes that faded? each pass's scan angle from DR4's commanded scan law, against the companion's place; `scan.json`), `gaia_scan_companions.py` (the companion lead tested on stars not chosen for their fades: do stars with a close near-equal companion read faint when the scan puts it at the window's edge? a test fixed before; the scan law kept in `data/gaia_scanlaw/`; `scan_companions.json`), `gaia_fades_neighbours.py` (is there light beside a short fade's star in Gaia's wider blue and red windows? catalogued neighbours within 3.5 arcseconds and the colour-corrected BP/RP excess, by group, with a test fixed before; `neighbours.json`), `gaia_tess_duplicates.py` (did MAST list a TESS sector twice for any unlisted pair, which the dip tests would count twice? `tess_duplicates.json`; `gaia_triples.light` keeps one product a sector since 23 December 2026), `gaia_fades_alone_tess.py` (`names`, `run`, `verdict`: the once-measured fades no other survey saw that do not repeat on the ground, put through steps 9 to 12 by name and judged by step 13's rule, against the fades moved; a test fixed before; `alone_tess.json`), `gaia_fades_flags.py` (did Gaia's own variability processing keep each short fade's passes? VariEpochFlags' G detectors, blue and red kept on the fade's passes against the star's others, and SpuriousSignal's scan-angle signal, by the colours' verdict; DR4 publishes no measurement detector by detector; `flags.json`), `gaia_second_lines.py` (does a star with an unseen companion hide a second set of lines in Gaia's epoch spectra? its own lines taken out, the leftovers stacked in a companion's frame against shuffled ones; `everyone/second_lines.json`), `gaia_window.py` (is a star's Gaia period one its scanning makes? the window of the times its velocities were measured, and the periods noise finds at those times; `everyone/window.json`), `gaia_hidden_pair.py` (could a heavy unseen companion be two ordinary stars in a close pair? the swing such a pair makes in TESS's light, and its eclipses round an orbit seen edge on in ZTF and TESS, two tests fixed before; `everyone/hidden_pair.json`), and `gaia_tess_others.py` (other teams' TESS light curves, TGLC, CDIPS, QLP, TESS-SPOC and eleanor, of the stars whose eclipses rest on light made here from the images: are the same eclipses there? `tess_others.json`).

## Running steps again

Four things look alike and are not. Each needs its own action:

| What | When | What to do |
|---|---|---|
| **Resume** | a run was cut short (ASAS-SN's daily limit, a crash) | run the same step again: the steps that keep answers pass over the stars done and do the rest |
| **Refresh what the surveys hold** | new ASAS-SN or ZTF measurements, or TESS sectors, are wanted for some stars | `gaia_forget.py STAR ... --measurements`, then the steps from 4 (or 9 for TESS: `gaia_tess.py again STAR ...`) down to the grades |
| **Rework after something above changed** | a step above was run again, a star's fade or ranking changed, a correction was made by hand | `gaia_forget.py STAR ... --in RECORD ...` for the stars it touched (all of them, if unsure), in the records of the steps below the change only, then every step from the one that changed down to the grades |
| **Rework after a change of method** | a step's rules changed: the same measurements would give another answer | raise that tool's `RULES`: its kept answers are set aside under their own name (`fades/rules.json` says which rules made each record) and every star is worked out again; then the steps below it |

Which steps keep answers star by star, and pass over a star they have: `gaia_fades.py curves` and `neighbours`,
`gaia_fades_period.py`, `gaia_fades_dips.py`, `gaia_fades_events.py`, `gaia_fades_single.py`, `gaia_fades_ground.py`,
`gaia_inject.py sample` and the survey measurements under `../ground/`. Of these, only `gaia_fades_period.py` also notices
by itself a star whose fade in `ranked.json` is no longer the one it was timed from, and `gaia_fades_single.py` asks again an
answer given under other rules; for the rest, forgetting is how a change above reaches them. The grades
(`gaia_fades_confidence.py`), the bands, the control, TESS's periods and times, and the status page are worked out whole
each time they run, so running them again is enough. `gaia_tess_after.py` finds by itself the stars whose TESS period
changed since their pixels were asked (step 13). `tests/test_gaia_rerun.py` holds these behaviours.

## When a service does not answer

VizieR, SIMBAD and Gaia's archive are reached only through `tools/catalogues.py`: VizieR's copies at CDS, Harvard, IDIA, China-VO and NAOJ, SIMBAD's at CDS,
Harvard and IDIA (the routes CDS's own page, https://cds.unistra.fr/, lists since its incident of 7 December 2026), and Gaia's archive at
ESA, then Potsdam's copy (DR3 and DR4), then for a question DR3 can answer (places, neighbours, magnitudes) GAVO's DR3 at Heidelberg. Each
is tried in turn, and the one that answered is recorded with the answer. No step calls one of their servers directly.

"Down", "not answering" or "could not be checked" is written, to Ryan or in a record, only after every route has been asked, then asked
again after waits as a job, and it names each route tried and what each said (`catalogues.Unanswered` carries that list). "SIMBAD down"
on its own is written only where VizieR's every table (`gaia_known.py all`), VSX and the variable-star catalogues have already answered
what SIMBAD would have: they hold its lists of variables.

## The census side

`gaia_overlap.py` (stars reported strange that lie in a radio beam), `gaia_census.py` (the census of them),
`gaia_curves.py` (was a star dim when it was recorded), `gaia_rank.py` (a first ranked list), `gaia_everyone.py` (every
Gaia star in a recorded beam, scored by light, motion, spectrum, place and infrared; `north` for the northern sky),
`gaia_north.py` (stars a small telescope in Northern Ireland can measure, searched for eclipses and odd light) and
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
- **A note.** `tools/forecast_note.py` (`make`, `check`) makes a short note's package the same way: 469659419765261312's January 2027 eclipse foretold. `tools/fstar_note.py` (`make`, `check`) the same for 6109325588241559296's swing, and `tools/pair550_note.py` (`make`, `check`) for 370895959591587712's eclipse of June 2027.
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
| **a companion in Gaia's window** | every pass of the fade had a near-equal companion at the edge of Gaia's window along the scan, which a test fixed beforehand found makes deep faint passes (`gaia_scan_companions.py`) | that the star did not fade: it is the likelier cause, not shown to be the only one |
| **not explained** | nothing tried so far explains it; why is kept with it | inexplicable, or new: unexplained is the end of the searches, not a discovery |
| **consistent with** | the measurements allow it, and say what else they allow | shown or proved |
| **not in the lists** | the lists asked (named, with the date and server) do not have it | undiscovered: no list searched has everything (`gaia_known.py`) |
| **a good measurement** (TelescopeYoke) | the run's photometry passed its checks | a night of usual brightness: that needs the length and the other conditions in [status.md](status.md) |
| **inconclusive** (TelescopeYoke) | the run could not have shown a fade of the depth given | that the star did or did not fade |

A grade changes only by a rerun of the steps above it, and the change is written where the star's finding is, with
the date and what moved it. A grade's history is kept in the text; the current grade is whatever the records say now.
