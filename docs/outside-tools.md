# Other teams' tools, held against this project's (23 December 2026)

Five groups of outside work were each read from their code and papers and run on this project's own stars before any judgement. The
reports and the scripts that made their numbers are kept as run in [benchmarks/outside](../benchmarks/outside/README.md); the results that matter are recorded in [gaia-fades.md](gaia-fades.md) and
[gaia-everyone.md](gaia-everyone.md), and the work they lead to is in [next-work.md](next-work.md) (S17 to S22).

| Group | What it does that we did not | Run on our stars | Taken up |
|---|---|---|---|
| gaiamock's DR4 module (the OpenOrbit pipeline, arXiv:2612.30798), OpenOrbit's and GAMS's catalogues (arXiv:2612.15890) | fits DR4's epoch astrometry afresh, with a jackknife, a scan-angle test, a runner-up period and null trials at a star's own times | refits agree with OpenOrbit to 1e-8; 95 of 95 shared orbits agree with DR4; 2228172687493835392's orbit doubtful (a pile of 98 to 100 day orbits near the north ecliptic pole); 4254464831022874240 a black-hole candidate there, refuted here | S21: both catalogues into gaia_named_nss.py, gaiamock under WSL for any orbit a claim rests on, an ecliptic-pole check |
| pyGaiafits, ESA's Gaia BH3 notebook | per-star orbit sampling (pyGaiafits fits the sky path without velocities) | pyGaiafits' grid finds the same periods; it reads only DR4's pre-release file and its stack (PyMC3, Theano) does not install; the BH3 notebook fits only BH3's pre-release data | not taken up; gaiamock covers the same ground |
| coniferest (isolation forest, AAD, PineForest), light-curve (about 50 measures of a light curve), Astromer 2, Astronomaly | scores of oddness, and rankings that learn from grades already given | on the 529: an isolation forest ranks not explained above repeating with an AUC of 0.61, Stetson's K alone 0.80; PineForest finds not explained stars three times faster than chance; Astromer 2 weak on Gaia's sparse visits; half the not explained are the shallowest quarter | light-curve's measures as a stored record per star; PineForest as an order of review only, never a selector, with a guard that keeps the raw score away from graded stars (Astronomaly's idea) |
| Tzanidakis and others' ZTF dipper search (arXiv:2508.03964) | a sky-wide histogram of dip times and a space-time cut against faults; injection of skew-normal dips | 79 of their 81 are fainter than our G 14; of the two left, one dipped after DR4 and one, seen 4 mag deep in all three bands, was scored 0 by our close-double guard reading summaries | S19: gaia_guard.py judges the 2,512 stars the guard zeroed from their measurements; classed and VSX stars to a queue of their own; G 14 to 16 dwarfs |
| Gaia DR4's map of behaviour (vari_unsupervised), the RVS outlier ranks, XP-TEAL and Gaia-HELIX | a learnt place for each variable; H-alpha from XP spectra | three not explained are Be-type H-alpha emitters in HELIX; NGC 957 167 shows H-alpha in absorption; nine of ours in the RVS ranks, all ordinary; the map does not set our not explained apart, and one or two dips barely move a star in it | S20 as recorded; HELIX among the catalogues of known kinds; XP-TEAL (GPL) run star by star, never copied in |
| LSDB, HATS, nested-pandas (data.lsdb.io) | Gaia DR4, its variability and orbit tables, ZTF DR22, VSX and others as sky-tiled Parquet | 10 stars cross-matched in 68 s for 1.7 GB; a target list costs gigabytes where TAP costs kilobytes; ZTF DR22 agrees with IRSA epoch for epoch but ends mid-2024 | for sky-wide jobs (VSX against DR4's vari_summary, about 120 GB) and random controls, in an environment of its own; not for target lists |
| AstroMCP's `whats_here` (github.com/datamonkeys-ai/AstroMCP, MIT; read 24 Dec 2026, not run) | one call for a place: TNS, SIMBAD, VSX, Gaia, TESS TOIs and CTOIs (ExoFOP), ZTF alerts (ALeRCE) and known asteroids at a time (SkyBoT) | not run; its SIMBAD, VSX and Gaia (DR3) all go to CDS, so it fails with them, and says so rather than answering "nothing known"; two days of work in October 2026 and none since | not taken up as a package; TNS, ExoFOP, ALeRCE and SkyBoT, which are not at CDS, as checks of our own before a star is called new (SkyBoT at a fade's own Gaia time, for one-visit oddities near the ecliptic) |

