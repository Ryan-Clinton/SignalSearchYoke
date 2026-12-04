# The problem: a cadence test that keeps weak signals and rejects crowded interference

This is the brief every candidate request opens with (`tools/evolve.py`).
It is written for a model asked to write a new cadence test.

## The data

Breakthrough Listen's Green Bank observations: a **cadence** is six
five-minute looks, ON, OFF, ON, OFF, ON, OFF, the telescope alternating
between a target star and a nearby point of sky. Each look is 16 spectra,
18.25 s apart, of about a million channels of 2.79 Hz each, one 2.93 MHz
block at a time. A signal from the target is in the three ON looks only,
drifting linearly in frequency (up to ±4 Hz/s) because of the Earth's and
the transmitter's motion. Interference from Earth is usually in OFF looks
as well, but not always strongly enough to be seen there.

## What is fixed

The detector (`searching.py`) is fixed. In every look it has found the
straight drifting lines at S/N 5 or more, as **hits**. A candidate test is
given those hits; it may also measure power anywhere in the look's
normalised spectra (`look.flat`, 16 × channels, float32), for example along
a projected track (`look.best_track`, `look.track_snr`, `look.sums`). An
event does not need a hit in any look: a signal found only by combining the
six looks counts as well as one found from hits.

## What a candidate is

A Python file defining `judge(looks)`. `looks` is a list of six
`onoff.Look` objects in position order (0, 2, 4 are ON), their start times
in time order. Each has:

- `hits`: a list of dicts with `frequency_mhz` (at the look's start),
  `drift_hz_s`, `snr`, `channel`, `box_channels`, `width_channels`, `wide`,
  and `shadow` (True when its S/N is under the cut being tested);
- `tstart` (MJD), `fch1`, `foff` (MHz a channel), `tsamp`, `n_t`, `n_f`,
  `position`, `on`, `step` (one drift step, Hz/s), and the methods
  `channel(f_mhz)`, `k(drift)`, `box(k)`, `sums`, `sums_many`, `track_snr`,
  `best_track(start_channel, drift_hz_s, f_tol_channels, d_tol_steps)`,
  which returns (S/N, start channel, drift) of the best line within the
  tolerances, against the same line at offsets either side.

It returns a list of events, one dict each, with:

- `label`: "candidate" for a signal judged to be from the target; anything
  else ("interference", "unconfirmed") is not counted;
- `frequency_mhz` and `drift_hz_s`: where the signal is, its frequency at
  the start of the look at `seed_position` (position 0 if it gives none);
- `seed_position`;
- `matches` (optional): six entries, the index of the event's hit in each
  look's `hits`, or None. Used only for the second count below.

The production test (`onoff.py`, given in full below) is the baseline.
`from onoff import judge` scores it; a candidate may import `onoff` and
reuse or replace any part.

Each call runs on its own, in a process made for it: nothing kept from one
call is there at the next, there are no files and no network, and a call
has 120 s and 6 GB.

## How it is scored

On 120 blocks held on disk, 60 from a session of light interference (2017)
and 60 from a crowded one (2016), each with 1, 3, 10 or 30 planted signals
in the ON looks only, at frequencies, drifts and strengths the candidate is
not told:

1. **False candidates**: every wrong choice of three ON looks (19 of
   them), and the true choice on the looks without planted signals; an
   event there is noise or interference. Counted per block, distinct within
   3 kHz, weighted by how common crowded blocks are.
2. **The cut**: the test is run with hits under each cut (8 to 100) made
   shadow hits. The matched cut is the lowest from which the false rate,
   of the wrong choices and of the true choice alike, stays at 0.1 a block
   or under at every higher cut.
3. **Recovery**: at that cut, planted signals with a candidate event within
   6 Hz and 0.05 Hz/s of them. A match the unplanted block already had does
   not count. Every wrong event on the planted looks is taken off: one event
   near each planted signal is allowed, and every other event there (a
   second guess at the same signal, an event near no signal) that the
   unplanted block did not have counts against it. Many guesses per signal
   cost what they gain.

A session with no matched cut scores no recovery. The ranking is: sessions
matched, then the mean share recovered (less the wrong planted-look
events), then the lowest false rate reached.
A second count is reported beside it, not ranked: the production test's
rules (an event's strongest ON hit above the cut, its ON hits within the
production matching distance, each ON look without a hit showing the track
at S/N 5 when the scorer measures it), with recovery in all three ON looks.

A candidate is scored on 20 blocks first, and on all 120 if it is close to
the production test there or if it is a new idea (an explore request). It is compared with the production test and a
two-ON-hit control on the same blocks.

## What is known

- The production test reaches the matched rate in 2017 and recovers more
  planted signals there than turboSETI or BLISS. In 2016 it reaches no
  matched cut: 39.1 false candidates a block at S/N 30.
- Of those 2016 false candidates, **3,409 of 3,938 are one ON hit with the
  other two ON looks measured along the track** above ON_MIN (5). Requiring
  two ON hits would remove 86% of them at S/N 30 for 11% of the planted
  signals found there.
- In the crowded 2016 blocks, the OFF looks hold related hits (within
  3 kHz, drifting alike) that the OFF test does not connect to the event.
- A measured track's S/N is the best over many tries: it is not a
  single-trial S/N, and more tries find more chance lines.

## Rules

- Write for the problem, not for these 120 blocks: the best candidates are
  tested once, at the end, on blocks none of this has seen.
- No reading of files, no processes, no network: only the imports listed.
  Nothing carries over between calls.
- Say what is new in the idea and what is already known, and if you do not
  know whether it is published, say so.
- A change that only moves a threshold is worth knowing, but call it that.
