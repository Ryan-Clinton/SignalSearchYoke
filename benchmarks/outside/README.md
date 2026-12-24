# The outside-tool reviews, kept as they were run (23 December 2026)

The evidence behind [docs/outside-tools.md](../../docs/outside-tools.md): for each group, the report as written (with each statement
marked verified or claimed) and the scripts that produced its numbers. They are kept as run, not maintained: paths to the working folder
are written `<work>`, and ruff does not check them. Versions are in each report (light-curve 0.14.0, coniferest 0.2.5, gaiamock's DR4
module as OpenOrbit v2.4, xpy-teal 1.1.5, lsdb and hats 0.12.0, nested-pandas 0.7.4). The data they read are public (Gaia DR3 and DR4,
OpenOrbit, GAMS, Gaia-HELIX at VizieR, the S-Disco ranks at Zenodo, data.lsdb.io) or this project's own records under data/.

| Group | Report | Scripts |
|---|---|---|
| Orbit refits: gaiamock, OpenOrbit, GAMS, pyGaiafits, ESA's BH3 notebook | [orbits.md](orbits.md) | [orbits/](orbits/) |
| Anomaly scores: light-curve, coniferest, Astromer 2, Astronomaly | [anomaly.md](anomaly.md) | [anomaly/](anomaly/) |
| Tzanidakis and others' dipper search, and the 81 followed through ours | [dippers.md](dippers.md) | [dippers/](dippers/) |
| Gaia's map of behaviour, the RVS outlier ranks, XP-TEAL and Gaia-HELIX | [spectra.md](spectra.md) | run in the shell; the report gives each command |
| LSDB, HATS, nested-pandas | [lsdb.md](lsdb.md) | [lsdb/](lsdb/) |
