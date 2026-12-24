# Review: Gaia's learnt representations and spectral anomaly tools (23 December 2026)

Scope: Gaia DR4 `vari_unsupervised` (Huijse et al., arXiv:2612.03624); S-Disco, the Gaia RVS metric-learning outlier portal (Eilat Bloch, Poznanski et al., arXiv:2508.00071); XP-TEAL I/II and the Gaia-HELIX catalogue (Carrasco et al. arXiv:2606.16520; Malhotra et al. arXiv:2606.21420). Labels: **[V]** verified, with the source; **[C]** claimed by a paper and not checked against data. I did not run `tools/gaia_unsupervised.py` or query `vari_unsupervised`. I only read the outputs this session had already written: `data/analysis/gaia_overlap/unsupervised/ours.csv` and `sample.csv`.

## 1. Gaia DR4 `vari_unsupervised` (Huijse et al.)

**Capability inventory** (from https://arxiv.org/html/2612.03624v1):
- The table holds 101,836,005 sources: 6,472,477 in VADE_BRIGHT (median G ≤ 15) and 95,363,528 in VADE_FAINT. [C]
- Columns: `latent_coordinates` (18), `latent_coordinates_error`, `visualization_coordinate1/2` with their errors, and `model_name`. [V] The tool reads all of these except the visualisation errors.
- Inactive dimensions: bright 1, 5, 14; faint 4, 12, 14, 17. [C] These agree with the tool's `DEAD`. [V]
- Two of the three entry conditions can lose short-fade stars: GVD probability > 0.5, and at least 40 FoV transits. [C] So a star can be missing simply because Gaia's variability classifier did not call it variable.

**Method: what the 18 numbers encode.** [C, Sect. 2-3, App. B]
- **Inputs.** Each source goes through four frozen per-product autoencoders, each giving a 16-dimensional code:
  1. the G light curve **phase-folded at 2/ν**, where ν is the `hybrid_frequency` in `vari_classifier_feature` (all epochs used at inference);
  2. a **Δm|Δt map**, the conditional distribution of magnitude change against time lag;
  3. the BP/RP mean spectra (pseudo-wavelength samples 5-54, scaled);
  4. the RVS spectrum, bright model only.

  To these codes it adds log σ_G, log ν and log A_ν.
- **Model.** A VaDE (a VAE with a Gaussian-mixture prior) maps all of this to 18 latent dimensions. The mixture has **K = 50** components, "an upper bound, not a prediction". β = 0.25 (bright) and 0.2 (faint). The 2D view is a parametric UMAP.
- **Mixture memberships and probabilities are not published.** The responsibilities (Eq. 4) are used internally. The paper's example ADQL queries use only the latent and visualisation coordinates, and no membership column is named. [C; I found no such column in the paper or in the CSVs we read]
- **What folding does to a star with one or two dips** (my inference from the method, not a claim in the paper):
  - ν for such a star is set by noise, window or scan harmonics. Folding at 2/ν scatters one or two low points to arbitrary phases among ~100+ normal ones, so the folded-curve code sees "constant plus a couple of outliers".
  - The Δm|Δt map puts the dip's few pairs in the outer rows at a handful of lags. That is a small share of the probability mass.
  - σ_G and A_ν rise only modestly.
  - **Expected result:** a short-fade star sits among low-amplitude and near-constant variables of similar colour (from BP/RP and RVS). Its spectrum decides its place more than its dip does.
  - So a short-fade star that is *not* alone is no evidence that it is ordinary, and "alone" mostly measures spectral and amplitude oddity.
  - The paper's own list of poorly separated classes points the same way: heartbeat stars are recovered at 2% (faint), RS CVn at 20% / 5%, and blazars mostly merge into AGN. It does not discuss transients or dippers at all, and microlensing appears only as 419 faint sources.
- **Folding artefacts.** Folding frequencies of 11.5-12.5 d⁻¹ are often not truly periodic. Spin harmonics at 12 and 16 d⁻¹ are suppressed. [C]

**Scan-angle filter.** [C, Sect. 4.1, App. C]
- Built from `gaiadr4.spurious_signal`, `phot_g_scanangle_sig24` and `astro_scanangle_sig35`, with nulls counted as 1:
  - bright (G < 15): flagged if sig24 > 7.984, or if 5.469 < sig24 ≤ 7.984 and sig35 > 3.715;
  - faint: flagged if sig24 > 7.206.
- It flags 18.17% of bright and **44.96%** of faint sources. All of them **remain in `vari_unsupervised` with no flag column**; the user must apply the cuts.
- Which kinds of star it flags:
  - at most 2.2% of strongly periodic types (RR Lyr, Cep, δ Sct, EB);
  - **33-88% of LPVs, solar-like variables and YSOs**;
  - 44% of "constant" sources and 62% of faint galaxies;
  - at least a quarter of flagged sources sit in regions dominated by genuine variables.
- **How to read it:** it flags "variability that may be produced by scanning", not a fault. For our fades, which are single events with no period, it should be read as a warning on that star, not as a discard. It is the same mechanism as ranked.json's "jumps between two levels with the angle of Gaia's scan" class.

**Uncertainties.** [C, App. E]
- `latent_coordinates_error` (σ_q) is the encoder's posterior width. In the paper's words it is "not obtained by propagating the measurement errors" and "does not indicate how well an individual source is reconstructed".
- In Monte Carlo tests with re-noised data, the latent mean moved by more than σ_q in at least one active dimension for 38% of bright and **85% of faint** sources.
- Visualisation positions with errors above 13.31 (bright) or 7.51 (faint) "should be treated as unreliable". The 2D view keeps neighbourhoods, not distances.

**Validation.** [C]
- Rectangular cuts in the 2D view recover classes at purity 0.58 (BCEP) to 0.92 (DSCT|SXPHE).
- Test-set leakage: nearly all test sources were also used in training, so the scores measure how well the space separates classes, not how well it generalises.
- Novelty: "sparsely populated regions" and sources "far from any labelled neighbour" are offered only as a "natural starting point". **No outlier method is validated.**

**What we already do / miss.**
- We already compute an isolation score from the kNN distance, which is the paper's suggested starting point. [V, tools/gaia_unsupervised.py]
- We miss:
  - the scan-angle cut;
  - the faint-σ_q caveat;
  - visualisation-error flags;
  - excluding a star from its own neighbour list;
  - a comparison against labelled neighbours (`vari_classifier_result`).

**Licence.** Gaia data under ESA terms (CC BY-SA 3.0 IGO). No code was released.

## 2. S-Disco: Gaia RVS metric learning and outliers (Eilat Bloch et al.)

**Method.** [V, LaTeX source https://arxiv.org/src/2508.00071, Sect. 2-3]
- Data: 312,295 of DR3's 997,162 RVS spectra, kept where `rvs_spec_sig_to_noise` or `rv_expected_sig_to_noise` > 50, using 2,100 bins over 847.5-868.5 nm.
- Metric: an unsupervised random forest (sklearn) trained to tell real spectra from "fake" ones, made by drawing each bin independently from its marginal distribution. It uses 500 trees, `min_samples_split = 30` and max_features = √2100 ≈ 45, fitted on 50,000 objects.
- Distance between two spectra is the fraction of trees in which they land in different leaves.
- **Weirdness score** = mean distance to *all* other objects. This is a deliberately *global* score. The authors name LOF and local scores as alternatives they did not include.
- UMAP is used for the view only.

**Validation and warnings.** [V, same source]
- Most of the top-20 weirdest are known oddities: Miras, S stars, cool carbon stars.
- Low-S/N spectra dominated the outlier lists until the S/N > 50 cut.
- Groups it found are partly instrumental:
  - red dwarfs split in two because Gaia continuum-normalises RVS spectra only when the template T_eff > 3500 K;
  - a spike of identical weirdness near 0.76 comes from a group of near-identical stars.
- UMAP loses information in sparse regions, so globally weird objects can sit inside dense map regions.
- The secondary main sequence (unresolved binaries) is *not* separated.

**Public data and code.** [V]
- Zenodo 10.5281/zenodo.16043466, CC BY 4.0: `EXPLORE_SDisco_Gaia_Results.npz` (60 MB) holds `weirdness_score`, UMAP x/y, T_eff, S/N, etc. for 313,320 objects.
- Code: https://github.com/explore-platform/s-disco (Apache-2.0).
- Portal: http://sdisco.tau.ac.il/sdisco/sda, a Bokeh/Panel app with lasso selection and no ID search API.
- **Defect:** the npz stores `source_ids` as float64, so 19-digit IDs lose precision. In this file the gaps between sorted IDs are at least 128, and I matched within ±2048, confirmed through the exact `EXPLORE_SDisco_Gaia_ID.csv`.

**Overlap / miss.** We have no spectral outlier measure. The score covers only stars with G_RVS ≲ 12 and S/N > 50, and DR3 only. DR4 RVS (more epochs, per-transit spectra) is not yet in it.

## 3. XP-TEAL and Gaia-HELIX (Carrasco et al.; Malhotra et al.)

**Method.** [C, https://arxiv.org/html/2606.16520v1, https://arxiv.org/html/2606.21420v2]
- Works on DR3 XP Hermite coefficients. Derivatives are taken by matrix multiplication and extrema found as eigenvalues of a companion matrix (Weiler et al. 2023).
- EWs use the narrow-line approximation: the LSF is added or subtracted until the spectrum is locally smooth. Sign convention: + is emission. Lines: Hα, Hβ, Hγ, plus user wavelengths.
- HELIX ran on all ~219 M XP spectra (11,400 CPU h) and kept EW/σ ≥ 2, giving 556,100 candidates.
- **~95% of those are M stars whose TiO bands mimic Hα emission.**
- A neural network (256/128/64) on 30 XP coefficients plus colour and derivative features, together with manual labels in 89 classes, removes them. That leaves **28,394 bona fide emitters**, of which 26,287 are "Be?".
- Validation:
  - ~95% of BeSS Be stars with S/N ≥ 2 are recovered;
  - 19 of 23 bright candidates showed Hα emission in Montsec follow-up, a ≲10% contamination limit at G ≲ 10;
  - all 10 faint Be? were confirmed with GTC and CAHA.
- Known confusions: Be with CVs or white dwarfs, QSOs inside "Be?", and WR contamination.
- In paper I, 1,511 of 3,602 known emitters received zero EW in at least one line, so a non-detection is weak evidence.

**Code / data / licence.** [V]
- `xpy-teal` 1.1.5 on PyPI (https://github.com/malhotrasagar15/xpy_teal, **GPL-3.0**). Dependencies: astroquery, numpy, pandas, pyarrow, scipy, joblib, and an unnecessary ipykernel.
- It installed cleanly in the scratch venv. Its output covers the narrow-line approximation only.
- HELIX is on VizieR **J/A+A/714/A90/ghelix**, 556,100 rows, with Haem, manSPlabel, EWHa, PHa, DHa, HaOrder and the ESP-ELS columns. The CfA mirror answered; Strasbourg did not. Google Drive also lists csv, fits and parquet copies plus a README; I did not need them.
- Note: `ratio_1`/`ratio_2` (from the paper) are not in the VizieR column list.

**Overlap / miss.** We have nothing on emission lines. HELIX is a ready-made "is this a Be/YSO/CV-type emitter?" check for any fade star. Be stars and Herbig Ae/Be stars are known faders (disc and dust events), so it bears directly on "not explained".

## 4. Benchmarks

**B1: Gaia-HELIX cross-match** [V]
- Source: VizieR J/A+A/714/A90/ghelix, 556,100 rows read in full. Match by DR3 source_id against the 529 keys of `confidence.json` plus 458026719880692096.
- Caveat: our IDs are DR4 ones, which in rare cases differ from DR3.
- 3 matches, **all graded "not explained", all Haem = 1, manSPlabel "Be?"**:

| source_id | our level | EWHa (nm) | PHa | HaOrder | G | ESP-HS type |
|---|---|---|---|---|---|---|
| 2006817804011377280 | not explained | +0.52 | 0.977 | 2 | 11.75 | B |
| 2015663168892179200 | not explained | +0.69 | 1.000 | 2 | 11.73 | F |
| 518227150465461760 | not explained | +1.89 | 1.000 | 0 | 11.94 | B |

- Reading:
  - 518227150465461760 has a clear Hα emission feature, seen directly in the spectrum (order 0), and a B-type ESP-HS class.
  - The other two are weaker; their features were found in the second derivative.
  - 2015663168892179200 is ESP-HS type F, an odd fit for a Be star, and its SIMBAD status is still "unknown" (docs/next-work.md, line 470).
  - The finding: 3 of the 150 "not explained" stars are consistent with being Be-like emission-line stars. Be stars fade through changes in their decretion disc, so these three have a named candidate explanation to test (light curve against Be-star fading behaviour). It is not a classification.
- **NGC 957 167 (458026719880692096) is not in HELIX.** Either it shows no Hα emission-like feature at ≥ 2σ, or it was not processed. The catalogue holds only candidates, so absence means "no ≥ 2σ feature", not a measured EW. See B3.
- None of the 379 stars with other grades matches (repeating, orbit, eclipses in TESS, possible, one survey and the rest).

**B2: S-Disco RVS weirdness** [V]
- Source: Zenodo npz, matched as above. 9 of ours are in the S/N > 50 RVS set.
- All are ordinary: the share of the 313,320 that is weirder runs from 0.29 to 0.73. Median weirdness is 0.768, the 99th percentile 0.842 and the maximum 0.999.

| source_id | our level | weirdness | share weirder | G_RVS | RVS S/N | T_eff |
|---|---|---|---|---|---|---|
| 2058411665595053568 | not explained | 0.763 | 0.58 | 9.93 | 88 | 11,180 |
| 4309697560660154624 | not explained | 0.770 | 0.47 | 8.91 | 87 | 10,158 |
| 3200646054598423808 | one survey | 0.765 | 0.55 | 9.73 | 101 | – |
| 2173692126865661056 | orbit | 0.751 | 0.73 | 8.52 | 184 | 10,897 |
| 508097865238435712 | orbit | 0.756 | 0.68 | 9.89 | 117 | – |
| 2199037656594152064 | eclipses in TESS | 0.783 | 0.29 | 10.56 | 58 | 10,589 |
| 3448639115539206528 | eclipses in TESS | 0.778 | 0.35 | 9.79 | 70 | 10,428 |
| 1975985092784350080 | repeating | 0.775 | 0.40 | 10.01 | 81 | 10,153 |
| 3331991755152074112 | repeating | 0.764 | 0.57 | 9.64 | 64 | 9,877 |

- The table covers only those of our stars that passed S-Disco's S/N > 50 cut. Other G < 12.5 stars of ours with fainter or noisier RVS spectra have no score; listing them would need their G magnitudes, which I did not query.
- Eight of the nine are hot (~10,000 K, BP-RP ≤ 0.6) and sit in the hot-star UMAP group (x ≈ 12-14, y ≈ 20-22). None is spectrally odd in RVS by this metric.
- Within its S/N > 50 limit, this says the brightest fade stars' RVS spectra are those of ordinary hot stars. A spectrum ranked ordinary does not exclude a circumstellar or companion cause.

**B3: XP-TEAL on NGC 957 167, with the three HELIX matches as a check** [V]
- What was run: `xpy-teal` 1.1.5 in the scratch venv. It downloaded DR3 XP coefficients through ESA datalink; ESA TAP has no `xp_continuous_mean_spectrum` table, and Potsdam's TAP was down. The run took under a minute.
- It **reproduces HELIX exactly** for the three matches:
  - 2006817804011377280: Hα +0.518 ± 0.233 nm;
  - 2015663168892179200: +0.688 ± 0.183 nm;
  - 518227150465461760: +1.886 ± 0.070 nm.

  The p values and orders also match the VizieR rows.
- On this evidence, 2006817804011377280's emission is only about 2.2σ, and 518227150465461760's is about 27σ.
- **NGC 957 167 (458026719880692096): Hα EW = −0.38 ± 0.11 nm, i.e. absorption at about 3.3σ.** It was found in the second derivative (order 2, D = 0.84, p = 0.995). So DR3's mean XP spectrum shows no Hα emission. That fits its absence from HELIX and argues against an emission-line (Be, YSO, CV) explanation for its fading, as of DR3's 34-month mean. A transient or variable emission phase averaged into a mean spectrum would not show.
- Raw output: <work>\review-spectra\teal_out\XPy_TEAL_Results\eqw.csv

**B4: our existing unsupervised placement** (read only, from the CSVs already written) [V]
- `ours.csv` has 590 rows: 543 VADE_BRIGHT and 47 VADE_FAINT. The sample has 52,425 bright and 724,145 faint sources.
- **10 of our stars are also in `sample.csv`.**
- σ_q for our stars is 0.07-0.32 in raw latent units. The sample's per-dimension spread is 0.35-1.8.
- std/MAD is 1.6-2.2 on several dimensions (bright dims 1 and 12, faint dim 12), so those tails are heavy.

## 5. Ranked recommendations

1. **Fix the self-match in `chart()`.** [V bug] `dist = tree.query(mz, K)` does not exclude the star itself. For the 10 of ours that also sit in the sample, the first neighbour is the star at distance 0, so "alone" is biased low by about 1/K or more.
   - Fix: query K+1 and drop any neighbour whose `source_id` equals the star's. Or remove ours from `ref` before building the tree; then the sample's leave-one-out and ours are measured the same way.
2. **Apply the scan-angle filter, as a flag, not a cut.**
   - Fetch `phot_g_scanangle_sig24` and `astro_scanangle_sig35` from `gaiadr4.spurious_signal` for the sample and for ours. One small join per pixel page; nulls count as 1.
   - Flag with the paper's thresholds: G < 15: sig24 > 7.984, or (5.469 < sig24 ≤ 7.984 and sig35 > 3.715); G ≥ 15: sig24 > 7.206.
   - Report "alone" both with and without flagged sample members.
   - Do not write flagged stars into `sample_alone.csv` as new stars without the flag. In the faint model 45% of the table is flagged, so the raw "most alone" list there will be rich in artefacts.
3. **Reword or replace "place uncertain by".** σ_q is the latent space's resolution at that point, not the star's measurement error; the faint model's scatter exceeds it 85% of the time. Comparing it to the gaps around a star overstates how certain the place is.
   - Either label it so in the docstring and output ("model resolution, not data noise"), or drop the claim for VADE_FAINT.
   - A Mahalanobis kNN (distances in units of σ_q) is a cheap sensitivity check.
4. **Say what "alone" can and cannot see.** Put it in the docstring and in any status line. Inputs are folded at 2/hybrid_frequency, so one or two dips barely move a star. "Alone" mostly measures spectral and amplitude oddity, so a short-fade star that is not alone has not been shown ordinary.
   - A better test of the tool on dippers: where do the 81 ZTF dippers land, compared with colour- and magnitude-matched random members of the sample? The tool already loads them.
5. **Record why stars are absent.** Entry needs GVD probability > 0.5 and ≥ 40 transits; absence is not a property of the star. Write the missing ones and their reason (`vari_summary` membership, number of transits) beside the map.
6. **Add labelled context.** Join `vari_classifier_result` (best class and score) for each star's K nearest. "Alone, and its nearest are YSOs or LPVs" reads very differently from "alone, and its nearest are constants". This is the paper's "far from any labelled neighbour".
7. **Don't use the 2D view for distances.** Fetch `visualization_coordinate*_error` and mark any view position with error above 13.31 (bright) or 7.51 (faint) as unreliable.
8. **Scaling check.** The median/MAD standardisation is reasonable: std/MAD is about 1 on most dimensions. Still, re-run once on the raw active coordinates, which is the space the VaDE prior was fitted in. Report how many of the top-200 "alone" survive both; keep only the robust ones.
9. **Act on HELIX now.** Record the three "Be?" matches against their confidence entries as a candidate explanation (Be-disc fading) to test, and add HELIX as a catalogue in the known-kind checks (VizieR J/A+A/714/A90, by DR3 source_id). Cheap and permanent. Licence: CDS terms; cite Malhotra et al. 2026.
10. **Use XP-TEAL per star, not at scale.** Run it on new "not explained" stars for an Hα/Hβ EW with error. It is GPL-3.0: call it as a separate tool in its own venv and do not vendor its code into this repository. The method is valid only for DR3 XP until DR4 XP coefficients are supported.
11. **S-Disco: no further action** beyond a note. Its coverage (G_RVS ≲ 12, S/N > 50, DR3) catches only 9 of ours, all ordinary. Revisit when a DR4 RVS version appears. The npz's float64 IDs must be matched with a tolerance and checked against the ID csv.
