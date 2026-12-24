# Tzanidakis et al. (2025) ZTF main-sequence dippers, checked against SignalSearchYoke's Gaia fade search

Reviewed 23 Dec 2026. The paper is arXiv:2508.03964v1 (5 Aug 2025, "accepted to ApJ"). I read the full HTML text, appendices A to C included: https://arxiv.org/html/2508.03964v1. I did not see the published ApJ version, so any changes made at proof stage are unchecked. The working files are in `<work>\review-dippers\` (scripts, `dr3.csv`, `dr4.csv`, `funnel_north.json`, `seen.json`, `epochs\`).

**Headline.** None of the 81 dippers is among our 529 fades, and almost all of that comes down to brightness. 79 of the 81 are fainter than our G 14 limit (median G 16.5). The two bright enough were both lost for reasons that tell us something. One dipped in 2021, after Gaia DR4's data end. The other, 2082534881979041280, was seen by Gaia itself: 3.5 to 4.2 mag fainter on six passes in 2018 (MJD 58155 to 58258), in G, BP and RP. Three of our gates dropped it independently. Among the fainter dippers, Gaia measured several clearly during their dips.

## 1. Their method, step by step, against ours

| Step | Theirs (verified from the paper unless marked) | Ours | Comment |
|---|---|---|---|
| Population | StarHorse 2022, dec > −30°, log g 4 to 5, Teff 4000 to 7220 K, fidelity > 0.9: 106 M stars. PS1 match within 1″: 70 M. Within 2σ of the PS1 stellar locus: **63 M FGK dwarfs** (§III.1). | DR4 stars with G 10.5 to 14 (14.3 in the south), all types, at least 20 G measurements (`gaia_north.py`, `gaia_everyone.MEASURED`). | The two populations barely overlap: theirs runs to about G 18.5, ours stops at 14. We keep giants; they keep dwarfs only. |
| Photometry | ZTF Zubercal DR16, Mar 2018 to Mar 2023, at least 50 detections in each filter. catflags = 0 for the search, IRSA PSF cuts (chi, sharp) only for the 81 (§II.1, §III.2, §IV). | Gaia DR4 summaries and epochs. For ZTF, `gaia_rare.ztf()` drops flagged points, smeared images (sharp/chi, `SMEARED`) and hazy nights. | Our ZTF cleaning already does what their PSF cuts do. |
| Deviation | δ_i = (m_i − R)/√(σ_i² + S²), with R and S the biweight location and scale (astropy) (eq. 1). | Max − median in G, BP and RP, divided by the star's MAD, the least of the three (`light_measures` "fades"). Bar ≥ 10 and ≥ 0.05 mag in G (`gaia_fades.SCORE, DEEP`). | Both are robust z-scores. Ours works from summaries, theirs point by point. |
| Peaks | scipy `find_peaks` on r-band δ > 3, at least 50 detections apart (about 100 to 150 d) (§III.2). | Fades found in the epochs and joined unless 30 d apart (`APART`). Confirmation needs a second faint pass within 1 d (`AGAIN`). | |
| Second band | A g-band dip within 2 d of the r peak, with a g/r z-score above **1σ** ("relatively low", chosen by trial and error). | All three Gaia bands must fade, on summary maxima. | Ours is stricter, and it has a flaw (see §2). |
| Score | S = [1/ln(N+1)^N] Σ (δ_i/2 · Φ_i · N_det,i / χ²_i), where Φ is the FWHM of a Gaussian fit, N_det the r points in the dip and χ² that of the Gaussian fit (eq. 2). The dip window ends where the light returns within 0.5σ. Narrow (FWHM < 1.5 d), shallow or "suspiciously perfect" fits are scored down, with no numbers given. | No score. Stars are ranked by longest confirmed fade, then confirmation, then depth (`gaia_fades.rank`). | The paper ranks by significance, length and point count. Shape enters only through the Gaussian χ², so asymmetric dips score lower. |
| Cuts | log10 S > 3, at least 3 detections in the dip, **skewness > 0.6**: 57,729 left (23,185 with one dip, 25,153 with two, 9,391 with three) (§III.6). | | |
| Systematic nights | Histogram of each star's deepest-dip time. Nights with about 10⁴ stars dipping at once are taken as bogus, and dips within 0.5 d of them removed (§III.4, Fig. 3). | Per star: neighbours within 0.5° faint within 0.02 d (`gaia_fades.neighbours`), plus VariEpochFlags (`gaia_fades_flags`), scan angle (`gaia_fades_scan`) and BP/RP window light (`gaia_fades_neighbours`). | Ours is finer per star. We have no sky-wide histogram of fade times. |
| Space plus time | Pairwise "distance" D, with radius r = c·t_dip and the sky angle between stars. Pairs closer than the closest pairwise distance in the distribution are removed. The threshold is stated vaguely. 57,729 → 21,607 (§III.6, footnote 7). | None. | Ours is per star, not a sky-wide clustering. |
| PSF test | 1,000 candidates drawn uniformly from the raw score distribution, re-scored with IRSA PSF-level photometry: **about 90% fall below the threshold**. The rest still needed visual inspection (§III.4). | | Used to estimate contamination, not applied as a cut to the sample. |
| Visual vetting | 21,607 inspected in the SNAD Viewer, ZTF g and r science images included: **81** kept. The text also says "Out of the 20,000 candidates", which is inconsistent. | Our grades (`gaia_fades_confidence`, controls) are scripted, with tests fixed beforehand. | Their last step is subjective, and they say so. Its selection function is unknown. |
| Injection-recovery | 10,000 control stars that never reached δ > 3. **100,000** injected dips, one per light curve: skew-normal, skew −0.5 to 0.5, g = r depth, noise from a 5th-order error-vs-mag polynomial. Counted as found if log S > 3 and ≥ 3 points in the dip. Result: about 100% for > 50 d and > 40% depth, 20 to 60% for ≤ 10 d (§III.5, Fig. 5). | `gaia_inject.py`: 4,795 stars, 10 shapes, taken on through confirmation, two-level and band checks (gaia-fades.md, "What each search finds"). | Theirs is a denser depth × duration grid. It skips the skewness cut, the night and space-time filters and visual vetting, so it gives completeness for the score only. Ours follows more of our pipeline. |
| Characterisation | LS periodogram with 1,000 bootstraps and alias removal. Chen et al. periodic catalogue (14 matches). RUWE > 1.4 (5 stars). unWISE/unTimely (69; no excess or W1 variability). IPHAS Hα (33; one emitter). CV posterior from PS1 colours (none > 50%). BANYAN, clusters, star-forming regions. 1″ VizieR cone (Table 4: 28 flagged and **kept**). g−r CMD slope by ODR against the ISM (median 54.7° vs 74 to 79°). Symmetry score (eq. 4–5). | TESS, ASAS-SN and ZTF period searches with shuffled controls. AllWISE/NEOWISE, DASCH, every VizieR table, Hα from Gaia. | Ours is heavier on ruling out periodicity. Theirs adds a colour-slope test and a shape (symmetry) statistic. |

