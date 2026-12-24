# LSDB, HATS and nested-pandas: engineering review for SignalSearchYoke (23 Dec 2026)

Key: **[V]** verified here (URL, path or run named); **[C]** claimed by the project's docs, not tested here.

## Verdict first

- **Use it for whole-sky and dense-region work.** That is work our TAP and VizieR routes cannot do at all: VSX x Gaia DR4 variability statistics, random samples of the DR4 vari tables, and the DR4 NSS tables in bulk. The hosted copies are complete DR4 tables and need no archive queue.
- **Don't use it for our 529-star target lists.** Over HTTP, LSDB reads whole HEALPix partition files of 150-480 MB for each sparse star. On the measured rate, a 529-star Gaia cross-match would pull about 50-70 GB. A ZTF light-curve fetch for the same stars would pull about 250-360 GB. Our per-star calls are slow (IRSA takes 5-120 s a star) but they move kilobytes.
- **ZTF DR22 light curves through HATS match IRSA exactly**, epoch for epoch, but they stop at MJD 60489 (mid-2024). Our IRSA copies run to MJD 60969. That costs 16 months of baseline, which matters for fading stars.

## 1. What the packages provide

- **HATS** (hats 0.12.0, BSD-3-Clause) [V, pip metadata]. A catalogue is stored as a Parquet dataset split into adaptive HEALPix tiles (`dataset/Norder=k/Dir=d/Npix=n.parquet`), with these pieces beside it [V, data.lsdb.io/hats/gaia_dr3/]:
  - `partition_info.csv`;
  - `hats.properties` (row count, size estimate, default columns);
  - row-count skymaps;
  - "margin" catalogues (copies of rows within 5-10 arcsec, or 5 arcmin, of each tile edge, so cross-matches are complete across tile borders);
  - optional id indexes (`source_id`, `oid`, `ticid`) for lookup by id.

  Rows are sorted by a 64-bit `_healpix_29` column [V, footer read]. Any Parquet tool (pyarrow, DuckDB, Spark) can read the files directly [C, catalogue pages].
- **LSDB** (lsdb 0.12.0, BSD-3-Clause) [V] is the analysis layer on dask.
  - Opening a catalogue: `open_catalog(url, columns=..., search_filter=...)`.
  - Filters [V, `dir(lsdb)`]: `ConeSearch`, `BoxSearch`, `PolygonSearch`, `MOCSearch`, `PixelSearch`, `OrderSearch`, `IndexSearch`, plus `id_search`.
  - Turning our own data into a catalogue: `from_dataframe`.
  - Cross-matching [V signature]: `crossmatch(other, radius_arcsec, n_neighbors, how=inner|left|outer, min_radius_arcsec)`. The default algorithm is a KD-tree per aligned tile pair, using the margin cache [C, docs].
  - Also: `join` on keys, `map_partitions`, and writing results back out as HATS.
  - Everything is lazy until `.compute()`.
- **nested-pandas** (0.7.4, MIT) [V]. A light curve is stored as a *nested column*: one row per object, with a sub-table of epochs inside it. Operations are vectorised over every object (query on the inner columns, `reduce` with a per-object function, pack and unpack from flat tables) [C, docs].
  - The hosted Gaia DR4 epoch photometry uses this layout: `source_id, ra, dec, ref_epoch, lightcurve{g_obs_time, g_flux, ...}` [V, column listing].
  - So does the TESS light-curve catalogue [V, hats.properties].
  - ZTF DR22 instead uses plain list columns (`hmjd, mag, magerr, catflags` arrays), one row per objectid and filter [V].
- **Dependencies** [V, `importlib.metadata`]:
  - pandas >=3,<3.2, numpy >=2.3, pyarrow >=26 (Windows excludes 19 and 21), dask[complete], numba, astropy >=7, cdshealpix, mocpy, aiohttp, fsspec, universal-pathlib.
  - That matches our pinned ground environment (pandas 3.1.2, numpy 2.5.5, pyarrow 26.0.1; docs/environments/gaia-ground-windows.txt) [V].
  - A clean venv took about 3 minutes to install [V].
- **Windows caveat** [V, run]: `dask.distributed.Client` failed with "Nanny failed to start" when started at module level, because Windows starts workers with spawn. The threaded scheduler (`dask.config.set(scheduler="threads", num_workers=4)`) works. A distributed cluster needs an `if __name__ == "__main__"` guard.
- **Memory and disk**: work goes one partition at a time. Each partition is 100-500 MB on disk and more in memory, so 4 threads need about 4-8 GB of RAM [inferred from file sizes]. A local copy is the whole catalogue (sizes below). C: has 183 GB free [V, `df`].

## 2. Hosted catalogues (data.lsdb.io/hats/, listing read 23 Dec 2026) [V]

Sizes are `hats_estsize` from each catalogue's hats.properties (KiB, an uncompressed estimate). One Gaia DR4 partition file is 178.5 MB on disk; its share of the estimate is about 216 MB.

