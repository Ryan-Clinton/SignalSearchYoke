# The method beside BLISS's

What this search does differently from BLISS at commit `2b98afe`, why each
difference matters, and what the evidence supports. Checked on 1 December 2026
against this repository and BLISS's source as built here, and measured where
the source was not enough (`tools/bliss_flags.py`,
`tools/bliss_event_precision.py`). [method.md](method.md) is this search's
method and [method-turboseti.md](method-turboseti.md) the comparison with
turboSETI. Whether the comparison was fair is [audits.md](audits.md) 7; this
comparison is M03 of [method-audits.md](method-audits.md), and what in the
method is new is M04.

BLISS shares more with this search than turboSETI does: lines summed directly,
a box over the smear, spectral kurtosis, and events joined in frequency and
drift. None of those is this search's own.

## In a table

For Green Bank's fine files of 2017 (16 spectra of 18.25 s, 2.79 Hz
channels), BLISS as the comparison ran it: `bliss_find_hits`'s steps and
defaults on the GPU, the drift range changed to ±4 Hz/s.

| | This search | BLISS `2b98afe` |
|---|---|---|
| Drift sums | every line summed directly | the same |
| Drift step | 0.0102 Hz/s: one channel over the first to the last spectrum | the same (a multiple of it can be set) |
| Drifts summed | 783, to ±3.99 Hz/s | 785, to ±4.00 (2016: 762, from −4.00 to +3.99) |
| Where a hit can peak | every drift and channel searched | GPU: drifts **−3.93 to +3.94**, and not within 7 channels of the plane's lower edge or 6 of its upper (below) |
| Box over the smear | rounded up: 1 to 27 channels | rounded to the nearest: 1 to 26; the two differ at 354 of its 785 drifts |
| Bandpass | local medians (1,024 channels), each spectrum | the channeliser's response divided out |
| Noise | scaled MAD of the summed lines, by 1,024 channels, once for each box width | one standard deviation of the unflagged samples of the whole coarse channel, divided by √(16 × box) |
| Baseline of a line | median of the summed lines, by 1,024 channels | the mean of the same unflagged samples |
| Flags | kurtosis only, kept out of the noise; rejects nothing | kurtosis (0.25, 50) and sigma clip (5 rounds, 3 and 4 sigma), kept out of the noise |
| Hits | strongest line taken, blanked, neighbours summed again | a peak and every neighbouring cell above half the cut, in frequency and drift (distance 7) |
| Hits under the cut | shadow hits from 5 | none kept as hits |
| Hits dropped | none | zero drift; and any with **under 10% of its line's samples sigma-clipped** (both can be turned off) |
| Hits a look | at most 2,000 | no limit that can be set; the GPU's buffer holds one peak for each 49 cells of the plane (about 16 million here), unchecked |
| ON looks joined | pairs closest first, every hit of an event a pair with every other, within channels and drift steps | each hit in turn takes the nearest hit of each later look to any of its members, a distance under 50 |
| That distance | channels and steps, each over a tolerance | 0.01 × Hz + 10 × (drift difference / (d₁² + d₂²))²: at equal drift 5 kHz; at 2 Hz/s the drift hardly counts |
| ON evidence | a hit in one look, the track measured in the others (S/N 5) | hits in at least two looks |
| OFF test | a hit, shadow hits included, agreeing in frequency and drift; or S/N 6 along the track | any OFF hit within 50 of the event's hits on average |
| After the event | ten checks and a ranking | none |
| Zero drift | searched and kept | searched, dropped by the filter |
| GPU | no | CUDA; and a CPU backend |
| Curved drift | experimental, not production | no |

These are the two as configured here. The filters, the drift multiple and the
hit search's method are BLISS's options, so a difference there is one of
configuration, not of what BLISS can do.

## The differences that matter

### 1. Noise, and so what a cut means

BLISS takes one spread for a whole coarse channel and scales it by the number
of samples summed, which holds for independent, alike samples. This search
measures the spread of the sums, locally. So equal numbers are not equal
thresholds, here as with turboSETI, and turboSETI's calibration says nothing
about BLISS. **Not measured**: BLISS's S/N against this search's on the same
lone signals (M05).