**The other AI's claims, checked one by one**

- **"Ranks dimming events by shape and significance."** Verified with a qualification. Significance, length and point count are in the score; shape enters only through the Gaussian χ² and the skewness > 0.6 cut.
- **"Calibrated ZTF photometry."** Verified (Zubercal).
- **"Image-level quality checks removed about 90% of a preliminary sample."** Overstated. The test used PSF-catalogue cuts on a 1,000-star subsample, and 90% is the share that fell below the score threshold. It estimated contamination and was not applied as a cut. The science images were looked at by eye, at the visual-vetting step only.
- **"A check for simultaneous dips in neighbouring stars."** Not found as a method. The only mention is one sentence in §V.1.4: "we find no evidence that neighboring sources exhibit similar photometric dips", with no procedure. What the paper does have is the sky-wide same-night overdensity removal and the space-time distance cut.
- **"Combined spatial and temporal anomaly filtering."** Verified (footnote 7). The threshold rule is vague.
- **"Injection-recovery on 100,000 simulated light curves."** Verified, with the limits given in the table.

**What I could not find:** numbers for the "suspiciously perfect fit" penalty; the exact space-time threshold; per-star scores, dip widths or depths (Table 2 gives only t0dip and ndips); and the final code.

**Code.** I found one public repository, https://github.com/dirac-institute/ZTF_FG_BoyajianSearch. It was last pushed 25 Apr 2024, before the paper, and has **no licence**. I read `analysis/dipper/evaluate.py` and `tools.py` (verified). They differ from the paper:

