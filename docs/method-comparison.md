# The three pipelines side by side

The feature comparison of this search, turboSETI 2.3.2 and BLISS `2b98afe`,
checked on 2 December 2026 against this repository at `a52bf8a`, turboSETI
2.3.2 as installed for the comparisons, and BLISS's source as built here. It is
the one place for the feature table; the explanations behind each row are in
[method.md](method.md) (this search), [method-turboseti.md](method-turboseti.md)
and [method-bliss.md](method-bliss.md), and are not repeated. This is M07 of
[method-audits.md](method-audits.md). What in this search is new is M04, and
why the recovery differs is M05: neither is answered here.

Each row keeps three things apart:

- **Can**: what the code supports, whatever was used here.
- **As run**: how the comparisons here configured it (Green Bank fine files of
  2017: 16 spectra of 18.25 s, 2.79 Hz channels, ±4 Hz/s asked for).
- **Measured**: what was shown by a measurement here, with where. A blank
  means nothing was measured, and nothing is claimed.

A difference in a "can" row is a difference in the software; a difference in
an "as run" row may only be one of configuration.

## For the paper (proposed, concise)

| | This search | turboSETI 2.3.2 | BLISS `2b98afe` |
|---|---|---|---|
| Drift search | every line summed directly | Taylor tree | every line summed directly |
| Smear within a spectrum | summed over a box of 1 to 27 channels (rounded up) | one channel | summed over a box of 1 to 26 (rounded to nearest) |
| Drift step | 0.0102 Hz/s | 0.0102 Hz/s | 0.0102 Hz/s (a multiple can be set) |
| Drifts searched, as run | 783, ±3.99 Hz/s | 750, ±3.83 Hz/s | 785 summed to ±4.00; peaks found from −3.93 to +3.94 (GPU) |
| Zero drift, as run | summed and kept as hits | summed in the tree, never passed to the hit search | summed and found, then dropped by a filter (an option, on by default) |
| Noise | MAD of the summed lines, per 1,024 channels, one per box width | trimmed standard deviation of the time-summed spectrum, one per coarse channel | standard deviation of unflagged samples, one per coarse channel, scaled by √(spectra × box) |
| Hits | strongest first, blanked, neighbours summed again; at most 2,000 a look | best drift per channel, local maximum over ±784 channels | local maxima or connected components (as run) |
| Frequency reported | the line's start channel | the hit's channel | the centre channel of the hit's extent (either hit method); drift from the peak |
| Below the cut | shadow hits from S/N 5 | none | none |
| ON/OFF | hits joined in frequency and drift; missing looks measured along the track; OFF veto by hit or track | first ON look's hit followed in frequency; OFF veto by any hit nearby | hits joined by a distance in frequency and drift; OFF veto by distance |
| Hit filters, as run | none | none | zero drift, and under 10% of a line sigma-clipped (counts wrap at 256 in this commit: see the notes) |
| After the event | ten checks and a ranking | none in the package | none in the package |
| GPU | no | yes (CuPy), not used here | yes (CUDA), used here |
| Files | Green Bank fine HDF5, local or by HTTP byte ranges | HDF5 and SIGPROC filterbank | HDF5 filterbank |
| Telescopes shown | Green Bank, three sessions | Green Bank and Parkes in published searches | Green Bank here; Parkes UWL layout described in its documents |
| First-pass work | $N_f N_t N_d$ | about $N_f N_d \log_2 N_t$ | $N_f N_t \sum_d w_d$ |

Notes to the table:

- Equal S/N numbers are not equal thresholds in any pair of columns. For the
  slow signals both pipelines found on five blocks (method-turboseti.md §2),
  turboSETI's S/N 10 was about 44 on this search's scale; that was not
  established at other drifts or in other interference, and is not a general
  conversion. BLISS's scale was not measured against this one.
- BLISS's 10% filter counts clipped samples in 8 bits at this commit, so a
  line with 256 or more wraps and can be dropped although it passes the rule
  as designed (possible from 2.378 Hz/s here). The comparison keeps the
  pinned module; the measured effect and a proposed fix are M03
  (method-bliss.md §3). Nothing in the table says one pipeline finds more
or runs faster: that is M05, and no benchmark of speed or memory was made.

## The sixteen dimensions

Source lines are at `a52bf8a` for this search; turboSETI's are in
`turbo_seti/find_doppler/`; BLISS's are under `bliss/`.

### 1. Detection algorithm

