# Capability review: Gaia orbit tools (gaiamock/OpenOrbit, GAMS, pyGaiafits, ESA BH3)

23 December 2026. [V] means verified: I saw it in code, a paper, or data, and the source is given. [C] means claimed and not verified by me. Scratch work is in `<work>\review-orbits\` (scripts\, dl\). Nothing in the repo was edited.

**What SignalSearchYoke already does [V]:** it reads DR4 NSS tables (`tools/gaia_named_nss.py` → `named_nss.json`, `docs/gaia-dr4-solutions.md`; `gaia_third_reach.py`, `gaia_long_periods_dr4.py`). It reads DR4 epoch astrometry by DataLink and averages AF CCDs per transit (`tools/gaia_crossing.py: table(), path()`). It fits a 5-parameter path plus a dark-body swing with error inflation (`Sky`, `evened`). It has no general orbit refitter, no scan-angle or alias test, no jackknife, and no comparison with any independent orbit catalogue. S21 (next-work.md) asks exactly for these, and it is still marked "proposed".

## 1. gaiamock (DR4 module) = the OpenOrbit pipeline

**Claims checked.** The other AI's list of capabilities is correct [V]. In `src/gaiamock/dr4/`, version 1.1.0 implements the OpenOrbit v2.4 recipe end to end (`catalog.py` docstring and `fit_catalog_solution`, `fit_source`).
- **Reduction** (`epochs.reduce_epoch_astrometry`, `reduce_transit`):
  - drops blended or multi-peak transits;
  - keeps AF CCDs used by AGIS, with veto `ccd_proc_flags & 0x50`;
  - 5σ CCD clip, and at least 3 CCDs per transit;
  - inverse-variance mean per transit, with barycentric time;
  - gate-4 rule for G < 6.
- **Error calibration** (`uncertainties.k_for_fit`): formal errors scaled by k(G, BP−RP) from `k_grid.csv` and `k_adaptive.csv`.
- **Instrument correction** (`template.py`): a field-of-view "template", a signed offset between the two telescopes that changes with colour and time. It is fitted when |Z| ≥ 4 with ≥ 20 transits.
- **Perspective acceleration** (`epochs.perspective_correction`): applied when Δχ² > 1.
- **Triage**: ≥ 13 epochs in ≥ 12 visibility periods, and single-star χ²ν > 1.30.
- **Search**: `periodogram_multistart_v2` from P_min (1 or 10 d) to 10⁴ d, clipping up to 3 epochs at 4σ.
- **Cuts**: a0/σ > 5, parallax/σ > 5, χ²ν < 2, not at a search edge.
- **Scan-angle test** (`scan_test.evaluate`): BIC of the orbit against 5-parameter + odd scan harmonics 3/5/7/9.
- **Runner-up period gap**: `runner_up`, `gap_of`, and `rules.passes` rule A.
- **Long periods**: a posterior sampler above 1000 d (`long_period.sample_orbit`).
- **Jackknife**: leaves out one visibility period at a time (`jackknife`).
- **Flags**: `flag_bits`; bit 8 marks scanning windows 31.2–31.8, 90.0–92.7, 95.4–96.8 and 181.2–184.6 d.
- **Other**: mass function, Campbell elements with full covariance (`campbell_elements`), and a simulator over the DR4 scanning law (`mock.predict_epoch_astrometry`). Only the simulator needs the 984 MB scan files; fitting real data does not.

**Validation by the authors [V, arXiv:2612.30798 via its HTML]:**
- injection–recovery on 3,000 simulated binaries;
- a jackknife: 76% of fM > 1 M☉ solutions fail it;
- the χ²ν distribution compared with Gaussian noise;
- comparison with DR4 NSS: periods "nearly all" consistent, only 1,134 significantly inconsistent, and for those the DR4 epoch RVs mostly favour OpenOrbit;
- `docs/dr4_catalog_example.ipynb` reproduces Gaia BH1's catalogue row to rtol 1e-5.

**Limitations [V, paper/README]:**
- Long-period a0 and P are often underestimated; flagged rows "should not be used" for P and a0.
- Spurious fits concentrate at fM > 1 M☉ and P < 300 d.
- Results depend on platform in the last digits.
- The 1.1.0 uncertainties use a numerical Jacobian; the development version has analytic derivatives.
- The scan windows are narrow; see the benchmark below.

**Reuse.**
- The PyPI wheels are Linux and macOS only. Windows needs GSL and a C compiler, and the PC has neither [V]. I ran it in a WSL venv in the scratch folder.
- The wheel is GPL-3.0-or-later because it bundles GSL; the source is MIT [V, THIRD_PARTY_NOTICES].
- Calling it as a separate tool from SignalSearchYoke (MIT) is fine. Vendoring the compiled build would bring in the GPL.
- Recommended route: use it as a library under WSL for refits, and read the published catalogue for everything else.

## 2. OpenOrbit catalogue (El-Badry et al. 2026)

**Claims checked [V]:**
- arXiv:2612.30798, submitted 18 Dec 2026, 18 authors.
- 4.14 M orbital solutions, 3.67 M passing all flags, 45 BH candidates (34 primary + 11).
- 0.56 M sources with no DR4 orbital or acceleration solution.
- Catalogue: Caltech Box (https://caltech.box.com/s/m90be6hpsjypknrwswkfvw2npiqfotc3). `OpenOrbit_v2.4.fits` is 5,214,430,080 bytes, 4,141,690 rows, 175 columns, **sorted by source_id**. The folder also holds `OpenOrbit_BH_candidates.csv`, a reader and calibration grids.

**Access without the 5 GB download [V].** Box answers HTTP Range requests. `scripts/openorbit_rows.py` does a binary search on source_id and decodes single rows (row width 1259 bytes, data at byte 40320). It read every one of the 369 Gaia ids in the current docs in about 10 minutes.

**Results for our stars: see Benchmarks.** The headline:
- 27 named stars have an OpenOrbit orbit but no DR4 NSS solution of any kind.
- One of our named stars is a primary OpenOrbit black-hole candidate, and our docs say the opposite.

## 3. GAMS ("Triage of the Gaia DR4 astrometric orbits. I")

**Claims checked [V]:**
- arXiv:2612.15890 by Shahaf, Hallakoun, Binnenfeld, Müller-Horn, Rix, Mazeh, Yamaguchi and El-Badry.
- The abstract gives > 3,600 dark-companion candidates within 2 kpc, ~3,200 white-dwarf-like and ~500 above 0.9 M☉, and **~300 NS candidates (1.2–2.5 M☉)**.
- Living catalogue at https://gams-triage.org/ with a public TAP service, https://tap.gams-triage.org/tap, table `gams_dr4.catalog_default`. It holds 4,237,595 systems and 158 columns, release "dr4-dev", build 2026-12-13.

**Method [V, /columns/ page]:**
- AMRF = Γ·M1^(−1/3), with M1 from DR4 `nss_masses`, assuming the companion adds no light.
- q_min is the dark-companion mass ratio.
- P_MS and P_TR are the probabilities that the orbit lies below the main-sequence limit and the triple limit of Shahaf et al. 2023, averaged over 64 values of M1.

It works on DR4's own orbits only. It does not refit, so it inherits any spurious DR4 orbit.

**Defect found [V].** `p_ms` is documented as a probability, but it is 7.21 for 2228172687493835392 and 1.58 for 42605770635686656. Rows with `status = m1_flag_m` should be treated with care.

**Reuse.** One ADQL call. No licence was stated on the pages I read (not found). Cite as the /cite/ page says.

## 4. pyGaiafits (github.com/shbhuk/pyGaiafits)

**Claims checked [V]:**
- Modes `Single`, `Binary` and `Binary+RV` exist (`Code/xo_Astrometry.py`, argparse).
- `Binary` needs no RVs.
- GPL-3.0. Accompanies Kanodia et al., arXiv:2611.15537 (Gaia-4b). Last commit 2026-11-13.

**Not as claimed [V]:**
- It reads only the **DR4 pre-release** VOTable (`xo_utils.load_epoch_astrometry`). Its README says the DR4 reader "should be updated"; that has not been done.
- Stack: PyMC3 3.9.3, Theano, `exoplanet` 0.4.4 and Python 3.9. None installs here.

**Algorithm [V]:**
- per-CCD AL likelihood with the CCDs treated as independent, plus one jitter term;
- `used_by_agis_al` is the only quality cut: no blend, multi-peak or CCD-flag veto and no outlier clipping;
- no barycentric correction of times;
- uniform priors, P 10 d to 10⁴ d;
- seeded by a linear Thiele–Innes grid (`scan_orbit_init`, P from 10 d to 2× baseline);
- MAP, then NUTS;
- in `Binary+RV`, K defaults to a value derived from a0, which assumes a dark companion; the README warns about this.

**Usefulness to us:** the per-star posterior sampling is the one thing gaiamock lacks below 1000 d. Its data handling is weaker than gaiamock's, and it needs an old stack.

## 5. ESA Gaia BH3 notebook (github.com/esa/gaia-bhthree)

**Claims checked [V]:** it exists. One notebook, last commit 2024-05-27, ESA-PL Permissive licence, DOI 10.5281/zenodo.10977501.

**What it does [V]:**
- fits BH3's pre-release per-CCD epochs (from CDS J/A+A/686/L2) with `kepmodel` (Delisle): periodogram of the 5-parameter residuals, then a Keplerian fit;
- adds Gaia RVs in `AstroRvModel`;
- plots with `pystrometry`.

**Not updated for DR4** [V, no commits since 2024]. It is a worked example, not a pipeline. `kepmodel` and `spleaf` failed to build on Windows (no compiler) [V]. I did not run it.

## Benchmarks run and results

All runs fit, in total, within about 15 CPU-minutes.

**B1. Epoch astrometry.** DataLink `EPOCH_ASTROMETRY` for 6109325588241559296, 2228172687493835392, 1972169512563266560 and 1635836292952239104 (`scripts/get_epochs.py`). The ESA data server reset connections often. 2254761318192990592 and 42605770635686656 never downloaded after 4 tries each (not done).

**B2. gaiamock 1.1.0 refit, OpenOrbit recipe with jackknife** (`scripts/gm_fit.py`, WSL Python 3.14):

| Star | DR4 NSS | gaiamock / OpenOrbit |
|---|---|---|
| 6109325588241559296 | Orbital 1555.5 ± 37.1 d, e 0.35, a0 0.483 mas, i 147° | 1548.5 ± 34.7 d, e 0.356 ± 0.047, a0 0.470 ± 0.021, i 150 ± 6°, fM 0.0099 M☉. In catalogue, flags 0, jackknife 32/32, scan ΔBIC 1201, runner-up 45.4 d at Δχ² 784, lp_P 1522–1593 d. **Sound.** |
| 2228172687493835392 | Orbital 97.77 ± 0.19 d, e 0.61, a0 0.254 ± 0.041, sig 6.2 | 97.85 ± 0.19 d, e 0.52 ± 0.11, a0 0.233 ± 0.032 (7.2σ), ϖcorr 0.528 mas, **fM 1.19 M☉**. In catalogue, flags 0, jackknife 50/50, scan ΔBIC 104, runner-up 24.91 d (≈ P/4) at Δχ² 37. OpenOrbit has `bh_search` True and `bh_solid` False. |
| 1972169512563266560 | SB1 132.07 d + JerkColour acceleration | Not in catalogue. The best fit, 2378 ± 1980 d with e 0.95, fails χ²ν < 2 (3.35). It agrees with DR4 that there is long-term curvature and no orbit fixed within the span. |
| 1635836292952239104 | Orbital 97.53 d, sig 5.0 | 97.93 d but e → 0.99 (search edge) and a0 unconstrained. Fails the cuts; not in OpenOrbit. |

My refits match the published OpenOrbit rows to about 1e-8 [V], so the pipeline reproduces on this machine through WSL.

**B3. Null test for 2228172687493835392** (`scripts/gm_null.py`). I used its real DR4 epochs with the orbit replaced by its 5-parameter path plus either:
- (a) Gaussian noise at k-scaled errors: 40 trials, 0 pass the basic cuts;
- (b) its own residuals permuted: 40 trials, all triaged, 0 pass.

So white noise does not make this orbit (limit about 1/40). This null test does not reproduce systematics that are tied to the scanning.

**B4. A scanning systematic near the north ecliptic pole** (GAMS TAP, `scripts/gams_hist.py`, DR4 `Orbital` solutions, 1-day bins). The counts are total / with P_TR < 0.1:
- Within 30° of the NEP: 93–97 d is almost empty (27, 8, 8, 5 and 21), and 98–100 d piles up (71/5, 150/16, 136/10).
  - The dark fraction is 11% at 99 d, against about 1% at 80–87 d and 110–119 d.
  - There is a similar excess at 90–92 d (124/12 at 91 d).
- Elsewhere on the sky the dip and excess are weaker: 1.3% dark at 99 d, against about 0.4%.
- Three of our named stars sit on this pile-up: 2228172687493835392 (97.77 d), 1635836292952239104 (97.53 d) and 2254761318192990592 (99.60 d).
  - All have G 13.9–14.0, ϖ 0.44–0.47, ecliptic latitude 64°–85°, and DR4 significance 5–6.
  - All three are "dark" in GAMS: P_TR 0.009, 0.034 and 0.28; q_min 1.99, 2.14 and 1.16.
- OpenOrbit's bit-8 window stops at 96.8 d, so it does not flag them.
- **Reading:** 2228172687493835392's mass function above 1 M☉ is likely a scanning alias near the ecliptic pole until shown otherwise. The jackknife and the scan-harmonic test pass, so neither of them catches this.

**B5. pyGaiafits `Binary` seed** (`scan_orbit_init`, numpy only, on per-CCD DR4 data; `scripts/pygaiafits_init.py`). The full NUTS fit was not run (PyMC3/Theano stack).
- 6109325588241559296: 1544 d, e 0.35, a0 0.468.
- 2228172687493835392: 97.8 d, e 0.60, a0 0.242. Next minima at 98.4, 48.4 and 24.9 d. Per-CCD Δχ² over the 5-parameter model is only 167.
- 1972169512563266560: 2300–4400 d, e 0.95 (unconstrained).

The flag-filtered and raw CCD sets agree. My first run used wrong scan-angle units in my own adapter; that is fixed, and the numbers above come from the corrected run.

**B6. OpenOrbit compared with DR4 for all 369 Gaia ids in the docs** (`scripts/openorbit_rows.py`, `scripts/compare_oo.py`):
- 122 have OpenOrbit rows.
- Of the 110 with a DR4 astrometric orbit, 95 are in OpenOrbit and **all 95 agree in period** (within 3σ or 2%). There are no disagreements.
- 15 DR4 orbits are not in OpenOrbit. They are mostly low significance: 1635836292952239104, 2254761318192990592, 1924613916658248448 and 1872409997937433344, at sig 1.2–6.
  - Some strong ones are also missing and worth a look: 1754405702747817344 (sig 216), 1958267047008277248 (25), 3127778464092036224 (20), 514491868948367872 (17) and 3431894343721892352 (15).
- **27 named stars have an OpenOrbit orbit and no DR4 NSS solution at all.** Among them:
  - 4516619051963628800: 405.8 d, **fM 1.34 M☉**, `bh_search` True;
  - 2026846232944868480: 148.8 d, fM 0.42; and 4280178967687009536: 959 d. Both are in the "not explained" fades;
  - 1937334647716848512 and 2180487143082696448: unexplained fades, where TESS eclipses may belong to a neighbour;
  - 1972254518558874880: 82.9 d.
- **4254464831022874240** is OpenOrbit **BH 28, a primary candidate** (`bh_solid`; CSV: astrometry+RV, P 83.66 d, M2 8.77 ± 0.9 M☉).
  - `docs/gaia-everyone.md:244` calls it "Gaia-BHOI-079, which Gaia has refuted", because the measured RV swing is 6.9 km/s where about 50 is needed.
  - The two cannot both be right.
- GAMS for the three main stars [V]:
  - 6109325588241559296: AMRF 0.216, q_min 0.25, P_MS = P_TR = 1. A luminous companion fits easily.
  - 2228172687493835392: AMRF 0.96, P_TR 0.009, but `m1_flag` M (log g 3.17, an evolved primary) and `p_ms` 7.2 (invalid).
  - 1972169512563266560: no astrometric orbit, so not in GAMS.

**B7. Gaia BH3, a known answer** (`scripts/bh3_check.py`, 26 Dec 2026; DR4 epoch astrometry from ESA by DataLink, 53 transits in 31
visibility periods; published values from Gaia Collaboration, Panuzzo and others 2024, A&A 686, L2, Tables 2 and 3):

| | P (d) | e | a0 (mas) | i (°) | fM (M☉) |
|---|---|---|---|---|---|
| Published, astrometry only | 4194.7 ± 112.3 | 0.7262 ± 0.0056 | 27.07 ± 0.56 | 110.66 ± 0.11 | 32.03 ± 0.64 |
| Published, with Gaia's velocities | 4253.1 ± 98.5 | 0.7291 ± 0.0048 | 27.39 ± 0.49 | 110.58 ± 0.10 | 31.23 ± 0.81 |
| DR4's own (AstroSpectroSB1) | 4142.9 ± 96.4 | 0.7260 ± 0.0048 | 26.89 ± 0.49 | 110.52 ± 0.11 | |
| gaiamock refit (OpenOrbit's recipe) | 4159.5 ± 101.2 | 0.7271 ± 0.0050 | 26.98 ± 0.52 | 110.47 ± 0.10 | 30.20 (32.78 without DR4's parallax bias) |

- Within 1σ of the published solution in each of P, e, a0 and i; jackknife 31/31, scan ΔBIC 1.2e6, runner-up 1.98 d far behind,
  reduced χ² 1.12, flag_bits 0. The long-period sampler's 95% range, 3968 to 4397 d, holds both published periods.
- The lower fM is almost all the parallax: gaiamock subtracts DR4's tentative parallax bias (−0.046 mas). With a 0.76 M☉ star and a
  dark companion the refit gives 31.7 M☉ against the paper's 32.70 ± 0.82.
- What it shows: the route recovers a long-period orbit whose periastron (February 2018) falls inside DR4's span. It does not test an
  orbit whose periastron falls outside. The refit matches OpenOrbit's row to 1e-8 (the same code), and every value here rests on Gaia's
  own astrometry.

## What SignalSearchYoke should adopt or do (ranked)

1. **Settle 4254464831022874240 now.** OpenOrbit's joint astrometry+RV fit makes it a primary BH candidate; our record says it is refuted. Compare our RV analysis (gaia-everyone.md row 244) with the paper's treatment of BH 28 (its README points to Sections 7–8 for the follow-up tests), and record which holds, as a dated correction.
2. **Bring OpenOrbit into `gaia_named_nss.py`.** Add OpenOrbit rows beside the DR4 NSS rows: period, a0/σ, fM, `flag_bits`, `jack_frac`, scan ΔBIC, `gap`, runner-up and lp_P percentiles, read by range request (`openorbit_rows.py` is a working pattern). Do the same with GAMS AMRF, q_min and P_TR by TAP. The 27 stars with orbits only in OpenOrbit (four of them unexplained faders) and 4516619051963628800 then get their rows in gaia-dr4-solutions.md.
3. **S21, 2228172687493835392: call the orbit doubtful (a scanning alias near the ecliptic pole), not sound.** The evidence is B4: the NEP pile-up at 98–100 d with ten times the dark fraction, three named stars at the same P, G and ϖ, and a runner-up at P/4. Its S6 "companion of two Suns" rests on this orbit. The deciding measurement stays the same: ground RVs, where an fM of 1.19 M☉ at 97.8 d, e 0.52 and i 90° predicts a semi-amplitude K ≈ 57 km/s if the companion is dark. That is easy to test.
4. **S21 for 6109325588241559296 and 1972169512563266560: done by gaiamock.** 6109325588241559296 is sound: refit P 1548 ± 35 d, every flag clear, jackknife 32/32, ΔBIC 1201, fM 0.0099. Its 1.1 note can cite OpenOrbit. 1972169512563266560 has no fixed orbit in the span, which agrees with DR4's acceleration. The 132-d SB1 has no astrometric counterpart.
5. **Run gaiamock as a WSL-side tool** for any star whose orbit carries a claim, using its jackknife, scan test and `long_period` sampler. Also use `predict_epoch_astrometry` for injection tests at our stars' real epochs, including null tests like B3.
6. **Add an ecliptic-pole scanning-window check of our own.** OpenOrbit's 95.4–96.8 d window is too narrow near the NEP (B4). Flag 89–100 d orbits at |β| > 60°, and use the GAMS-based histogram as the reference.
7. **Do not adopt pyGaiafits or the BH3 notebook as tools.** pyGaiafits is pre-release-only and needs a 2020 stack. If posterior sampling below 1000 d is needed, use kepmodel or kima under WSL on gaiamock's reduced epochs.

Sources: https://github.com/kareemelbadry/gaiamock ; https://arxiv.org/abs/2612.30798 ; https://caltech.box.com/s/m90be6hpsjypknrwswkfvw2npiqfotc3 ; https://arxiv.org/abs/2612.15890 ; https://gams-triage.org/ ; https://github.com/shbhuk/pyGaiafits ; https://github.com/esa/gaia-bhthree