### 2. The 10% rule

At S/N 10, BLISS's search finds a matching hit in all three ON looks for 2,859
planted signals that its filter then leaves without one in each (the largest
loss after the search itself). By drift: 215 under 0.15 Hz/s, 2,079 from there
to 2.378 and 565 above. A signal spread over many channels can be strong in
the sum while few of its samples reach 4 sigma, and that rule drops it. This
is the rule as it was designed, not a fault, and it is an option; the
counter's part in those losses is about 45 (section 3). What BLISS
recovers without it was not run (M05).

### 3. An 8-bit counter

A fault, found while checking this: BLISS counts a line's clipped samples in
an unsigned 8-bit integer, which wraps at 256. With 16 spectra a line has 256
samples from a box of 16 channels, 2.378 Hz/s in 2017 and 2019. A wrapped
count can fall under the 10%, and the filter then drops a hit it should keep.

**Reproduced** on the pinned GPU module (`bliss_flags.py synthetic`: lines of
known width with a known number of samples lit):

| Box | Samples | Flagged | BLISS counted | Filter |
|---|---|---|---|---|
| 16 | 256 | 255 | 255 | keeps |
| 16 | 256 | 256 | 0 | drops (S/N 324) |
| 18 | 288 | 284 | 28 | drops |
| 18 | 288 | 285 | 29 | keeps |
| 20 | 320 | 287 | 31 | drops |
| 20 | 320 | 320 | 64 | keeps |
| 24 | 384 | 256 | 0 | drops |
| 24 | 384 | 384 | 128 | keeps |

So only counts from 256 to 255 plus 10% of the line are hit, and more samples
flagged can be safe again: strong signals at some drifts, not all fast ones.

**On the comparison:** all 121 blocks of the 2017 comparison were run again
on the pinned module, and each repeats its published record exactly. Each
hit's flagged samples were then counted whole on BLISS's own mask
(`tools/bliss/flag_counts.py`) and the filter decided again on that count
(`tools/bliss_flags.py`; `data/analysis/bliss_flags.json`). The wrap had
changed the decision for 98 hits of planted blocks at S/N 5 (104 at 10; of
115,307 kept) and 3 or 4 of unplanted ones; none the other way.

| | As published | Counted whole |
|---|---|---|
| The hybrid's matched cut | 30 | 30 |
| Its false candidates a block, at every cut | as published | the same |
| The hybrid found at 30 | 4,048 | 4,069 (22 gained, 1 lost) |
| This search's 4,520 ahead by | 472, 3.55 points (2.61 to 4.56) | 451, 3.39 points (2.44 to 4.43) |
| Found by the hybrid only | 219 | 226 |
| Found at 30 from 2.378 to 3 Hz/s, of 830 | 71 | 88 |
| Found at 30 from 3 to 4 Hz/s, of 1,332 | 70 | 74 |
| Hits in all three ON looks after the filter, at 10 | 5,460 | 5,505 |
| BLISS's own event stage, found at 10 | 4,978 | 5,021 |
| Its false candidates a block at 10, 30 and 100 (the cuts measured) | 20.79, 19.70, 4.54 | 20.79, 19.70, 4.54 |

All 22 gained were planted at the strongest level (400) and drift from 2.54
to 3.23 Hz/s. So the counter cost BLISS a few strong, fast signals; the 10%
rule as designed costs far more (section 2). BLISS's own event stage still
reaches no matched cut: a cut is matched only if every higher cut is at most
0.1 a block, and at 100, the highest, it is 4.54. Its curve was measured again
at 10, 30 and 100 only, not at the other eight cuts. The published conclusion stands, and its numbers
move by 21 of 13,310. Report 1.13 is deposited and keeps them; the correction
is **planned** for its next version. Intervals are block bootstraps, 4,000
draws.

### 4. The plane's edges

