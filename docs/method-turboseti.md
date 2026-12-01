# The method beside turboSETI's

What this search does differently from turboSETI 2.3.2, why each difference
matters, and which advantages the evidence supports. Checked on 1 December
2026 against this repository (from `1a7a19b`) and turboSETI 2.3.2's source as
installed here; measured where the source was not enough
(`tools/turbo_windows.py`). [method.md](method.md) is this search's method.
Whether the comparison was fair is [audits.md](audits.md) 3; BLISS is M03 and
what is new M04 of [method-audits.md](method-audits.md).

Both look for the same thing: a narrow signal drifting in a straight line,
summed along trial drifts in power spectra without using phase. That
principle is not new here.

## In a table

For Green Bank's fine files of 2017 (16 spectra of 18.25 s, 2.79 Hz
channels), as the comparisons run each: turboSETI at `max_drift=4`, a block
given as one coarse channel, `find_events` at filter 3.

| | This search | turboSETI 2.3.2 |
|---|---|---|
| Drift sums | every line summed directly | Taylor tree in drift blocks: each spectrum rolled by whole channels, then the tree |
| Drift step | 0.0102 Hz/s: one channel over the first to the last spectrum | the same |
| Drifts searched | 783, to **±3.99 Hz/s** | 750, to **±3.83 Hz/s** (2016: 720, to ±3.78) |
| Zero drift | searched | not searched (`min_drift` 1e-5) |
| Smear within a spectrum | a box of 1 to 27 channels, by drift | one channel a spectrum |
| Bandpass | local medians (1,024 channels), each spectrum | none: one median for the block |
| Noise | scaled MAD of the summed lines, by 1,024 channels, once for each box width | standard deviation of the time-summed spectrum between its 5th and 95th percentiles, one for the block and every drift |
| S/N 10 means | 10 on its own scale | **about 44 on this search's scale** (slow signals, five blocks, below) |
| Hits | strongest line taken, blanked, neighbours summed again | the best S/N at each channel over all drifts, kept if none within ±784 channels (2.19 kHz) is higher |
| Hits under the cut | shadow hits from 5 | none |
| Hits a look | at most 2,000 | no limit |
| ON looks joined by | frequency and drift, each hit to each | frequency only: the first ON look's hit carried along its own drift, ± its drift × twice the look |
| An event starts in | any ON look | the first ON look |
| An ON look without a hit | measured along the track (S/N 5 passes) | no event |
| OFF test | a hit, shadow hits included, agreeing in frequency and drift; or S/N 6 along the track, drifting or fixed | any hit over the cut within ±1.17 kHz (largest drift × the look's length), whatever its drift or time |
| Kurtosis | leaves channels out of the noise; recorded on hits | none |
| After the event | ten checks and a ranking | none in the package's event stage |
| Block ends | 421 channels at each end not searched | rolled spectra wrap round (`np.roll`) |
| DC channel | the coarse channel's, blanked on reading | the slice's middle channel, blanked again (below) |
| First-pass work | $N_f N_t N_d$ | about $N_f N_d \log_2 N_t$ |
| GPU | no | supported (CuPy) |
| Files | Green Bank fine HDF5, read by byte ranges | HDF5 and filterbank |
| Curved drift | experimental, not production | no |

## The differences that matter

### 1. The smear

At 4 Hz/s a signal crosses 26 channels in one spectrum. turboSETI sums one of
them; this search sums the box. The box also takes in noise, so it wins back
part of the loss, not all: it does not undo the smear.

This weakness of turboSETI was known: Margot et al. (2023) measured it, and
Choza et al. (2024) found its S/N falling from about 0.15 Hz/s. A box over
the smear is also in BLISS and hyperseti. It is a difference from turboSETI,
not a discovery.

Margot's 5.7% (570 of 10,000) is for turboSETI's algorithm in their own
imitation of Breakthrough Listen's process (±8.88 Hz/s, 51 spectra,
2.98 Hz). It is not turboSETI's recovery in general.

### 2. The noise, and so what S/N 10 means

turboSETI takes one spread for a whole coarse channel, with the band's
roll-off in it. Choza et al. found that spread 3.25 times the sigma-clipped
one (the mode of 1,280 X-band coarse channels) and so use a threshold of 33
for a nominal 10. Here turboSETI's S/N is **0.227 of this search's** for the
same slow signals (five 2017 blocks, 0.224 to 0.242; [seti.md](seti.md)), so
its 10 is about 44 on this search's scale. Neither scale is a true S/N, and
neither factor is a constant.

So an equal number is not an equal threshold. That bears on every comparison
at equal cuts, the crossed one below included.

This search's own weakness: one drift's noise serves every drift of its box
width and both signs (method.md).

### 3. The reach in drift

turboSETI searches whole drift blocks: `floor(max_drift / (step × 16))` of
them, so it stops short of the drift it is given. Watched as it runs at
`max_drift=4` (`turbo_windows.py reach`):