| Catalogue | Rows | Partitions | Est. size |
|---|---|---|---|
| gaia_dr4 (gaia_source, all 150+ columns, source_id index, 10" margin) | 2,000,033,276 | 2,406 | 496 GiB |
| gaia_dr4_all_source | 2,793,009,568 | | 1.15 TiB |
| gaia_dr4_epoch_photometry (nested G/BP/RP light curves, one row per source) | 2,751,275,248 | 11,316 | 5.7 TiB |
| gaia_dr4_vari_summary | 403,061,676 | 627 | 121 GiB |
| gaia_dr4_vari_classifier_result | 315,099,329 | | 34 GiB |
| gaia_dr4_xp_continuous_mean_spectrum | 1,824,229,813 | | 1.9 TiB |
| gaia_dr3 (+ 5' margin) | 1,811,709,771 | | 457 GiB |
| gaia_dr3_epoch_phot | 11,754,237 | | 43 GiB |
| ztf_dr22 (ztf_lc, light curves as arrays) | 4,916,380,933 | 10,839 | 7.2 TiB |
| alerce (ZTF alerts with 20 or more detections, to Sep 2023) | 1,825,339 | | 16 GiB |
| tess/tess_lightcurve (nested, by ticid) | 1,592,430 | | 1.5 TiB |
| tess/tic (TIC 8.2) | 1,727,987,580 | | 332 GiB |
| wise/allwise | 747,634,026 | 1,071 | 233 GiB |
| wise/neowise | 18,668,416,994 | | 3.3 TiB |
| two_mass | 470,992,970 | | 34 GiB |
| vsx (monthly snapshots; latest 2026-10) | 10,304,730 | 30 | 0.5 GiB |
| macho | 75,464,048 | | 0.5 TiB |

Other Gaia DR4 tables hosted, not sized here:
- the NSS tables: two_body_orbit, acceleration_astro, masses, multiple_orbits, non_linear_spectro, vim_fl, resolved_pair, multiplicity;
- the vari tables: agn, cepheid, compact_companion, eclipsing_binary, flaring_star, long_period_variable, microlensing, planetary_transit, rotation_modulation, rrlyrae, short_timescale, yso;
- ap_class, ap_xp, ap_rvs, rvs_mean_spectrum, qso and galaxy candidates, dr3_neighbourhood, optical_pair, sso tables.

**Not hosted:** gaia_dr4 **vari_unsupervised** (no "unsupervised" entry in the index) [V].

Also hosted: ztf_dr14/16/20, DES, DESI, Legacy Survey DR10.1, SkyMapper DR4, eROSITA, Euclid Q1, SDSS, Rubin DP1/DP2, Rubin alert archive and PPDB, TNS, and Roman commissioning catalogues.

**Other hosts** [V, vizcat.cds.unistra.fr/hats/]:
- **CDS on-the-fly HATS of VizieR tables**: 2MASS, AllWISE, TIC, Gaia DR2/EDR3/DR3 (+ epoch photometry, astrophysical parameters), SkyMapper DR1.1, SDSS, B/vsx/vsx and others. CDS says "all VizieR large catalogues can be added very quickly" on request.
  - It takes `columns` (up to 8) and `filters` (SQL-like WHERE) as URL parameters, so reads are cut down on the server. That could avoid the over-read below. Not tested [C].
  - It is labelled beta, with a warning against harvesting large catalogues without CDS consent.
- The HuggingFace Multimodal Universe collection and LineA host more [C].

## 3. Benchmarks (4 threads, PyPI venv, script and logs in scratchpad `review-lsdb/`)

| Test | Result |
|---|---|
| **Gaia DR4 cross-match, 10 stars**, LSDB, `MOCSearch` (10" cones), 1" radius | 11 partitions; 10/10 matched with the same source_id; **67.8 s, 1,701 MB received** [V, out/steps.jsonl] |
| Gaia DR4 cross-match, all 529 stars, no filter on the right catalogue | `from_dataframe` made 7 coarse partitions, which aligned with a large part of the sky. It ran 14 min, then failed with `ServerDisconnectedError` [V, out/bench.log]. Always pass a `MOCSearch` of your targets. |
| Pruned direct read with pyarrow, 10 stars: 5 columns, row groups chosen by `_healpix_29` statistics | 10/10 found; **10 of 96 row groups; 17.9 s, 335 MB** [V, out/direct_b.json] |
| Partitions the 529 stars touch [V, scripts/count.py] | Gaia DR4 318 (about 57 GB at 178 MB a file); ZTF DR22 496 (about 240 GB at 478 MB a file); DR4 epoch photometry 455 (about 170 GB); vari_summary 124 (about 25 GB); AllWISE 216; VSX 12 |
| **Our route: IRSA ZTF, one star at a time**, first 10 of the 529 | **589 s in total**; 2 of 10 timed out at 120 s; successes took 4-118 s [V, out/baseline.json] |
| **Our route: Gaia TAP**, one `IN (529 ids)` query | **HTTP 503 in 2.2 s** [V]. When TAP works, this is a seconds-long, kilobyte query. |
| **ZTF light curves via LSDB, 2 stars we hold** | 2 partitions; **195 s, 3,514 MB** (machine-wide counter, margins included) [V, out/direct_a.log] |
| ZTF agreement, star 1970571612927732224 | All 1,910 DR22 epochs match ours by time, with the same 4 oids; max magnitude difference 5.0e-8 (float rounding). We hold 2,185 rows: the extra 275 are after DR22's last epoch (MJD 60489.4 against our 60969.2) [V] |
| ZTF agreement, star 458026719880692096 | 590/590 matched with the same 2 oids; max difference 5.0e-8; ours has 100 more rows, ending MJD 60968.4 against 60388.2 [V] |

Throughput from data.lsdb.io was 18-25 MB/s. There was one `ServerDisconnectedError` and one `ClientConnectorError` (semaphore timeout) in about 30 minutes of use [V], so the host is not more reliable than ESA's TAP. Code needs retries.

LSDB's own reads took about 155 MB of each 178 MB Gaia file even with only 5 columns requested. Over HTTP, column projection barely helped. The hand-pruned pyarrow read was about 5x smaller and 3.8x faster.

Total downloads were roughly 6 GB measured. The failed 14-minute run was not metered; at 20 MB/s it could have pulled up to about 15 GB more.

## 4. Whole-sky jobs we could not do before

Rates below are the measured 20 MB/s; disk is the C: drive with 183 GB free.

- **VSX x Gaia DR4 vari_summary** (10.3M x 403M, all sky): **feasible.**
  - About 120 GB to read over HTTP is about 1.7 h; 30 VSX partitions; a 4-thread KD-tree match per tile.
  - It could be kept local (about 100 GB on disk).
  - Not possible today: a 10-million-row upload join to ESA TAP is far beyond the upload limits, and a 100-million-row join already timed out.
- **VSX x Gaia DR4 gaia_source**: about 430 GB at about 6 h. A local copy would not fit beside the rest on 183 GB free, but a streaming run (read, match, discard each tile) would. Feasible overnight.
- **Random sample of the DR4 vari tables** (the stand-in for vari_unsupervised, which is not hosted): **easy.**
  - A 1% sample is about 6 of vari_summary's 627 partitions, or a `random_index` filter on gaia_source. Roughly 1.2 GB and minutes.
  - vari_classifier_result in full is 34 GiB, about 30 min.
- **Gaia DR4 epoch photometry for a whole class** (say every VSX or vari_summary outlier): **not feasible locally** in general. It is 5.7 TiB, about 3.5 days at 20 MB/s.
  - It does work for a few dense fields: a cluster such as NGC 957 is 1-4 partitions, 0.4-1.5 GB, and gives every star's light curve at once.
  - Per region, it is far cheaper than per-star DataLink calls once there are more than about 50 stars in a tile.
- **ZTF DR22 for everything in a field**: about 480 MB a tile. Worth it for crowded fields, not for scattered stars, and limited by the 2024 cut-off.

## 5. Limitations

- **Over-reads for sparse targets.** Files are partition-sized, ZTF has one row group per file, and LSDB's HTTP reads ignore most column pruning [V].
- **Snapshots, not live archives.** ZTF stops at DR22, with MJD 60489 its last epoch [V]. VSX's latest snapshot is 2026-10 [V]. The Gaia DR4 copies were imported 2-11 Dec 2026 from ESA's bulk files [V, hats.properties dates]. They inherit any later ESA corrections only when re-imported.
- **Missing tables**: no DR4 vari_unsupervised. ASAS-SN and the full VizieR set are only partly covered (through CDS beta).
- **Positions**: DR4 epoch-table positions are at each source's reference epoch, J2017.5 for 98.4% and J2000-J2020 for the rest [V, catalogue page]. Cross-matching against ground catalogues needs proper motion handled for high-motion stars.
- **API churn**: hats and lsdb are at 0.12 and require each other's exact minor version (`hats<0.13`) [V]. Pin them.

## 6. Recommendation

1. **Adopt LSDB plus the hosted HATS catalogues for population-scale jobs**:
   - VSX, or any of our catalogues, against DR4 vari_summary and vari_classifier_result;
   - random-sample controls drawn from the DR4 vari and NSS tables, which also take load off TAP;
   - region jobs (clusters, the NGC 957 field), where one tile read returns every light curve.

   Put it in its own environment pinned to lsdb/hats 0.12.0 and nested-pandas 0.7.4. Use the threaded dask scheduler on Windows. Every target-driven open must carry a `MOCSearch`.
2. **Don't replace** the per-star IRSA ZTF fetch: it reaches 16 months further and costs MB, not GB. Don't replace the TAP `IN (...)` lookups for target lists either. For TAP outages, add the hosted `gaia_dr4` as a **fallback**, read with the pruned pyarrow pattern: about 33 MB and 1.8 s a star measured, so the 529 stars come to about 17 GB and 16 min.
3. **Test next**: CDS's `columns=`/`filters=` HATS URLs. If those filter on the server, the sparse-target case may become cheap for VizieR-hosted tables (Gaia DR3, VSX, AllWISE, TIC). Doing this is outside this budget.
4. **No adoption for nested-pandas on its own yet.** Our curves/*.parquet are already per-star files, so it gains us something only once we pull light curves by region from the hosted epoch photometry.