On the GPU a cell can be a hit's peak only if its whole neighbourhood (7
below to 6 above, in drift and in frequency) lies on the plane, so nothing
peaks within 7 drifts of the bottom or 6 of the top, nor within 7 channels of
the plane's lower edge or 6 of its upper. The channels are those of a coarse
channel of about a million; the drifts matter more. 31 of the 13,310 planted signals of 2017 lie
past that by more than the ±0.05 Hz/s tolerance (2016: 23; 2019: 6). On the
synthetic lines, 44 of 54 were found where they are; the other 10 are at
3.98 Hz/s. The CPU finds all 54.

### 5. The CPU backend's filter

Three faults together: its drift integration counts another flag (the filter
roll-off's) under the sigma clip's name; its hit search reads the count at the
first cell of a hit, not its peak; and it wraps too. With that other flag
unset, every count is 0 and the filter drops every hit: 54 of 54 lines here,
and every hit of block 129's first look at S/N 5 and 10
(comparable.md step 11, where the cause was not known). The comparison used the GPU,
and the event port's check used the CPU without the filter, so neither is
touched by this.

### 6. Joining looks, and measuring them

BLISS takes hits; this search goes back to the spectra for a look without
one, and for each OFF look. That keeps signals that fall under the cut in a
look, and it also rejects: of 28 signals BLISS finds at 10 and this search
raises no candidate for, 17 were lost to low OFF evidence along the track
(comparable.md step 11).

BLISS's distance is loose where hits are crowded, and one member near is
enough; this search needs every pair. That can also split a real signal whose
hits are measured far apart. Neither is better everywhere.

On the same hits at 30, BLISS's event stage against this search's test: 1,610
against 85 (block 35) and 2,627 against 205 (block 129), chosen for their
false candidates; **13 against 18** over eight blocks chosen beforehand. So
the large difference is shown on two crowded blocks only.

## The hybrid is not an ablation

"BLISS's hits, this search's cadence test" (4,048) is a working combination.
Against BLISS it changes, all at once: the hits are grouped once at S/N 5
instead of at each cut (a hit grows to half the cut, so grouping changes);
those under the cut become shadow hits, which BLISS has none of; the boxes are
this search's; the test is this search's; and looks are measured in spectra
normalised this search's way. So its difference from BLISS is not the event
stage's, and its difference from this search (4,520) is the detectors' with
their S/N scales, filters and grouping. The same-hit control holds the hit
list and changes the test, with the direct measurements in it.

## The port of the event stage

`tools/bliss/bliss_events.py` follows `event_search.cpp`. Read again:

- **Precision:** BLISS's distance is worked out in doubles with the weights
  and eps held as floats, returned as a float, and compared with 50 as one.
  The port is in doubles. The two can part wherever rounding to a float
  matters: at 50 (a pair 4,999.99998 Hz apart matches in the port and not in
  BLISS), and at any distance where two hits are equal as floats and not as
  doubles, where BLISS keeps the first and the port the nearer (10.0000001
  and 10.0; both tested).
  Measured with BLISS's arithmetic beside it
  (`tools/bliss_event_precision.py`): blocks 35, 129, 49 and 139 at cuts 10
  and 30, each over the 20 choices of ON looks in the fixed order and three
  seeded ones, 640 cases in all: the same events in every case, 57,321 of
  them, every member hit the same. The difference is real and did not touch
  those cases; it is not shown absent on every input.
- **The cache** left out: it returns a pair's distance whichever way round it
  is asked, and the distance is not symmetric when durations differ. Every
  pair is asked one way only (earlier ON look first, OFF hit first; tested),
  so leaving it out changes nothing.
- **Durations:** the second hit's is used for both ends, in both.
- **What the checks showed:** against BLISS's own stage, 28 segment cases and
  68 events, all the same. The array version against the line-for-line one was
  said to be checked on 600 random cadences; those held 8 events, in 2 of the
  600, because the OFF hits veto nearly all. `tests/test_bliss_events.py` now
  asks it on cadences that keep events.
- **Not shown:** a full crowded block against BLISS's own stage, which does
  not fit in memory. So the port is not shown equal on every input.

Hit order changes which hits make up an event (measured in step 11; the
counts hardly move).

## What the evidence supports

| Claim | Verdict |
|---|---|
| A different way of estimating noise, taking hits, joining looks and testing OFF looks | supported (the code) |
| Smear compensation as a difference | no: both have it |
| Rounding the box up is better | not measured (M05) |
| More planted signals found than BLISS's hits through this search's test, at the cut set by false rate | supported for one session; with the counter's fault taken out, 4,520 against 4,069, not 4,048 (above) |
| BLISS as published can't reach 0.1 false a block | supported at the cuts tested, one session, this configuration |
| Better cadence logic in general | no: shown on two crowded blocks, not on the eight others |
| Faster | not shown; no benchmark was made |
| Better than BLISS in general | not shown: one session, one telescope, one configuration |

## In one paragraph, for the paper (proposed)

> Like BLISS, SignalSearchYoke sums straight drift lines directly over a
> drift-dependent width. It differs in measuring the noise of the sums
> locally, taking hits strongest first with blanking, keeping hits under the
> cut, joining ON hits only where every pair agrees, and measuring the spectra
> along a candidate's track in ON and OFF looks. On one 2017 Green Bank
> session, with BLISS run in one configuration, these gave a different balance
> of signals found and false candidates, most of all in crowded bands. They
> do not show an advantage over BLISS in general.

## For M05 (not run)

- BLISS's hits with the 10% rule off, and with zero drift kept.
- Its S/N against this search's on lone signals, by drift and crowding.
- The box rounded up against to the nearest, nothing else changed.
- One change at a time between BLISS and the hybrid: grouping at the cut
  against at 5; with and without shadow hits; with and without direct
  measurement.
- A second session with BLISS (its 2019 run was blocked by the adapter's
  layout, since made general).

## The fixes proposed

Three patches on BLISS `2b98afe`, each on its own, for review; **nothing has
been sent to BLISS's authors**, and the published comparison keeps the pinned
module.

- `tools/bliss/bliss_cpu_sigma_clip_flag.patch`: the CPU and `bland` drift
  integrations count the sigma clip's flag, not the filter roll-off's, under
  its name.
- `tools/bliss/bliss_cpu_peak_counts.patch`: the CPU hit search reads a hit's
  counts at its peak, not at the first cell it reached.
- `tools/bliss/bliss_exact_hit_counts.patch`: `hit_search` counts each hit's
  flagged samples again, whole, along its line on the mask (the same offsets
  and box as the kernels), and a hit's counts are 32-bit. The plane's counts
  stay 8-bit (wider ones would add 2.5 GB to a plane that already fills the
  GTX 1080's memory), but no hit's count comes from them, on any backend, so
  every filter, minimum or maximum, has its configured meaning. Hits are few,
  so the cost is the mask copied to the host once a coarse channel.

An earlier version held counts at 255 and let a count held there meet a
larger minimum. That is right for the 10% default here, and wrong in general:
at 80% of a 416-sample line the filter needs 333, and it would have kept 255,
297 or 298; a maximum over 255 could not be tested at all. It is withdrawn.

Built with all three and checked (`tools/bliss/flag_patch_check.py`, which
refuses a module that is not 2b98afe with exactly these patches, built after
them, and fails on any difference): on the GPU and the CPU, on the synthetic
lines as the comparison flags them and on the same lines 1,000 over the mean
(strong enough to be flagged for high kurtosis at the comparison's 50; low
kurtosis off there, as with both on the whole mask is flagged), every hit's
count of each of the three flags is the whole
count of its line, and seven filters (the defaults; minimums of 10% and 80%
on the sigma clip and high kurtosis; maximums of 10% and 80% on low
kurtosis; all three at 50%) keep exactly what they keep on the whole counts.
Counts over 255 were there for every flag (sigma clip 30 to 38 hits, high
kurtosis 32 and 38, low kurtosis 27 on the GPU), and on the same hits a
wrapped count would have kept a different set under nearly every filter (5 to
38 hits). Each patch applies to 2b98afe on its own; the check refuses the
pinned module and writes nothing.

## Sources

BLISS `2b98afe`: `integrate_drifts.cpp`, `protohit_search.cpp`,
`hit_search.cpp`, `filter_hits.cpp`, `event_search.cpp`, the CPU and CUDA
kernels of drift integration and connected components, `sigmaclip.cpp`,
`noise_estimate.cpp`, `bliss_find_hits.cpp`.
