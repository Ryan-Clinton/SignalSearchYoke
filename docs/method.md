# The radio SETI method: narrowband Doppler drift search, ON-OFF cadence test and RFI checks

What the production search does, stage by stage, for a reader who knows radio
SETI and not this project. Checked against the code at `ee3d179` (search
version 4, checks version 6). What was measured on it is in
[seti.md](seti.md) and the [report](report/report.md). How it differs from
turboSETI is in [method-turboseti.md](method-turboseti.md), and from BLISS
in [method-bliss.md](method-bliss.md); what in it is new, and what is
published, in [method-originality.md](method-originality.md).

It has three separate parts, which the results measure together:

1. **The detector** (`searching.py`): hits in one look.
2. **The cadence test** (`onoff.py`): hits in six looks joined into events and
   labelled.
3. **The checks and the ranking** (`vetting.py`, `ranking.py`): what is known
   against each candidate, and which to look at first.

The report's matched comparisons measure parts 1 and 2. Its end-to-end
comparison adds part 3's checks. The curved second pass (`curved.py`,
`curved_pass.py`) is experimental and is in none of the three.

## Input

Channelised power spectra (not voltages) of a cadence of six looks, ON, OFF,
ON, OFF, ON, OFF. A Green Bank fine file of 2017 or 2019: 16 spectra of
18.25 s (292 s), channels of 2.79 Hz, searched a block of 1,048,576 channels
(2.93 MHz) at a time. 2016's are 2.84 Hz and 17.99 s.

- The cadence comes from the archive's metadata and file names
  (`seti.find`). That an OFF pointing suits its ON pointing is not checked.
- The blocks are read by HTTP byte ranges, each reply's range checked, and
  from one version of the file where the server gives an ETag (`reading.py`).
- A look with a non-finite sample is refused.
- The DC channel at each coarse channel's middle takes the mean of its two
  neighbours, so a narrow signal in it is lost.

## 1. The detector

### Normalisation

For spectrum $t$ and channel $c$, $B_{t,c}$ joins the medians of each 1,024
channels linearly, carried on along the end slope at both ends:

$$R_{t,c} = P_{t,c} - B_{t,c}, \qquad Z_{t,c} = R_{t,c} / \sigma_{t,c}$$

$\sigma = 1.4826 \times \mathrm{median}|R - \mathrm{median}(R)|$ over each
1,024 channels of each spectrum, joined linearly too.

### Drift lines

Straight lines only. The step is one channel over the time between the first
and last spectra:

$$\Delta\dot f = \frac{\Delta f}{(N_t - 1)\,\Delta t} = 0.0102\ \mathrm{Hz/s}$$

Every whole number $k$ of channels crossed, up to 4 Hz/s, is summed: for
2.79 Hz channels $k = -391$ to $391$, **783 drifts, reaching ±3.99 Hz/s**.
Spectrum $t$ is shifted by $s_t = \mathrm{round}(k\,t/(N_t-1))$ channels.
There is no tree and no drift is skipped. The first pass costs
$O(N_f N_t N_d)$; picking hits adds to it.

### Smearing within a spectrum

A line crossing more than one channel in a spectrum is summed over a box:

$$w = \max\left(1, \left\lceil |k| / (N_t - 1) \right\rceil\right), \qquad
S(c,k) = \sum_t \sum_{j=0}^{w-1} Z_{t,\,c + s_t - b + j}$$

with $b = w - 1$ for $k < 0$ and 0 otherwise.

| drift (Hz/s) | 0 | 0.1 | 0.5 | 1 | 2 | 3.99 |
|---|---|---|---|---|---|---|
| channels summed | 1 | 1 | 4 | 7 | 14 | 27 |

This collects the power over the width the smear is expected to have. It does
not undo the smear: the power collected depends on how it lies in the box,
and the noise grows as $\sqrt{w}$ only where channels are independent and alike.
Measured, the summed lines' spread over $\sqrt{16w}$ is 0.97 to 1.00 at the
median and 1.05 to 1.18 at the 90th percentile of blocks (seti.md), so the
noise is measured on the sums, not assumed.

### The S/N of a line

$$Q(c,k) = \frac{S(c,k) - m}{\sigma_S}$$

$m$ and $\sigma_S$ are the median and scaled MAD of the summed lines
themselves, by 1,024 line starts. They are measured once for each box width
(and once for $k = 0$), on one drift: the smallest positive $k$ of that width,
or $k = 8$ for width 1. Every other drift of that width, and the opposite
sign, uses the same values: 28 groups for 783 drifts. In crowded 2016 looks
the two signs differed by up to 10 times in single 1,024-channel pieces; the
effect on candidates was not separated ([audits.md](audits.md) 9).

### The kurtosis flag