| | This search | turboSETI | BLISS |
|---|---|---|---|
| Can | direct sums along every straight line (`searching.Plane.search`, searching.py:213); a curved search exists but is not production (`curved.py`) | Taylor tree in drift blocks, each spectrum rolled by whole channels first (`find_doppler.py`, `kernels/_taylor_tree`) | direct sums (`drift_search/integrate_drifts.cpp`, kernels `drift_integration_cpu.cpp`, `drift_integration_cuda.cu`) |
| As run | boxcar method | `max_drift=4`, one coarse channel a block | `bliss_find_hits`'s steps and defaults, ±4 Hz/s |

Shared with BLISS; not new (M02-01, M03-01).

### 2. Noise estimation

| | This search | turboSETI | BLISS |
|---|---|---|---|
| Can | scaled MAD (1.4826 × MAD) and median of the summed lines, per block of 1,024 channels, flagged channels left out (`Plane._measure`, searching.py:177). Measured once for each box width, on one sample drift of that width (`Plane._sample`, searching.py:157): 28 groups for 783 drifts, not each drift | standard deviation between the 5th and 95th percentiles of the time-summed spectrum, one per coarse channel | mean and standard deviation of the unflagged samples (`estimators/noise_estimate.cpp:31`), divided by √(spectra × box) per drift (`drift_search/protohit_search.cpp:21`). A MAD option exists (`noise_power_estimator::MEAN_ABSOLUTE_DEVIATION`, exposed to Python as `mad`) but is **not implemented**: unmasked it returns an empty estimate (its code commented out), masked it throws (`noise_estimate.cpp:44–73`) |
| As run | as above | as above | the standard deviation, masked |
| Measured | the summed lines' noise against √(spectra × box), by width (each look's `noise_ratio`) | for slow signals found by both on five blocks, turboSETI's S/N 10 ≈ 44 on this search's scale; not shown at other drifts (method-turboseti.md §2) | not against this search's scale (M03-02; M05) |

The estimate is local in frequency and made on the sums, which neither other
pipeline does, but it is shared across the drifts of a width (M01-03). Any
claim that it adapts better must carry that, and is not measured.

### 3. Drift resolution

0.0102 Hz/s in all three: one channel over the first to the last spectrum
(`Plane.__init__`, searching.py:124). BLISS can set a multiple of it
(`--rate-step` on the command line, `bliss_find_hits.cpp:95`; the
`--drift-resolution` beside it is commented out). This search has no finer resolution
than either (M02-03, M03-03).

### 4. Drift coverage: summed against where a hit can be found

| | This search | turboSETI | BLISS |
|---|---|---|---|
| Can | any `max_drift` | any `max_drift`, in whole drift blocks | any range (`--min-drift`, `--max-drift`, in Hz/s; `--min-rate` and `--max-rate` are deprecated and in bins) |
| Summed, as run | 783 drifts, ±3.99 Hz/s (2016: 761) | 750, ±3.83 (2016: 720, ±3.78) | 785, ±4.00007 (2016: 762, −4.0043 to +3.9938) |
| Where a hit can peak | every drift summed | every drift summed | GPU: not within 7 drifts of the bottom or 6 of the top, so −3.93 to +3.94; nor within 7 channels of the plane's lower frequency edge or 6 of its upper |
| Measured | | 471 of 33,660 planted signals past its reach (M02) | 31 planted signals of 2017 past its peaks (2016: 23, 2019: 6) (M03) |

BLISS sums more drifts than this search; it can find a peak in fewer.

Zero drift, kept apart from the range because each pipeline treats it
differently:

| | This search | turboSETI | BLISS |
|---|---|---|---|
| Summed | yes, with its own noise group (`Plane._group`, searching.py:154) | yes, in the tree | yes |
| Can be a hit | yes | no: only drifts over `min_drift` (1e-5 Hz/s by default) go to the hit search (find_doppler.py:486, 521) | yes |
| Kept, as run | yes; the checks may later mark it as likely interference | — | no: dropped by `filter_zero_drift`, on by default (`--nofilter-zero-drift` keeps it) |
| Measured | | searching it in turboSETI changes 220 found to 218 at 10, 55 to 55 at 30 (16 blocks; method-turboseti.md §7) | |

### 5. Smear within a spectrum