| Session | Its last drift | Every step to 4 Hz/s reaches | Planted signals past its last drift by more than the ±0.05 Hz/s tolerance |
|---|---|---|---|
| 2017 | 375 steps, 3.827 Hz/s | 391 steps, 3.990 | 178 of 13,310 |
| 2016 | 360 steps, 3.784 Hz/s | 380 steps, 3.994 | 218 of 13,310 |
| 2019 | 375 steps, 3.827 Hz/s | 391 steps, 3.990 | 75 of 7,040 |

turboSETI could not be credited with those 471 (it found none). This search
found 93 of them at S/N 10 and 42 at 30. Left out, 2017 at 30 is 4,509
against 442 instead of 4,520 against 442. So the published counts favour this
search by that much: 0.2% at 30 in 2017. Describing both as searching ±4 Hz/s
is wrong, and the report's next version says so.

### 4. Taking hits

turboSETI keeps one hit within 2.19 kHz. This search's blanking follows the
track, so it can keep several there, and it can lose a close second: 42% of
the second signals in one fast close-pair experiment (method.md). A general
advantage in separating signals is not shown.

turboSETI's own window hides signals: 46 of its 1,540 losses on the 16 blocks
below have another hit in it (suspected, not shown).

### 5. Joining ON looks

turboSETI needs a hit in every ON look; this search needs one, and measures
the rest along the track. That keeps signals whose power varies about the
cut. It is also where the 2016 false candidates come from: 3,409 of 3,938 are
one hit and two tracks (method.md).

turboSETI's window for the later ON looks is the hit's own drift × 584 s each
way. One drift step gives ±6 Hz, while half a step's error is about 7 Hz by the third
ON look. All 9 signals it had over the cut in each ON look and still
lost (S/N 10, the 16 blocks) are at under 0.05 Hz/s, and for all 9 the window
missed the hit in a later ON look.

### 6. The OFF test

turboSETI rejects an ON hit for any OFF hit over the cut within ±1,168 Hz of
it (2016: ±1,151), with no look at drift or at time between the looks. This
search rejects for power along the candidate's own track, down to weak
evidence. The first rejects unrelated neighbours; the second keeps candidates
beside interference that is not on their track. Neither is better in general:
with strong interference this search raised far more false candidates (39.1
against 1.27 a block at 30 in 2016).

### 7. Zero drift

Searching it in turboSETI changes 220 found to 218 at 10 and 55 to 55 at 30
(16 blocks): not a reason for the gap.

### 8. Computing

The tree shares partial sums: about $N_f N_d \log_2 N_t$ against
$N_f N_t N_d$, 4 times fewer additions at 16 spectra before overheads, and it
runs on a GPU. In the matched runs the six looks took a median 35 s here and
40 s in turboSETI on the CPU (2017; 42 and 51 s in 2016; 85 and 96 s in
2019), but turboSETI's includes judging 20 choices, this search's does not,
threads were not held equal and other work ran. That is not a benchmark, and
no claim of speed is made either way.

## Where the gap in recovery comes from

Both detectors crossed with both cadence tests, on 16 blocks of 2017 and 2016
(1,760 planted signals, audits.md 3; exploratory). Found, of 1,760, at equal
numbers:

| Detector | Cadence test | S/N 10 | S/N 30 |
|---|---|---|---|
| this search | this search | 1,166 | 588 |
| this search | turboSETI | 1,006 | 501 |
| turboSETI | this search | 259 | 71 |
| turboSETI | turboSETI | 220 | 55 |

Changing the cadence test moves each pipeline little; changing the detector
moves it about fivefold. So at equal numbers the gap arises before the event
stage. **But much of that is the scale**: at about equal strength (turboSETI
at 10, this search at 50, a little above the 44 that turboSETI's 10 is on its
scale), on the same 16 blocks, it is **368 against 220**, 1.7 times:

| Drift (Hz/s) | Signals | This search at 10 | This search at 50 | turboSETI at 10 |
|---|---|---|---|---|
| under 0.15 | 352 | 312 | 126 | 103 |
| 0.15 to 0.5 | 352 | 295 | 99 | 78 |
| 0.5 to 1 | 352 | 250 | 68 | 34 |
| 1 to 2 | 352 | 194 | 50 | 5 |
| 2 to 4 | 352 | 115 | 25 | 0 |

What is left grows with drift, as the smear would make it. These two cuts do
not give equal false rates either (2017: 0.75 and 0.375 a block; 2016: 37.75
and 2.1). The scale's 0.227 is from slow signals in five 2017 blocks. The
published comparison sets each cut by its false-candidate rate, which is the
fair question for a search. It is not a comparison at equal strength, and the
report should give both.

The experiment swaps the box, the noise, the drift paths and the hit picking
all together, so how much is due to each is for M05.

