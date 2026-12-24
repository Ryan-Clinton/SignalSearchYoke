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

None of these tools has yet been tested here on planted events except where the row says so. A tool set aside here was set aside for
what it would cost now (pyGaiafits' stack does not install; Astromer 2 was tried only on Gaia's sparse visits), not shown to be wrong:
pyGaiafits stays the one way to fit an orbit by a different method, and Astromer 2 is still to be tried on ZTF, ASAS-SN and TESS curves.

Three kinds of agreement are kept apart. gaiamock's refits matching OpenOrbit to 1e-8 shows only that the same pipeline gives the same
answer; OpenOrbit agreeing with DR4's own solutions is two fitting methods on the same measurements; neither is the independent check a
ground velocity or another survey's light gives.

Scored against our own grades, a ranking that finds "not explained" stars may only be finding the stars hardest to measure: half the not
explained are the shallowest fades. The rankings are still to be tested on held-out stars matched in brightness, depth, visits and
precision, and on planted unusual behaviour; and they have so far been run only on stars our search had already chosen.