| | This search | turboSETI | BLISS |
|---|---|---|---|
| Can | a box as wide as the channels crossed in one spectrum, rounded **up** (`Plane._width`, searching.py:146); also "none" and "scrunch" | one channel a spectrum | the same box, rounded to the **nearest**; desmearing can be turned off (`--nodesmear`) |
| As run | 1 to 27 channels | one channel | 1 to 26; the two differ at 354 of BLISS's 785 drifts |

Shared with BLISS: an implementation difference, not a technique of this
search's own. Whether rounding up helps is not established (M05).

### 6. Signal width

Four different things, not interchangeable as a measure of a signal's
bandwidth:

| | This search | turboSETI | BLISS |
|---|---|---|---|
| Box summed over the smear (§5) | 1 to 27 channels, set by drift | one channel | 1 to 26, set by drift |
| Width measured | median over the spectra of the run of channels lit (over 3 × the noise) along the track, `width_channels` (`Plane.lit`, searching.py:279); over 8 channels and twice the box marks it wide, and its whole lit region is blanked | none | the frequency extent of the hit's feature in the plane (`binwidth`, `bandwidth`; `drift_search/hit_search.cpp:46`) |
| Frequency bounds reported | start and end of the track (`end_frequency_mhz`) | `freq_start`, `freq_end`: the edges of the top-hit window, not the signal (file_writers.py:194–195) | the start frequency, with the width beside it |
| Suppression around a hit | the track and one channel either side blanked, its neighbourhood summed again | kept only if no channel in the slice `[i − 784, i + 784)` is higher: offsets −784 to +783 (find_doppler.py, `tophitsearch`) | the feature itself, at neighbour distance 7 |

### 7. Weak signals

| | This search | turboSETI | BLISS |
|---|---|---|---|
| Can | shadow hits from S/N 5 kept as evidence, never candidates (`SHADOW_MIN`, searching.py:40); an ON look without a hit measured along the track (`onoff.Look.best_track`, onoff.py:138) | hits over the cut only | hits over the cut only |
| Measured | what it costs too: 17 of 28 signals BLISS finds at 10 are lost here to OFF evidence (M03-07) | | |

### 8. Frequency localisation

None of the three refines frequency or drift below the grid.

| | This search | turboSETI | BLISS |
|---|---|---|---|
| Can | the line's start channel and drift step, no fit (`searching.search`, searching.py:304; `f0 = fch1 + i × foff`) | the hit's channel and drift | drift from the peak cell; **frequency from the centre channel of the hit's extent**: `start_freq_MHz` is first set from the peak and then overwritten from `index_center` (`drift_search/hit_search.cpp:32–50`). Both hit methods set that centre: connected components (as run; `connected_components_cuda.cu:308`, `connected_components_cpu.cpp:209`) and local maxima (`local_maxima_cuda.cu:128`, `local_maxima_cpu.cpp:173`). The peak channel stays in `start_freq_index` |
| Measured | fast drifts measured coarsely: of 67 strong 2017 signals scored as missed at 30, 59 were detected in every ON look, with 6 to 24 Hz or 0.03 to 0.10 Hz/s of error in one or two (method.md; audits.md A6-08) | | |

The comparisons here score BLISS's hits and events by `start_freq_MHz`, the
centre, against planted signals within 6 Hz and 0.05 Hz/s (`matched.TOL_HZ`,
`TOL_DRIFT`), the same tolerances as every pipeline. How far the centre lies
from the peak, and so how many BLISS hits that tolerance loses, was **not
measured**. The intermediate output of each BLISS run (`tools/bliss_curves.py`,
`row`) holds both the peak channel and the reported frequency of every hit,
but `matched.py` consumes it and does not keep it; the permanent records keep
counts and events. Measuring it means running BLISS again on the blocks, with
BLISS unchanged. It is in M05's list below.

### 9. ON/OFF association

Set out in method-turboseti.md §5–6 and method-bliss.md §6. In short: this
search joins hits of every ON look in frequency and drift, pairs closest
first, and measures a look without a hit along the track (`onoff.judge`,
onoff.py:320); turboSETI follows the first ON look's hit in frequency only;
BLISS joins hits by a distance in frequency and drift (5 kHz at equal drift).
The OFF test: a hit (shadow hits included) agreeing in frequency and drift, or
S/N 6 along the track, here; any hit within ±1.17 kHz in turboSETI; a distance
under 50 in BLISS.

### 10. Interference rejection, in three stages