## Where turboSETI loses signals

The 16 blocks run again with turboSETI's own two windows
(`turbo_windows.py run`; the signals found are the earlier record's in every
case):

| Stage, at S/N 10 | Signals | Before |
|---|---|---|
| no hit at SNR 5 | 1,239 | 1,236 |
| a matching hit only at or under the cut | 187 | 187 |
| measured outside the tolerances | 54 | 54 |
| another hit in the top-hit window (suspected) | 46 | 49 |
| over the cut in each ON look, no event | 9 | 9 |
| an OFF hit in its OFF window | 5 | 5 |
| found | 220 | 220 |

The top-hit window had been 2,341 Hz where it is 2,190 (2016: 2,302 and
2,161), from a drift step over 16 spectra instead of 15. The OFF losses had
been judged with that window instead of turboSETI's own ±1,168 Hz (2016:
±1,151). Three signals move, none in a recovery count; the five OFF losses
stand. `turbo_checks.py` has both windows corrected; its record
(`turbo_checks.json`) keeps the earlier stages.

## Searching once and cutting the tables

`tools/turbo_curves.py` searches at SNR 5 and cuts the tables. That gives
the hits of a search at the cut, but not the same event rows: `find_events`
drops rows by `TopHitNum`, and a search at the cut numbers its hits afresh
(120 rows against 85 at 30; audits.md 3). Measured on the 16 blocks:

- The hits: identical, at 10 and at 30, in every look.
- The cause: the cut tables numbered afresh give exactly the searched events
  in all 16 blocks at both cuts, under all 20 choices of ON looks. So the
  numbering is the whole difference.
- **Planted signals found:** the same 55 at 30 (audits.md 3).
- **Distinct false candidates over the 19 wrong choices:** the same at each
  of 8, 10, 15, 20, 30 and 50, both sessions in total (2017: 3 at 30; 2016:
  3 at 30, 17 at 10).

So the two are not the same procedure, and the counts the comparison uses do
not differ on these blocks. On the other 290 it was not measured.

## turboSETI's DC channel

FindDoppler overwrites the middle channel of what it is given with its
neighbours' mean. Here that is after planting, and the reader has by then
blanked the coarse channel's own DC. So turboSETI alone loses a channel:

- 2017: the slice's middle is the DC channel in 60 of 121 blocks and the one
  beside it in 61 (the block's ends, rounded to 1 Hz, move the slice by one).
- 2016: never; its coarse channels are not its storage chunks.
- 2019: in all 64.

Planted signals crossing that channel in any ON look: 2, 4 and 2 of 13,310,
13,310 and 7,040. turboSETI found none of the 8 (this search 3 at 10, 1 at
30). At most 8 of 33,660 signals are touched: an asymmetry, too small to
matter.

## What the evidence supports

| Claim | Verdict |
|---|---|
| A different algorithm from turboSETI | supported |
| More planted signals found at the cuts set by false rate, on the sessions tested | supported for 2017 and 2019; in 2016 both failed the false-rate limit |
| The gap arises in the detector, not the cadence test | supported at equal numbers, on 16 blocks; much of it is the S/N scale |
| Collects power over the smear | supported; the gap left at about equal strength grows with drift |
| A new answer to the smear | not shown; the box is in BLISS and hyperseti |
| Finer drift steps | no: the same |
| A wider drift range | slightly: ±3.99 against ±3.83 Hz/s at the same setting |
| Better noise estimation everywhere | not shown |
| Better interference rejection | no: worse in 2016 |
| Faster | not shown |
| More sensitive in general | not shown |
| A new combination of known techniques | for M04 |

## In one paragraph, for the paper (proposed)

> SignalSearchYoke searches channelised power spectra for narrowband signals
> drifting in a straight line. It sums every trial drift directly, over the
> width a signal smears across in a spectrum, measures the noise locally on
> the sums, takes hits strongest first with blanking, and joins ON and OFF
> looks by measuring the power along each candidate's track. turboSETI uses a
> Taylor tree one channel wide and joins looks by their hits. On archived
> Green Bank data this search found more planted signals at cuts set by a
> measured rate of false candidates in two of three sessions; in the third,
> full of interference, it raised far more false candidates.

## Sources

- turboSETI 2.3.2: `find_doppler.py` (`search_coarse_channel`,
  `populate_tree`, `hitsearch`, `tophitsearch`), `data_handler.py`,
  `helper_functions.py` (`comp_stats`), `find_event.py` (`calc_freq_range`,
  `follow_event`, `find_events`).
- Choza et al. 2024, arXiv:2312.03943; Margot et al. 2023, arXiv:2308.02712
  (read again 1 December 2026); Margot et al. 2021, arXiv:2011.05265.
- Not checked here: Taylor 1974, Enriquez et al. 2017 and Price et al. 2020
  as the algorithm's history, which is M09's.