None of these tools has yet been tested here on planted events except where the row says so. A tool set aside here was set aside for
what it would cost now (pyGaiafits' stack does not install), not shown to be wrong: pyGaiafits stays the one way to fit an orbit by a
different method. Astromer 2, tried on Gaia's visits and then on ZTF's and ASAS-SN's curves (27 December 2026), added nothing to plain
light-curve measures there and is set aside for that use.

Three kinds of agreement are kept apart. gaiamock's refits matching OpenOrbit to 1e-8 shows only that the same pipeline gives the same
answer; OpenOrbit agreeing with DR4's own solutions is two fitting methods on the same measurements; neither is the independent check a
ground velocity or another survey's light gives.

Scored against our own grades, a ranking that finds "not explained" stars may only be finding the stars hardest to measure: half the not
explained are the shallowest fades. The rankings are still to be tested on held-out stars matched in brightness, depth, visits and
precision, and on planted unusual behaviour; and they have so far been run only on stars our search had already chosen.

## What the reviews recommended, and where it stands (26 December 2026)

The reports in [benchmarks/outside](../benchmarks/outside/README.md) each end with recommendations. Each one is listed here with what
became of it, so that a tool reviewed is not taken for a tool used.

| Report | Recommendation | Where it stands |
|---|---|---|
| orbits | gaiamock's refits for every star whose orbit carries a claim (S21) | done for the named stars; a known-answer test on Gaia BH3, 26 Dec 2026 (`benchmarks/outside/orbits/bh3_check.py`, orbits.md B7): the refit gives P 4159 ± 101 d, e 0.727, a0 26.98 mas, i 110.5°, within 1σ of the published solution, every flag passing; a case with periastron inside DR4's span, so orbits whose periastron falls outside it are not tested |
| orbits | OpenOrbit and GAMS against DR4 for the whole population | S25, proposed |
| orbits | pyGaiafits and ESA's BH3 notebook not taken up as tools | as set aside above; pyGaiafits fits without velocities, and it is its pre-release reader and its stack that keep it out |
| anomaly | PineForest, told the grades, as an order to look at stars in | built 26 Dec 2026 (`gaia_triage.py`): held out, PineForest 0.64 against a plain forest's 0.54, and 0.71 against 0.67 within cells of like brightness, depth and visits; amplitude alone, smallest first, scores 0.70 unmatched but 0.54 matched; first used on S19's 81 stars |
| anomaly | Astronomaly's distance guard; planted dips to check the order does not push the new down | to do with S19's planted fades |
| anomaly | Astromer 2 and the other learnt representations on ZTF, ASAS-SN and TESS curves (tried so far only on Gaia's sparse visits) | done for ZTF and ASAS-SN 27 Dec 2026 (`gaia_astromer.py`): its forest at chance (AUC 0.49), supervised no better than plain measures (0.82 against 0.85, 0.79 against 0.77); set aside for this use; TESS not tried |
| anomaly | an isolation forest over VSX's eclipsing pairs, for odd members of known kinds | S18 drew 1,000 of them by another rule; the forest is still to do |
| anomaly | PineForest's order set beside Gaia's map of behaviour | to do, S26 |
| dippers | reopen the stars zeroed for no fade in all bands, from the epochs | done 24 Dec 2026 (the guard's `colours` step) |
| dippers | a Gaia class or a VSX entry is not an explanation by itself | S18, started |
| dippers | fades on the same dates across the sky (their footnote 7) | built 26 Dec 2026 (`gaia_fade_times.py`): no flagged date in the main list or the lowered shallower guard; three six-hour spins in the shallower guard, the first consistent with stars along one scan; one star there rests only on one; none of S19's 81 has a faint visit on a flagged date |
| dippers | their ZTF deviation and score on our ZTF points, with skew-shaped planted dips over depth and length | built 26 Dec 2026 (`gaia_ztf_dips.py`): planted dips of 0.05 to 0.3 mag kept by their score 3 to 18 per cent when shorter than 10 days, 30 to 57 per cent at 10 to 30 days; the not explained have less dip-like ZTF light than the explained (score AUC 0.36), the explained being mostly eclipsing pairs |
| dippers | the g-r slope during a fade; their symmetry score | to do, S19 |
| dippers | go fainter than G 14 for dwarfs | to do, S19 |
| lsdb | LSDB and the hosted HATS catalogues for population-scale reads | to be used for S25 |
| spectra | the map's self-match, scan-angle flag, wording, absent stars, neighbours' classes, view errors, unscaled check | done in `gaia_unsupervised.py` (24 to 25 Dec 2026) |
| spectra | Gaia-HELIX in the known-kind lists | done 26 Dec 2026: `gaia_known.py` asks it for every star |
| spectra | XP-TEAL per star for new not explained | to do, as stars come |

GaiaUnlimited (gaiaunlimited.readthedocs.io, read 26 Dec 2026) gives Gaia DR3's selection functions, the chance that a star is in the
catalogue or a subsample of it; no DR4 version is released. The search's stars are bright enough for that chance to be near one, and what
the search misses among catalogued stars is measured by planting fades (S19), so it is not taken up.