| Stage | This search | turboSETI | BLISS |
|---|---|---|---|
| In the search | spectral kurtosis keeps channels out of the noise and is recorded on hits; it rejects nothing (`SK_FLAG`, searching.py:45) | the cut and top-hit suppression | flags: spectral kurtosis and sigma clipping, kept out of the noise; then hit filters |
| Cadence | OFF hits and OFF tracks (§9) | any OFF hit nearby | OFF hits by distance |
| After | ten checks and a ranking (`vetting.CHECKLIST`, vetting.py:102; `ranking.py`) | none in the package's event stage | none in the package |

BLISS's hit filters, all options (`drift_search/include/drift_search/filter_hits.hpp`;
on the command line, `bliss_find_hits.cpp:149–162`): zero drift
(`--filter-zero-drift`, on by default), under a minimum share of a line's
samples sigma-clipped (`--filter-sigmaclip`, on; `--min-sigmaclip`, 10%), too
much high spectral kurtosis (`--filter-high-sk`, off) and too little low
(`--filter-low-sk`, off). The flaggers' thresholds: on the command line only
spectral kurtosis (`--sk-low`, `--sk-high`, `--sk-d`); the `--sigmaclip` and
`--sk` groups there are commented out. Through the Python API, which the
comparison uses, every flagger's parameters can be set
(`tools/bliss_curves.py:92`: sigma clip 5 rounds, 3 and 4). As run: the
filters' defaults, so zero drift and the 10% rule on (M03-04). A difference
made by them is one of configuration.

The 10% rule as designed is not what the pinned commit does: its 8-bit counts
wrap at 256, so a strong line drifting fast enough can be dropped. Measured,
with a fix prepared and not sent, in M03 (method-bliss.md §3; M03-05,
M03-R01). The comparison keeps the pinned module.

A wider workflow after the event is not better rejection. The 2016 session,
where both step 10's pipelines failed the false-candidate limit, is the
example against any general claim (comparable.md step 10).

### 11. CPU parallelisation

| | This search | turboSETI | BLISS |
|---|---|---|---|
| Can | the six looks of a cadence searched in six threads (`seti.cadence`, seti.py:381; `matched.our_search`, matched.py:108); NumPy's compiled operations, but no search kernel of its own, compiled or for a GPU; blocks spread over separate worker processes by hand (parallel.md) | Taylor tree compiled by Numba (`kernels/_taylor_tree/_core_numba.py`); coarse channels spread over Dask partitions (`FindDoppler.search(n_partitions)`, find_doppler.py:177) | native C++ CPU backend; whether its drift integration runs in parallel, and how it scales, was not established |
| As run | six threads a cadence | `search()` with one partition, and one coarse channel a block (`n_coarse_chan=1`), so Dask could not have split a block | GPU |

The times measured in the matched runs (method-turboseti.md §8) are of these
configurations, not of either pipeline at its fastest.

### 12. GPU

