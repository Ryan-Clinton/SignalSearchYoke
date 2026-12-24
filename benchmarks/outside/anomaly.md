# Anomaly-detection and light-curve feature software: capability review for SignalSearchYoke

23 December 2026. Tags: **[V]** means I saw it in the code, docs or data (path or URL given). **[C]** means a claim I did not verify. Nothing in the repo was edited.
Environment: venv `...\scratchpad\work\review-anomaly` (Python 3.12, light-curve 0.14.0, coniferest 0.2.5, onnxruntime, huggingface_hub, all from PyPI). Repos were shallow-cloned to `...\scratchpad\work\repos`. Scripts are in `...\scratchpad\work\src` and outputs in `...\scratchpad\work\bench-out`.

## What SignalSearchYoke does now (the baseline)

- **[V]** The selection is a set of hand-made, fixed rules (`docs/gaia-fades.md`, `tools/gaia_fades.py` `fading()`: score >= 10, depth >= 0.05 mag, single image, not in VSX, no Gaia class). After that comes a long chain of explanation tests: periods, TESS, ASAS-SN, orbits, bands, flags, neighbours and plates. These are graded in `fades/confidence.json`: 529 stars, of which 150 are "not explained", 257 "repeating", 40 "eclipses in TESS", 25 "orbit" and so on.
- **[V]** No model learns from data. Nothing ranks by multi-feature density, and nothing feeds past grades back into the ranking. S20 (`vari_unsupervised`) is the only "learned map" row, and it is still proposed.

## 1. light-curve (light-curve-python 0.14.0, Rust core)

**Capability inventory [V]** (`dir(light_curve)` in the venv; `repos/light-curve-python/docs/`):
- **Spread and amplitude**: Amplitude (half peak-to-peak), PercentAmplitude, InterPercentileRange(q), MedianAbsoluteDeviation, StandardDeviation, BiweightScale, QnScale, Roms (robust median scatter), MeanVariance.
- **Shape of the distribution**: Skew, Kurtosis, AndersonDarlingNormal, BeyondNStd(n) (fraction outside n sigma), MagnitudePercentageRatio(q1,q2), MedianBufferRangePercentage(q), PercentDifferenceMagnitudePercentile(q), OtsuSplit (two-level split: mean difference, the std of each level, and the lower-level fraction).
- **Variability against errors**: ReducedChi2, Chi2Pvar, ExcessVariance, StetsonK, Eta (von Neumann), EtaE (Eta for uneven sampling), WeightedMean, Mean, Median.
- **Time structure**: Cusum, LinearTrend and LinearFit (slope, its sigma and the residual noise), MaximumSlope, LaflerKinmanStringLength, Duration, Maximum/MinimumTimeInterval, TimeMean, TimeStandardDeviation, ObservationCount.
- **Periodicity**: Periodogram (Lomb-Scargle, N peaks with period and S/N, and any features run on the periodogram itself), Bins (re-binning wrapper).
- **Transient fits** (the `full` extra; iminuit/scipy): BazinFit, VillarFit, LinexpFit, RainbowFit (multiband blackbody), ParabolaFit.
- **Multiband colour features**: ColorOfMaximum, ColorOfMedian, ColorOfMinimum, ColorSpread.
- **Other**: DmDt (2-D dm-dt histograms as images), Bootstrap, and `Extractor` for many features in one pass, with `.many(..., n_jobs)`.
- **New in 0.14, verified (`light_curve/embed/__init__.py`)**: pretrained ONNX embedding models: Astromer1, Astromer1ZTF, Astromer2, ATAT, ATCAT, AstraCLR, Chronos2/ChronosBolt and Moment1, with windowing reductions. The claim "Astromer 2 integrated into light-curve" is therefore **true [V]** (`embed/astromer.py`: `Astromer2`, hf repo `light-curve/astromer2`, MIT model licence, "pretrained on 1.5 million MACHO light curves", ref Donoso-Oliva et al. 2026 A&A 707 A170).

**Assumptions [V]:** a single-band series with t sorted (we use `sorted=True`, `check=False`) and sigma per point. There is no awareness of gaps or scanning law. The Periodogram is plain Lomb-Scargle, so Gaia's 63-day scan aliases are not handled.

**Validation:** the package has unit tests against reference implementations (feets/numpy) and benchmarks (`tests/test_w_bench.py`, per `docs/contributing.md`) **[V]**. The scientific validation is in the SNAD ZTF anomaly papers **[C]**.