A channel's variance over the 16 spectra over its mean squared, divided by the
median of that over its 1,024 channels, so 1 for noise. Before that division
it is a fixed multiple of the usual estimator
$\frac{M+1}{M-1}\left(M S_2/S_1^2 - 1\right)$ for $M$ spectra. After it, the
usual estimator's absolute thresholds do not apply. Channels above 3 are left
out of $m$ and $\sigma_S$ as line starts, and a hit keeps the share of its
track that is flagged. A flag rejects nothing.

### Picking hits

The strongest line is taken, recorded and blanked; then the lines around it
are summed again, and the next is taken.

- **S/N 10 or more:** a hit. **5 to 10:** a shadow hit, which can't start a
  candidate. At most 2,000 a look, both kinds together. A look stopped there
  is marked incomplete.
- A signal lit (above 3) over more than 8 channels and twice its box is marked
  wide and blanked whole.
- Frequency and drift are the line's own channel and step, with no fit.

What this misses or distorts:

| What | Measured |
|---|---|
| The 2,000 cap | recovery at S/N 30 in blocks with a capped ON look against complete ones: 23.2% against 34.8% (2016), 30.0% against 34.5% (2017); none capped in 2019 (audits.md A6-01) |
| Lines further off than the margin keep scores from blanked power | 1% of hits changed by a full re-sum on 12 blocks; no candidate or recovery at 30 (audits.md 9) |
| A shadow hit does not start a re-sum | on four crowded 2016 blocks, up to 1,142 hits a block change, one false candidate at 30 and no planted signal found (audits.md A6-07) |
| A signal close beside a stronger or equal one at fast drift | in noise, one look, the first at S_in 60, both at 2 to 4 Hz/s, 1 to 100 channels apart: of 425 second signals found alone, 177 (42%) are lost beside the first, nearly all within 16 channels (audits.md A6-03). The planted grid keeps its signals apart, so the recovery tables leave this out |
| Fast drifts are measured coarsely | of 67 strong 2017 signals (S_in 400, 2 Hz/s or more) scored as missed at 30, 59 were detected in every ON look, with 6 to 24 Hz or 0.03 to 0.10 Hz/s of error in one or two (audits.md A6-08) |
| Line starts within 421 channels of a block's ends are not searched (2.79 Hz files) | 0.08% of a block's channels |

## 2. The cadence test

### Joining ON hits

Hits at the cut in the ON looks only. Hit $a$ is carried to look $b$'s start
along its drift, and

$$D = \sqrt{(\delta f / T_f)^2 + (\delta\dot f / T_d)^2} \le 1, \qquad
\delta f = \frac{|f_b - (f_a + \dot f_a \Delta t)|}{\Delta f}, \qquad
\delta\dot f = \frac{|\dot f_b - \dot f_a|}{\Delta\dot f}$$

so both differences are counts, of channels and of drift steps, as $T_f$ and
$T_d$ are. In channels, $T_f = 3 + (w_a + w_b)/2 + |\Delta t|\,\epsilon/\Delta f$, where
$\epsilon$ is half a drift step or 2% of the drift, whichever is more. In
drift steps, $T_d = 2 + 0.05\,|\dot f_a|/\Delta\dot f$.

```
pairs = every (a, b) in different ON looks, a in the earlier in the cadence's
        order, with D(a, b) <= 1, closest first
each hit is its own event
for (a, b) in pairs:
    skip if already in one event
    skip if their events share a look
    skip unless every hit of one event is a pair with every hit of the other
    join the two events
```

It is greedy, not the best overall assignment. $D$ uses the first hit's drift,
so it is not symmetric: of 2,374 pairs matching one way or both, 191 matched
forward only and 142 backward only (audits.md 11). The strongest member gives
the event's frequency and drift.

### Measuring every look along the track

Where a look has no member hit, the normalised spectra themselves are summed
along the event's track, at every start and drift within the tolerances. The
best S/N is kept, against the same lines at 64 offsets, 60 to 1,920 channels
either side (at least 16 must be usable). This S/N is a maximum over many
tries with its own local noise: it is **not the detector's S/N**, and neither
threshold below is a calibrated probability.

Each OFF look is measured twice: where the drift puts the signal, and where
the signal started (a transmitter fixed in frequency).

### The label

| Label | When |
|---|---|
| interference | any OFF look has S/N 6 or more along either track, or any hit, shadow hits included, at $D \le 1$ from either |
| candidate | no OFF evidence, and every ON look has a member hit or S/N 5 or more along the track (at least one is a hit, as hits start events) |
| unconfirmed | the rest |

An OFF look that cannot be measured counts as clear unless it holds a hit.
None of the 1,384 candidates measured on 12 blocks had one (audits.md A11-01).
The correlation of ON with OFF cut-outs, and how far the ON drifts spread, are
recorded and decide nothing. A signal that comes and goes, or changes drift
between looks, can be missed.