| | This search | turboSETI | BLISS |
|---|---|---|---|
| Can | no | yes, CuPy (`gpu_backend`, find_doppler.py:107) | yes, CUDA, and a CPU backend |
| As run | CPU | CPU | GPU (the CPU backend's filter drops every hit: M03) |

### 13. Memory

| | This search | turboSETI | BLISS |
|---|---|---|---|
| Can | keeps the look's spectra padded (float32), sums 131,072 channels at a time (`TILE`, searching.py:43), and keeps only each channel's best S/N and its drift; the flattened spectra are also kept for the cadence test (67 MB a look) | a coarse channel at a time | the whole plane of drifts × channels: BLISS's own table for 2²⁰ channels and 1,000 drifts gives 4,194 MB of sums, 3,145 MB of flags and 4,194 MB of labels for the hit search (`docs/theory_of_operation.rst`, "Memory requirements") |

For 2²⁰ channels and 16 spectra: the spectra are 64 MiB; the best S/N and
its drift 4 MiB each; BLISS's plane of 785 drifts would be 3,140 MiB, its three
one-byte flags 2,355 MiB, and its labels another 3,140 MiB. Those are array
sizes, not what each process needs. The 2.0–2.5 GB per worker in parallel.md is
the checks run, not the search. No pipeline's peak memory was measured under
the same workload, so no advantage in memory is claimed: the difference
established is one of design.

### 14. Data formats

| | This search | turboSETI | BLISS |
|---|---|---|---|
| Can | Green Bank fine HDF5 filterbank, local or read by HTTP byte ranges from the archive (`seti.read_slice`, seti.py:266; `reading.py:185`) | HDF5 and SIGPROC filterbank, through blimpy (`data_handler.py`) | HDF5 filterbank (`file_types/h5_filterbank_file.cpp`) |

### 15. Telescopes

| | This search | turboSETI | BLISS |
|---|---|---|---|
| Shown | Green Bank: three sessions (2016, 2017, 2019) | Green Bank and Parkes in published searches (Price et al. 2020, 1,327 stars) | Green Bank in the comparisons here |
| Supported, not shown here | none claimed | | Parkes UWL's 64M-channel coarse channels split into smaller work units (`docs/theory_of_operation.rst`; `core/scan.cpp:64`) |

A file format read is not a telescope shown. Another telescope for this search
is comparable.md step 12's plan, not done.

### 16. Computational complexity

$N_f$ channels, $N_t$ spectra, $N_d$ drifts, $w_d$ the box at drift $d$.

| | First pass | Hits | Events |
|---|---|---|---|
| This search | $N_f N_t N_d$, plus $N_f N_t w_{max}$ to build the boxes once a tile (`box +=`, searching.py:238) | for each of $H$ hits, a search of the whole band for the strongest line left (`np.argmax(best)`): $H N_f$; and, only for a hit over the cut or a wide one, its region summed again over all drifts (`Plane.search(measure=False)`): about $N_t N_d$ times the region, a whole number of 1,024-channel blocks around the hit and 418 channels of margin either side; $H$ at most 2,000 | all pairs of hits across looks, then tracks measured |
| turboSETI | about $N_f N_d \log_2 N_t$ (the tree), plus a roll of each spectrum per drift block | best drift per channel, then for every channel whose best is over the cut a scan of its 1,568-channel window (`tophitsearch`) | the first ON look's hits followed |
| BLISS | $N_f N_t \sum_d w_d$: every channel of every box added for every drift (`drift_integration_cpu.cpp:50–84`, the CUDA kernel the same) | connected components over the plane (as run), or local maxima; either looks at the neighbourhood of every cell over the cut | each hit against later looks' hits |

The tree does less work in the first pass; this search does less than BLISS's
kernel there by building each box once. None of that says which whole
pipeline is faster on a block: no benchmark was made.

## What this search's own limitations are

Each is set out in method.md:

- **at most 2,000 hits a look**; a crowded look is counted, not listed, and
  marked incomplete (M01-05);
- **421 channels at each end of a block not searched**, 0.08% of a block (M01-08);
- **one noise estimate for every drift of a box width** (M01-03);
- **frequency and drift on the grid**, coarse at fast drifts (§8);
- an OFF look that cannot be measured counts as clear (M01-04);
- association greedy and directional (M01-07).

## Distinct here, not new

What this search does that neither other pipeline, as compared, does: noise
measured locally on the summed lines; hits taken strongest first with their
neighbourhood summed again; shadow hits; missing ON looks measured along the
track; OFF evidence measured along the track; hits of every look joined in
frequency and drift; checks and a ranking after the event; archive files read
by byte ranges; the plane never held whole. **Distinct in this comparison is
not novel**: which of these has precedent elsewhere is M04. And none of them
is shown here to cause any difference in recovery: that is M05.

## For M05 (not run)

Beside those in method-bliss.md's list:

- frequency and drift errors against planted truth, by strength, drift and
  width, for all three; with BLISS's peak channel beside its centre, from its
  intermediate output kept for the purpose (BLISS run again, unchanged);
- box rounding, up against nearest, on the same planted signals;
- speed and peak memory, on one block, each pipeline at a stated
  configuration (turboSETI with and without Dask and GPU).

## Sources

This repository at `a52bf8a`: `searching.py`, `seti.py`, `matched.py`,
`onoff.py`, `vetting.py`, `ranking.py`, `reading.py`; docs/parallel.md.
turboSETI 2.3.2: `find_doppler/find_doppler.py`, `data_handler.py`,
`kernels/_taylor_tree/_core_numba.py`. BLISS `2b98afe`:
`drift_search/hit_search.cpp`, `integrate_drifts.cpp`, `protohit_search.cpp`,
`include/drift_search/filter_hits.hpp`, the drift-integration kernels,
`estimators/noise_estimate.cpp` and `include/estimators/pyestimators.hpp`,
`bliss_find_hits.cpp`, `core/scan.cpp`, `docs/theory_of_operation.rst`.
Price et al. 2020, AJ 159, 86.