**Overlap and gaps:** we compute depth and the scatter-relative "fading score" ourselves, so our hand features are about 3 of these 40-odd. We have no Eta/StetsonK/Otsu/Cusum/Skew vector per star, and so no way to place a star among its peers in many dimensions.

**Runtime [V]:** 44 features (with a 2-peak periodogram) for 892 Gaia curves took **0.09 s** on 4 threads. Reading the parquets took 25 s. Memory is negligible.

**Licence [V]:** the light-curve-python wrapper is **GPL-3.0-or-later** (`LICENSE`, and the dist-info SBOM). The classifier string says MIT, but that string is stale. Using it as an installed dependency from our public repo is fine. Vendoring its code would make our code GPL.

**Reuse route:** use it as a library dependency in `requirements-stellar.txt`.

## 2. coniferest (SNAD, 0.2.5, Rust, MIT [V])

**Detectors [V]** (`coniferest/isoforest.py`, `aadforest.py`, `pineforest.py`):
- **IsolationForest**: a Rust, multi-threaded reimplementation of the scikit-learn forest. Its score is lower for more anomalous stars. Labels are ignored (`fit_known` = `fit`).
- **AADForest** (Das et al. "Active Anomaly Discovery"): leaf weights are re-solved after each label as a convex QP (clarabel). The loss is C_a/|A| sum ReLU(s - q_tau) over anomalies plus C_n/|N| sum ReLU(q_tau - s) over nominals, plus prior_influence * ||w - w_prior||^2 (docstring, lines 180-220). Parameters are `budget` ("auto", an int top-k, or a quantile; this sets q_tau), `C_a`, `C_n`, `prior_influence` (a float or a callable on the label counts) and `initial_weights` (uniform/zero/random). **How labels change rankings:** the trees stay fixed, and leaves visited by labelled anomalies get more weight while leaves visited by nominals get less. Stars that share leaves with a labelled star move in the same direction.
- **PineForest** (SNAD's own): grows `n_trees + n_spare_trees` trees and keeps the `n_trees` whose weighted leaf depths best isolate known anomalies and worst isolate known nominals (`filter_trees`: weights are the labels, nominals times `weight_ratio`). **How labels change rankings:** it chooses *which random partitions* count rather than re-weighting leaves. `regenerate_trees=False` mixes old and new trees.
- **Extras [V]:** `feature_importance`/`feature_signature` per sample, `apply`/`decision_path`, a leaf co-occurrence `distance()` between stars, ONNX export (`coniferest/onnx`), and a `Session`/`OracleSession` loop with callbacks (`session/callback.py`: TerminateAfter, TerminateAfterNAnomalies, PickleSession and SaveToOnnx; prompt- and viewer-based labelling).

**Validation:** Kornilov, Korolev, Malanchev et al. 2025, Astronomy & Computing 100960 (README) **[V citation]**. Its results on ZTF M31 and PLAsTiCC, where active learning beats static IF, are **[C]**. The bundled datasets are `datasets/ztf_m31.py` and `plasticc_gp.py` **[V]**.

**Limitations (some verified here, the rest general):**
- (a) Every label teaches the forest to down-rank that star's *neighbourhood*. A new phenomenon that sits next to a labelled "ordinary" star is suppressed. This is the "learning to ignore the new" risk, and with only about 30 labels PineForest can drop trees that isolate a rare, unlabelled mode.
- (b) Isolation finds *sparse* stars, and sparse is not the same as *interesting*. In our run, artefacts were over-represented (below).
- (c) The rankings are only as physical as the features. Here they rank mostly by "how big the variability is".

**Runtime [V]:** IF with 1000 trees x 5 seeds on 892 x 47 took 0.35 s. PineForest (300 + 1200 spare) took about 0.07 s per refit. AADForest took about 0.3 s per QP refit.

**Reuse route:** use it as a library, with MIT licence and few dependencies (numpy, scipy, onnx, clarabel, click).

## 3. Astromer 2 (through light-curve.embed)

- **[V]** It is installed and running (ONNX, 16 MB, CPU). It took **164 s for 892 curves** on CPU. It outputs a 256-d mean-pooled embedding over 200-point windows and normalises the mean per window.
- **Assumptions [V]:** it is pretrained on MACHO R-band (2-D cadence, with a different noise regime from Gaia). It has no error input, and Gaia's ~100-200 sparse points fit inside one window.
- **Result (below):** on our grades it is weak (AUC 0.56 unsupervised, 0.60 supervised). This is **not** a recommended adoption for Gaia's sparse epochs **[V, on our data]**.

## 4. Astronomaly (Lochner & Bassett 2021; BSD-3 [V])

- **[V]** It is not on PyPI (`pip download astronomaly` reports that no distribution was found). It installs from GitHub, and the last commit there was **13 Dec 2024** (it looks dormant).
- **[V]** Its README says light-curve analysis "is still being worked into Astronomaly and will be supported in future". The code has `light_curve_reader.py`, `feets_features.py` and `power_spectrum.py`, but its working examples are images (Galaxy Zoo, GOODS). The one light-curve example is CRTS.
- **Methods [V]:** it uses `isolation_forest.py` and `lof.py`. `human_loop_learning.NeighbourScore` (RF or GP regression of the user's 0-5 scores) combines the two scores as `anomaly * tanh(exp(d/mean d * alpha) - 1 + arctanh(f_u))`. In plain terms, a star near labelled ones takes the predicted user score, and a far one keeps its raw anomaly score. **This is an explicit guard against "learning to ignore the new"**, and coniferest lacks it. `protege.py` is a GP with expected-improvement acquisition (Lochner & Rudnick 2024).
- It also has a web front end for labelling, and t-SNE/UMAP views.
- **Reuse route:** do not install it. Copy the *idea* of the NeighbourScore formula (about 10 lines) into our ranking. BSD-3 permits this with attribution.

## Benchmarks run and results

Commands (in the venv, from the scratchpad):
`python -I src\bench.py <repo>/ bench-out`, then `src\post.py` and `src\astromer.py`. Total compute was about 5 minutes.

**Data [V]:** 892 curves in `fades/curves/*.parquet` (all with at least 20 points). G mag, with sigma = 1.0857 / g_flux_over_error. 529 are graded in `confidence.json`. The features are the 44 listed above, plus 3 from BP/RP (2-98% range each, and the BP-RP correlation). NaNs were filled with the median. The forests were fitted on all 892 stars and evaluated on the 529 graded ones. "Ordinary" means repeating, eclipses in TESS (all three kinds), orbit, or companion (329 stars). "NE" means not explained (150, so the base rate in the graded set is 28.4%).

**Unsupervised (AUC of NE vs repeating; NE share of the top 20 and top 50 graded):**

| Method | AUC NE vs rep | AUC NE vs ordinary | top 20 | top 50 |
|---|---|---|---|---|
| coniferest IsolationForest, light-curve features | 0.612 | 0.580 | 70% | 58% |
| single feature: smallest amplitude first | 0.677 | 0.685 | 90% | 70% |
| single feature: StetsonK, high first | **0.800** | 0.805 | 80% | 80% |
| single feature: BeyondNStd(2), high first | 0.611 | 0.619 | 60% | 54% |
| Astromer2 + IF | 0.557 | – | 35% | 40% |
| Astromer2 kNN distance | 0.551 | – | 35% | 40% |

**The main finding [V]:** "not explained" is strongly tied to *small amplitude*. The 73 NE are in the lowest amplitude quartile (0.026-0.037 mag), against 43 repeating there. The NE stars also have a high StetsonK, which means a fade carried by one or two points rather than an eclipse-like outlier tail. Within amplitude quartiles, the IF AUC is 0.55, 0.75, 0.84 and 0.71 (pooled within-quartile 0.67). So the forest adds information beyond amplitude in the middle quartiles. Supervised 5-fold logistic regression predicts the grade from the light-curve features with AUC **0.833 ± 0.045** (Astromer2 0.596; amplitude alone 0.673). In practice, our grades are largely predictable from simple light-curve shape. Many "not explained" stars may be the ones too shallow for the period searches to explain, rather than the physically odd ones. This should be weighed before S1's 150 are treated as one population.

**Artefacts [V]:** "likely artefact" (`bands.json`) makes up 2.8% of all graded stars but **12%** of the IF top 50. Isolation picks up photometric faults.

**Active learning, simulated [V]:** the oracle is our grades. Each step shows the top unrevealed graded star, and its grade is revealed (NE = anomaly, ordinary = regular, other = unknown). The forest is refitted each time, and the figures are means of 3 seeds.

| NE found after n shown | 10 | 20 | 40 | 60 |
|---|---|---|---|---|
| random | 2.8 | 5.7 | 11.3 | 17.0 |
| static IF | 7 | 14 | 23 | 33 |
| AADForest (prior_influence 1) | 7.0 | 15.0 | 24.0 | 33.0 |
| **PineForest** (300 + 1200 spare) | **8.7** | **16.3** | **26.0** | **38.0** |

With 40 random stars labelled, the AUC on the held-out stars (NE vs repeating) was IF 0.611, **PineForest 0.676**, AADForest 0.620. The top-50 overlap between methods is high: IF and Pine 47, IF and AAD 46, Pine and AAD 44. The labels nudge the ranking but do not reorder it.

**Top of the IF ranking (graded), 14 of 20 not explained [V]:**
1826842250349382784, 2015663168892179200, 2006817804011377280, 2162001328962986112, 3320506119245458048, 2163591978703794048, 2058411665595053568, 1459096705094687872, 459250755502630784, 2068318948239115008, 458026719880692096, 4296875708898106880, 518227150465461760, 393998657408358144.

**Ranked high by all three forests but graded ordinary [V]** (S17 candidates: an explained star with an unusual curve):

| Star | Grade | Note |
|---|---|---|
| 1479894551649504000 | orbit, P 82.3 d | amplitude **1.47 mag**, all bands alike |
| 3359395050948670976 | repeating, P 12.44 d by "one fade" | bands inconclusive; Astromer2's no. 1 too |
| 1957291299160501760 | repeating, P 13.72 d | |
| 2166919410125451392 | eclipses in TESS | |
| 3124209861665203968 | eclipses in TESS | |
| 414621028772234240 | one survey | |

The IF feature importance for its top 20 [V] is dominated by scatter size: linear_trend_noise, excess_variance, std, amplitude.

**Ungraded stars (the 363 of 892 not among the 529), top by IF [V]:** 916056536430585216, 671856859327738240, 846753150300401920, 2198313422025533312, 1949990022254695296.

**Astromer2:** the top-50 overlap with the feature-IF list is only 18/50. Its top 10 mixes in repeating stars: 3166737042981993856, 3326350672087620608 and 140978594936291456 (orbit).

## What SignalSearchYoke should adopt (ranked)

1. **light-curve features as a per-star record (S17, S19).** Compute the 44-feature vector (Extractor as above, with sigma from g_flux_over_error) for all 892, and later for the 2.5 M judged stars (about 0.1 ms per star). Store it beside `confidence.json`.
   - Immediate use: a **check of the grades for amplitude bias**. Report S1's NE count by amplitude quartile, and treat StetsonK/OtsuSplit as a "shape class" when reading the 150.
   - Cost: 1 dependency (GPL wrapper, used as a library).
2. **PineForest as a triage order for review (S1, S17), not as a selector.** Fit on the feature vectors and feed back the grades already made (NE = anomaly, ordinary = regular). In simulation it found 38 NE in 60 looks, against 33 for static IF and 17 at random.
   - Run it with a fixed protocol and a planted-anomaly control from S19: insert synthetic Tabby-like dips into ordinary curves, and check that they are *not* pushed down after labelling.
   - This directly tests the "learning to ignore the new" risk.
3. **A distance guard after Astronomaly** (about 10 lines, BSD-3 idea). Let the learned score override the raw isolation score only near labelled stars: `score * tanh(exp(d/mean_d) - 1 + arctanh(f_u))`. Stars far from every graded one keep their raw rank. coniferest has no such guard; its leaf `distance()` can provide d.
4. **Artefact screen before any forest.** Since IF enriched "likely artefact" stars four-fold, run `gaia_fades_flags.py` and the bands verdict *first*. Alternatively, label the 15 known artefacts as "regular" so that Pine down-weights their region.
5. **An S17 queue from forest-high ordinary stars.** Put the six stars above (1479894551649504000 first) through S17's check for each behaviour separately.
6. **S18/S20 at scale.** Use IF (with coniferest's Rust speed) on light-curve features over Gaia's VSX-known eclipsing pairs, to find odd members of known kinds. This is cheaper than the full residual search, and it gives a learned-map comparison for `vari_unsupervised` in S20.
7. **Not now:**
   - Astromer2/other embeddings: they are weak on Gaia's sparse epochs (AUC 0.56). Revisit when a Gaia-trained model exists.
   - Astronomaly as a package: it is dormant, has no light-curve support yet, and is not on PyPI.
   - coniferest's Session GUI: our labels already exist as files.

## Caveats

- The "ground truth" here is our own grades, which come from period and survey tests. A high AUC partly means "the forest re-finds what our pipeline could not explain because it was shallow", not that it found new physics.
- The benchmarks use only 892 stars from a pre-selected fade sample. None of the anomaly scores has yet been tested against planted events.
