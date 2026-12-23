# R4 as a research-engine domain: plan

Written 23 December 2026, before any code, for common's research coordinator to agree (step signalsearchyoke-b0).
R4 in [next-work.md](../next-work.md): can Parkes' 13 beams tell a sky signal from interference? Three hand-made
one-beam rules have failed or fallen short against the limit of 2 scans ([multibeam.md](../multibeam.md)): 21 scans,
then 13, then 6 with the recurring-frequency rule. Each was tuned on scans already read. This plan makes the rule
something models propose and the engine tests, with the limit, the plants and the held-out scans kept by the project.
The facts of the scans are for the session that holds R4 to check.

## What the domain is

| Part | R4 domain |
|---|---|
| Detector | a model's rule that scores each pass (a hit in some beam) for being in one beam only; the block's score list is its passes' scores |
| Baseline | `tools/multibeam.py`'s current rule as it stands: one beam against each other beam and the 12 others added, two channels of drift, the ties, beams in trouble; its pass scores are the passes' SNR in their own beam |
| Truth | signals planted in one beam with each other beam's coma-lobe leak, by `multibeam.plant` (constant power) |
| Gate on the held-out scans | the project's, outside the engine: at most 2 scans with a drifting pass that nothing ties, and 90% of plain, level and curved signals at 300 kept |

The engine's own question is the one it asks of R5: does the model's rule find planted one-beam signals that the
baseline misses, each thresholded for the same target false rate? A rule that passes that is then put to the project's
gate on held-out scans, once. Models never see the gate's result before they propose.

## Blocks

A block is one scan's block k of 3.5 MHz (1,048,576 fine channels), with all 13 beams' spectra (about 19 spectra a beam).
It is stored on disk once, under `data/multibeam_blocks/SCAN-k/`, as `beamNN.npy` (float32) and `block.json`: start times,
channels, which beams were in place, the recording machine of each beam's half of the band, day (MJD), target, file
addresses, sizes and server tags.

- **Size:** about 1 GB a block (13 x 19 x 1,048,576 x 4 bytes); 40 blocks a class is about 80 GB. 213 GB is free.
- **Memory:** a worker holds one block, its arrangements and plants: about 3 GB, so a job of two workers reserves mem:6, not R5's mem:3.
- **Fetch:** `multibeam.py` reads the archive's fine `.h5` files by range and keeps nothing. The adapter needs a
  separate step that writes each block once, so that the engine can fingerprint it.
- **Usable blocks only:** a block is fetched into the pool only if rule 1 of multibeam.md holds: all 13 beams there,
  in place, started together with the same channels and spectra, live, and no beam at the search's 2,000-hit limit.
  A block that fails is inconclusive, as in multibeam.md, and is recorded as such, never as empty sky.

## Classes

Two classes: **upper** and **lower** half of the band. They are recorded on different machines and carry different
interference: blc27 and beam 12 in the upper half, the 1321.366 MHz drifters in the lower. The blocks of a class are
drawn from all of the band, not blocks 11, 22 and 33 only.

## Controls: the arrangements

The engine sets each threshold from control arrangements of a block that hold no true signal. A shift in time between
beams would not do, for two reasons:
- A true one-beam signal stays one-beam whatever is shifted, so the shift does not remove it.
- The shift breaks up interference that reaches every beam at once, so each arrangement turns it into one-beam passes,
  as common pointed out. Thresholds set on that would be harsher than real scans.

The arrangements are instead four transforms applied to all 13 beams together:

1. as recorded;
2. reversed in time;
3. mirrored in frequency within the block;
4. both.

Interference that reaches every beam reaches them all in every arrangement, and each beam keeps its own neighbours.
For each block, one of the four is drawn at random, hidden from the detector, and the planted signals go in that one.
The other three are its controls. Because the planted arrangement is itself sometimes reversed or mirrored, a rule
cannot learn "transformed means control" from drift signs or curvature.

The null they assume is the one the limit of 2 already assumes: a real scan holds no sky signal, so every unplanted
one-beam pass is counted against the rule. Whether these controls are kinder or harsher than real scans is measured,
not assumed:
- **The check:** the baseline's pass rate on the three control arrangements, against its rate on the same blocks as
  recorded and unplanted. The as-recorded rate is the 21 of 62 scans multibeam.md measured, on the blocks read there.
- **Where it applies:** this is done on the development scans only, before any held-out scan is fetched.
- **If they differ:** more than the counts allow, the arrangements are changed before any model is run.

## Development pool and held-out scans

| Set | What | Use |
|---|---|---|
| Development | the 13 days the rules were made from, and the 62 scans already read on the other 34 days | the engine's tests; models' rules are scored here |
| Held out | unread scans of the 34 measurement days (about 5,000), drawn by day | spent once, on the project's gate, for a rule the engine has passed |

Facts to be checked by the session that holds R4:
- **Days:** no unread day remains. 47 days in each half of the band: 13 made the rules, 34 made the measurement.
- **Recurring interference:** interference returns from day to day, so a held-out scan on a day already read is worth
  less than one on a new day.
- **The split by day:** half of the 34 days, drawn at random and fixed in this file before any block is fetched, give
  the held-out scans. Their already-read scans move out of development, so that no rule is scored on a day it is then
  measured on.
- **The draw:** one scan a day and half-band, as the 62 were, fixed by address, size and server tag, then its blocks
  drawn from all of the band.
- **Spent once:** a held-out scan is fetched only when a rule reaches the gate, and is never reused for another rule.

No hand-made R4 rule spends an unread scan until this plan is agreed.

## Plant strengths

The engine's ladder for this domain: 10, 15, 20, 30, 100 and 300, the strength a signal would have standing still
(constant power, as in multibeam.md). The kinds are the validation's: plain, level, curved, sent half the time, at the
beam's half-power edge, and five from one source. Each is planted in one beam at a random place, with each other
beam's leak drawn up to its coma lobe. `multibeam.plant` does the planting, so a model's rule never sees which beam or
where.

## ready()

- Every block named by `blocks(cls)` is on disk, whole (sizes and fingerprints as recorded), and usable by rule 1.
- The held-out list and the day split are committed, and no held-out block is in the development pool.
- `multibeam.py`'s baseline and the planting run on one block and give the recorded answer.
- The arrangement check above has been run and recorded.
- Free disk and memory are enough for the class sizes asked (mem:6 a job).

## Order of work once agreed

1. The fetch step and `data/multibeam_blocks/`, development scans only; three blocks a class first, to measure fetch
   time, search time per arrangement and memory.
2. The adapter and domain (`tools/research_domain_r4.py`), with the engine's sandbox probes, run through the engine's
   seeds and the baseline alone.
3. The arrangement check. Then a first live cell, under common's go and the weekly stop, beside R5's cells.