**Where this fails worst: the 2016 session.** At the frozen cut of 30 the
search raised 39.1 false candidates a block and turboSETI 1.27, against a
limit of 0.1 that both failed. Of the 3,938, 3,409 are one ON hit with the
other two ON looks passing along the track, and nearly all lie in listed
satellite bands (found afterwards; no band is masked). In the seven worst
blocks two in three have a hit in an OFF look within 3 kHz, but the OFF
evidence along their tracks is a median S/N of 3 to 4.4, under the 6 that
vetoes. 3,899 lie in blocks with a look at the hit cap, but the cap is not
the cause: raised to 20,000 in those seven blocks it removes 137 of 3,654
and adds 1,180 (audits.md 5).

## 3. The checks and the ranking

### The checks (version 6)

Each gives **shown**, **indicated**, **coincidence possible** or nothing. None
deletes a candidate.

| # | Check | Strongest it can give |
|---|---|---|
| 1 | looks complete, cut-outs finite and not blank | none; needed for "strong" |
| 2 | the cadence test's OFF measurements | shown |
| 3 | listed transmitter bands | none: context only (indicated in version 5) |
| 4 | drift under one step | indicated |
| 5 | drift against the Earth's rotation and orbit | none |
| 6 | hits at other targets and times in this project's store | shown: at the cut, within 3 days, drift agreeing, chance under 5% against a measured background |
| 7 | the same or mirrored $\dot f/f$ elsewhere in the cadence's OFF looks | indicated, when chance under 5% |
| 8 | harmonics, clock spacings, $a f_1 \pm b f_2$ ($a, b \le 3$) within 1 kHz | indicated, when under 5% of 200 random frequencies have any |
| 9 | hits of like drift within 0.5 MHz | indicated, when under 5% of the band's places have as many |
| 10 | the verdict | |

Check 6's chance is a Poisson tail,
$P(X \ge n) = 1 - e^{-\lambda}\sum_{j<n} \lambda^j/j!$. Checks 7 and 9 take
theirs from the session's own hits (`occupancy.py`). Without those, check 7
takes a Poisson chance from OFF drifts spread evenly over ±4 Hz/s (and calls
nothing under 0.1 Hz/s indicated), and check 9 is indicated at 10 times the
band's median hits a MHz, with no chance.

Check 7's measured chance counts zero-drift hits twice for a candidate at
exactly two drift steps, and so makes look-alikes seem likelier by chance
than they are (M01-R08 of [method-audits.md](method-audits.md)).

**Verdict**, first that applies: *interference* (any shown); *likely
interference* (any indicated); *unexplained, strong* (a hit in every ON look
and check 1 sound); *unexplained, weak*. Unexplained means that no check found
enough to call the candidate interference or likely interference; some may
have found what they call a possible coincidence. It is not confirmation: there is no observatory interference
database, other telescope or re-observation here.

### The ranking

$$\text{score} = \sum_i \min(4, -\log_{10} p_i)$$

over seven terms: OFF S/N, listed band, zero drift, recurrence, look-alikes,
relations, crowding. Candidates with nothing shown come first, then lower
scores, then higher S/N. The terms are of different kinds and not independent,
so the score is a heuristic, not a probability.

- **The listed-band term is still in the score,** though version 6 of the
  checks no longer counts a band toward the verdict. The ranking was made
  before version 6, and whether it should keep the term is not decided.
- **Check 1 is not in the score or the order.** It is shown beside the rank,
  as `ranking.py` says.

## Settings

| Setting | Value | Where |
|---|---|---|
| Cut; shadow hits from | 10; 5 | `searching.SNR_MIN`, `SHADOW_MIN` |
| Largest drift | 4 Hz/s | `searching.MAX_DRIFT` |
| Normalisation piece | 1,024 channels | `searching.BLOCK` |
| Kurtosis flag | 3 | `searching.SK_FLAG` |
| Lit level; wide over | 3; 8 channels | `searching.WIDE_LEVEL`, `WIDE_MIN` |
| Hits a look | 2,000 | `searching.MAX_HITS` |
| Summing | boxcar | `searching.METHOD` |
| ON track; OFF track | 5; 6 | `onoff.ON_MIN`, `OFF_MAX` |
| Random tracks a block (OFF veto rate) | 32 | `onoff.NULL_TRACKS` |
| Chance called small | 0.05 | `vetting.CHANCE_SMALL` |
| Score cap a term | 4 | `ranking.CAP` |

These are the sweep's. Each experiment in the report has its own cuts, given
with its result. The matched comparisons search a block once, and at each cut
tested make the hits under it shadow hits (`matched.our_events`). That is not
the same as searching again at that cut, since only a hit at the search's own
cut starts a re-sum. Measured on 12 blocks it is close: at 30, 786 false
candidates searched again against 785, and 433 planted signals both ways; at
8, 2,537 against 2,553, and 916 both ways (audits.md F9-03).