- `peak_detector(power_thresh=4, peak_close_rmv=20)` against the paper's δ > 3 and 50 detections;
- a g window of ±3 d against 2 d;
- g z > 1.5 against 1σ;
- the score is `(1/N)(1/rms)Σ FWHM·power·Ndet`, with no χ² and no ln term.

It also ships `bad_times.npy`, their list of bad ZTF nights. Without a licence we can read it but should reimplement rather than copy.

## 2. The funnel for the 81

I worked from DR3 basics (one ESA TAP query), DR4 `gaia_source` (one query: 78 of 81 match by the same id), our local north tables, run through `gaia_fades.choose()`'s steps (`scripts/funnel.py`), and DR4 epoch photometry from the bulk files (`gaia_curves.blocks`). I fetched epochs for 50 stars: all 39 whose t0dip falls inside the DR4 window, plus 11 others. ESA returned 503 to the `dr3_neighbourhood` query for the 3 ids that did not match, so those three stand on their DR3 G (15.6, 17.0, 17.1).

| Stage (our search's order) | Left | Lost here |
|---|---|---|
| Published dippers | 81 | |
| In our sky and bright enough (G < 14 north of −5°, < 14.3 south) | **2** | **79** too faint. DR4 G runs 13.6 to 18.5. Only 8 are brighter than 15, 22 than 16, 51 than 17. All 7 southern ones are fainter than 14.3. |
| ≥ 20 measurements, single in Gaia's images, not blended | 2 | 0. Across all 78 matched, though, 11 have `ipd_gof_harmonic_amplitude` > 0.2 and would fail "single" even if bright. |
| Fade ≥ 10× scatter in G, BP and RP, and ≥ 0.05 mag (summaries) | **0** | 2. 1864016601045841408: score 2.4, depth 0.013 mag; its dip is at MJD 59520 (Oct 2021), after DR4's data end. 2082534881979041280: G max − median is 4.24 mag, yet the score is **0** (details below the table). |
| Not in VSX | (0) | 2082534881979041280 is ASASSN-V J201504.29+462719.9, listed as "RCB:" |
| No Gaia variability class | (0) | 2082534881979041280 is ECL in DR4 (RS in DR3). Across all 78: **40 carry a DR4 class** (34 SOLARLIKE, 5 ECL, 1 S), so half would be dropped here even if bright. |
| In our 892 / 529 | 0 / 0 | |

**Why 2082534881979041280 scored 0.** Gaia's light summary gives BP max 14.72 and RP max 13.01, but its epoch file has BP 18.0 and RP 16.1 on the faint passes. The summary leaves those points out, so the close-double guard in `all_three()` zeroes the star.

**Did Gaia observe during the known dips?** This is Table 2's t0dip against DR4's 2014-07-25 to 2020-01-20 window, from `seen.json`. "Faint" means ≥ 5 robust σ and ≥ 0.05 mag below the star's median G, my own threshold.

- 39 of 81 have t0dip inside the window; 42 dipped after it ended.
- Of the 39, 31 have a Gaia pass within 30 d of t0dip and 38 within 100 d.
- Gaia saw them faint within 30 d for **12**, and within 100 d for 14.
- 7 of the 50 fetched have at least one pass faint in all three bands.

Clear cases (verified from the epochs):

| Gaia DR3/DR4 id | G | What Gaia saw |
|---|---|---|
| 2082534881979041280 | 13.6 | 4.2 mag fade on 6 passes, MJD 58155–58258 |
| 2020120451598884864 | 17.5 | 0.95 mag, 13 faint passes within 30 d, 17 faint in all three bands |
| 2202681163252960640 | 16.4 | 1.22 mag |
| 4319330107178019200 | 17.5 | 1.73 mag at MJD 58526, 4 months before ZTF's t0; this is Gaia19aow, their Hα emitter |
| 463310083709837824 | 15.1 | 0.14 mag in all three bands within a day of t0 |
| 198430753251200128 | 16.7 | 0.30 mag |

Dip widths are not published, so "within 30/100 d" is approximate.

**Where they were lost**

- **79 at magnitude.** The search never looked at them.
- **1 at timing.** Its dip came after Gaia's data end.
- **1 at three gates, each enough by itself:**
  - the summary-band guard, which zeroed a real 4-mag fade in all three bands;
  - VSX ("RCB:");
  - Gaia's own class (ECL).

  Whether it is a true main-sequence dipper is open: their own Table 4 flags it as a possible ellipsoidal variable. Gaia catching it from February 2018 shows the dip began before ZTF started.

**How much the guard costs elsewhere** (`scripts/zeroed.py`, north only, verified). The guard zeroes 2,640 single stars with no Gaia class and G max − median ≥ 0.3 mag, against 68 such stars that pass. At ≥ 1 mag it is 107 against 1. VSX was not applied to these counts. Some will be the close doubles the guard exists for; how many are real fades whose BP/RP epochs the summary dropped is untested.

## 3. What to reuse or reimplement, and what it would change

1. **Reopen the "no fade in all three bands" verdict from the epochs, not the summaries.** For stars the guard zeroes with G depth ≥ 0.3 mag (2,640 north, unclassified and single), read BP/RP at the faint G passes from the epoch files, as `gaia_fades.rank()` already does. Keep the close-double test (two levels, scan angle, `SWINGS`) as the arbiter. Effect: recovers fades like 2082534881979041280's. This is the cheapest change with a demonstrated loss behind it.
2. **Stop treating a Gaia class or a VSX entry as an explanation by itself.** Tzanidakis kept their 28 VizieR-flagged stars and judged them on the light curve. 40 of 78 dippers carry a DR4 class, mostly SOLARLIKE. Send classified and VSX-listed stars, where the class does not predict the fade (SOLARLIKE, RS, uncertain ":" types, ECL with a poor fit), to a separate queue graded by the same `gaia_fades_confidence` tests, rather than dropping them before ranking. Effect: a larger list, with its false-positive rate measured by the existing controls.
3. **Go fainter, for dwarfs at least.** Our sensitivity in G is not the limit; Gaia saw 0.1 to 1.7 mag dips at G 15 to 17.5. The 81 make a ready recovery set: 39 dipped inside the DR4 window, and 12 to 14 were seen faint. Two practical steps: (a) take the next layer, G 14 to 16, restricted to dwarfs by Gaia's own logg/teff (columns we already pull) to keep the volume down; (b) use these 39 as S19's positive set. Effect: the funnel above would reach at most 22 stars (G < 16) rather than 2, and S19 gets a measured completeness on real dippers rather than only injected ones.
4. **A sky-wide histogram of fade times** (their Fig. 3 and footnote 7, reimplemented). Bin all 892 listed stars' fade epochs, and a matched random set's, by Gaia time and by scan. Flag epochs where many unrelated stars across the sky fade at once (a shared on-board or processing fault), then apply their space-time distance as a second filter. Our per-star 0.5° neighbour check cannot see a fault that spans a scan. Effect: likely removes some of S8's 17 fades whose detectors were largely set aside.
5. **Their ZTF deviation and score on our own ZTF data, as a ground second opinion.** `gaia_rare.ztf()` already gives clean ZTF points for the 529. Running δ > 3 with a g/r match and their skewness to rank ZTF dips outside Gaia's passes would find second dips for S1 and S15 stars, which our grades only use for period folds today. Their score itself (FWHM, N_det, Gaussian χ²) is unusable on Gaia's two-to-four points per dip; do not port it to Gaia.
6. **Two characterisation tests we lack:**
   - the g−r CMD slope by ODR against ISM reddening, for colour during the fade (our "blue less red" is a sign, not a slope);
   - their symmetry score with a symmetric-injection Monte Carlo.

   Both apply to the S1 survivors with ZTF coverage.
7. **Injection design.** Extend `gaia_inject` to a continuous depth × duration grid with skew-normal shapes (skew −0.5 to 0.5), noise from an error-vs-mag fit as they did. Put the class/VSX and guard gates into the bookkeeping as named losses, since our table says that loss is "not in these figures". Their test shows what happens when completeness is measured before the filters and visual step: it gives no selection function at all. Ours should go on following the whole pipeline.

**Not needed:** their PSF cuts (we already have them), BANYAN, cluster and CV-locus tests (low yield for them), and visual vetting (our grades are scripted and controlled, which is better).

**Status of statements.** Paper content is verified from the arXiv HTML. Repository content is verified from the GitHub API on 23 Dec 2026. The funnel figures are verified from the queries and our local tables (files above). The suggested effects in §3 are my claims, untested.
