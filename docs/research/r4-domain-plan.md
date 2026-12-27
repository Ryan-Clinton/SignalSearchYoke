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

## Whose planting decides (agreed with common, 23 Dec 2026)

The engine has no kind in which models write only a detector: a recovery is the model's `signal.py` and its
`detector.py`, with the gap counted on the model's own planting. So R4 uses the engine's reference planting, as
SungrazerYoke does. No engine change is needed.

| Setting | Value | Why |
|---|---|---|
| `REFERENCE` | `tools/research_r4_reference/signal.py`: `multibeam.plant` in one beam with each other beam's coma-lobe leak, the validation's kinds | the project's planting is the one the rule must find |
| `REFERENCE_GATE` | `"must_gap"` | a hypothesis counts only if its detector also shows a gap on the reference planting, at its own threshold and cut |
| `REPLICATE` | `()` | the independent version re-implements the model's own planting; the reference decides, so it is skipped (one model call less a hypothesis) |

The model's own `signal.py` stays: it is a source of kinds of sky signal the baseline drops, and its gap is
recorded. Nothing rests on it. If the models' own plantings turn out mostly noise, common will take a fixed-planting
kind to AIResearchYoke then.

The brief's wording on `signal.py`: "Plant a signal from the sky in one beam: what a transmitter at the field would
put in the beam that points at it, with what that beam's neighbours would pick up of it through their sidelobes (at
most the published coma lobe: 4% of its strength in an inner beam, 8% in an outer one, scaled by the beams' noise).
Choose a kind you think the project's rule throws away. Your detector is judged on this planting and, before anything
counts, on the project's own one-beam planting, which you do not see."

## Blocks

A block is one scan's block k of 3.5 MHz (1,048,576 fine channels), with all 13 beams' spectra (about 19 spectra a beam).
It is stored on disk once, under `data/multibeam_blocks/SCAN-k/`, as `beamNN.npy` (float32) and `block.json`: start times,
channels, which beams were in place, the recording machine of each beam's half of the band, day (MJD), target, file
addresses, sizes and server tags.

- **Size:** about 1 GB a block (13 x 19 x 1,048,576 x 4 bytes). Development needs two classes of 40 blocks, about
  80 GB in all. Free on 23 Dec 2026: 192 GB on C: (`/mnt/c`), 104 GB on WSL's own disk. The gate stores nothing (see
  below).
- **Where:** in the project folder, `data/multibeam_blocks/` on C:, if reads from WSL over `/mnt/c` are fast enough;
  otherwise on WSL's own disk. Reading 1 GB through `/mnt/c` (9p) is slow, and R5's workers have met ENOMEM and short
  reads there under memory pressure (WSL has 21 GB, about 6 free while R5 runs). Step 1 times the read of a block
  from both places, beside the fetch, and decides.
- **Memory:** a worker holds one block, its arrangements and plants: about 3 GB, so a job of two workers reserves mem:6, not R5's mem:3.
- **Fetch:** `multibeam.py` reads the archive's fine `.h5` files by range and keeps nothing. The adapter needs a
  separate step that writes each block once, so that the engine can fingerprint it.
- **Usable blocks only:** a block is fetched into the pool only if rule 1 of multibeam.md holds: all 13 beams there,
  in place, started together with the same channels and spectra, live, and no beam at the search's 2,000-hit limit.
  A block that fails is inconclusive, as in multibeam.md, and is recorded as such, never as empty sky.

## Classes

Two classes: **upper** and **lower** half of the band. They are recorded on different machines and carry different
interference: blc27 and beam 12 in the upper half, the 1321.366 MHz drifters in beams 11 and 13 in the lower. Both are
from multibeam.md's "Why beam 12", read from `multibeam/again/` against `multibeam-validation.json`. The blocks of a class are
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
The other three are its controls. The engine wants each control key to mean the same thing in every block, so the
keys are the transforms relative to the hidden one: "time", "frequency" and "both" are the block's drawn
arrangement then reversed, mirrored, or both. The four transforms form a group, so these three are always the other
three. The draw is seeded by the block's name, so it is the same in every run. Because the planted arrangement is itself sometimes reversed or mirrored, a rule
cannot learn "transformed means control" from drift signs or curvature.

The null they assume is the one the limit of 2 already assumes: a real scan holds no sky signal, so every unplanted
one-beam pass is counted against the rule. Whether these controls are kinder or harsher than real scans is measured,
not assumed:
- **The check:** the baseline's pass rate on the three control arrangements, against its rate on the same blocks as
  recorded and unplanted. The as-recorded rate is the 21 of 62 scans multibeam.md measured, on the blocks read there.
- **Where it applies:** this is done on the development scans only, before any held-out scan is fetched.
- **If they differ:** more than the counts allow, the arrangements are changed before any model is run.
- **What it checks:** the baseline only. The baseline is symmetric under these transforms, so its controls and its
  as-recorded blocks agree almost by construction. A model's rule that uses time order or the sign of frequency (a
  switch-on at a scan's start, say) can score its controls differently from real scans. The engine cannot see that.
  The held-out gate can, since it runs the rule on real scans as recorded.

**The block is the unit, not the run.** A rule that ignores time order and the sign of frequency gives nearly the same
scores on all four arrangements, so a block's three controls are close to one run counted three times. This domain
sets CONTROL_SPLIT to "block". `Engine.split` (engine.py, the 454d1e3 pin and v0.1.1 alike) then:
- sets the threshold from every control run of the even blocks;
- tests it on `r[0]`, one control run of each odd block, never more.

So the runs whose false rate is measured, and whose exact Poisson bounds are given, come from different blocks, one
each. In setting the threshold, a block's three near-copies weigh it three times. That moves the quantile that sets the
threshold only as much as weighing each block once would, and the bounds do not rest on it. Which control comes first
in `r[0]` is fixed by the adapter's order of the three. The planted arrangement is drawn at random, so `r[0]` is
whichever of the other three comes first, never chosen by score.

## Development pool and held-out scans

| Set | What | Use |
|---|---|---|
| Development | every scan of the 13 rule days, and of the 17 measurement days not held out (read or unread) | the engine's tests; models' rules are scored here |
| Held out | the unread scans of the other 17 measurement days (2,100 whole scans) | spent once a scan, on the project's gate, for a rule the engine has passed |

The figures, each from the project's own records, checked 23 Dec 2026 (this session holds R4):
- **Days:** 47 days in each half of the band hold scans of the survey's fields: `multibeam.whole_scans(1440)` and
  `(1280)`, which read `data/analysis/gaia_overlap/recordings.json.gz`, as multibeam.md line 218 says.
  - 13 of them made the rules: `multibeam.DEVELOPED_ON`, the same days as `days_left_out` in
    [multibeam-validation.json](../multibeam-validation.json).
  - The other 34 made the measurement: the validation file's 62 scans fall on 34 days, none of them a rule day.
  - So no unread day remains.
  - Whole scans, all 13 beams there: 3,035 on 43 days in the upper half and 3,144 on 45 days in the lower (the "43 to
    45 days" of multibeam.md). So 30 and 32 of the 34 measurement days have one; the validation took 30 and 32 scans.
- **Unread scans:** 4,460 whole 13-beam scans on the measurement days were not among the 62 (by half in the gate
  section). Multibeam.md's "about 5,000" counts scans with any beams.
- **Recurring interference:** interference returns from day to day, so a held-out scan on a day already read is worth
  less than one on a new day.
- **The split by day:** half of the 34 days (half of each half's 30 and 32 with whole scans), drawn at random and fixed in this file before any block is fetched, give
  the held-out scans. Their already-read scans move out of development, so that no rule is scored on a day it is then
  measured on.
- **The draw:** one scan a day and half-band, as the 62 were, fixed by address, size and server tag, then its blocks
  drawn from all of the band.
- **Spent once:** a held-out scan is read only when a rule reaches the gate, and is never reused for another rule.
- **Development may fetch unread scans of development days.** Those are the 13 rule days and the half of the
  measurement days not held out. The 13 rule days alone may not give 40 usable blocks a class once crowded blocks are
  set aside. There is room: 799 whole 13-beam scans on the rule days in the upper half and 803 in the lower (counted 23
  Dec 2026 by `multibeam.whole_scans`).

No hand-made R4 rule spends an unread scan until this plan is agreed.

## The gate, fixed before any held-out scan is read

Unread whole 13-beam scans on the measurement days, counted 23 Dec 2026:
- **Upper half:** 2,179, on 30 days, 5 to 176 a day (median 81).
- **Lower half:** 2,281, on 32 days, 4 to 177 a day (median 82).

**The held-out days, drawn 23 Dec 2026 before any fetch:** 17 of the 34 measurement days. The seed is
`int(SHA-256("r4-held-out-days"), 16)`, by `random.Random(seed).sample(sorted days of the 62 scans, 17)`:

    58263 58267 58285 58286 58297 58298 58304 58306 58325 58336 58343 58347 58348 58648 58657 58658 58661

| | Upper half (1440) | Lower half (1280) |
|---|---|---|
| Held-out days with whole scans | 15 | 16 |
| Unread whole scans on them (the gates' pool) | 1,028 | 1,072 |
| Read scans of these days, moved out of development | 15 | 16 |
| Unread whole scans on the other 17 days (development) | 1,151 | 1,209 |

- **One gate spends 62 scans:** 30 in the upper half and 32 in the lower, as the measurement that failed did. That is
  two a held-out day in each half, every held-out day in each gate. A day with fewer than two left gives what it has,
  and the shortfall is drawn from the other days, at most four a day.
- **Blocks:** three blocks a scan, drawn from all of the band, as `multibeam.py` now draws them for any later list.
- **The criterion is multibeam.md's, unchanged:**
  - at most 2 scans with a drifting pass that is neither tied nor in a beam in trouble;
  - 90% or more of the plain, level and curved signals found at 300 kept and untied.
- **Counting:** scans of one day share its interference, so the gate's result is reported by scan and by day. The
  "under 10% of scans at 95%" reading holds only for scans of different days. With two a day it is weaker, and the
  write-up says so.
- **Successive rules:** the nth rule to reach the gate draws gate n. Its seed is `SHA-256("r4-gate-" + n)` over the
  held-out scans not drawn by gates 1 to n-1, in each half apart. The held-out days and this rule are committed in
  this file before the first fetch, so every later gate's scans are fixed now, whatever rule reaches them.
- **Storage:** the gate reads its blocks by range from the archive as `multibeam.py` does, and keeps only the result.
  It adds nothing to the disk budget.
- **When the pool runs out:** a gate needs 30 and 32 scans. 1,028 and 1,072 give about 33 gates. No further gate is
  drawn once either half has fewer left than its gate needs. No unread day remains in the survey, so R4
  then stops on this survey: what passed and what failed is written up, and nothing is borrowed from development
  days.

## Plant strengths

The engine's ladder for this domain: 10, 15, 20, 30, 100 and 300, the strength a signal would have standing still
(constant power, as in multibeam.md). The kinds are the validation's: plain, level, curved, sent half the time, at the
beam's half-power edge, and five from one source. Each is planted in one beam at a random place, with each other
beam's leak drawn up to its coma lobe. `multibeam.plant` does the planting, so a model's rule never sees which beam or
where.

**The check, run 27 December 2026** (`tools/r4_arrangement_check.py`, engine 454d1e3; `arrangement_check.json` in the
blocks folder). These are the 20 development blocks of each class; a block passes in an arrangement when the baseline
makes any detection there:

| class | as recorded | time | frequency | both | smallest paired p (exact McNemar) |
|---|---|---|---|---|---|
| upper | 1 | 2 | 1 | 3 | 0.5 |
| lower | 4 | 3 | 3 | 5 | 1.0 |

No transform differs from "as recorded" by more than the counts allow (smallest p 0.5), so the arrangements stand.
The as-recorded rate here, 5 of 40, is lower than the 21 of 62 multibeam.md measured. The blocks are not the same: these
are usable blocks drawn from all of the band, where multibeam.md read blocks 11, 22 and 33. `ready()` passed after it.

## ready()

- Every block named by `blocks(cls)` is on disk, whole (sizes and fingerprints as recorded), and usable by rule 1.
- The held-out list and the day split are committed, and no held-out block is in the development pool.
- `multibeam.py`'s baseline and the planting run on one block and give the recorded answer.
- The arrangement check above has been run and recorded.
- Free disk and memory are enough for the class sizes asked (mem:6 a job).

## Order of work once agreed

1. The fetch step and `data/multibeam_blocks/`, development scans only; three blocks a class first, to measure fetch
   time, search time per arrangement and memory.
2. The adapter and domain (`tools/research_domain_r4.py`, `tools/research_adapter_r4.py`), with the engine's
   sandbox probes, run through the engine's seeds and the baseline alone.
   - The rule's own code (the one-beam verdict, the beams added, drift, ties) moves from `tools/multibeam.py` into a
     module of numpy, `searching` and `onoff` alone, which `multibeam.py` then imports unchanged in behaviour. Today
     it imports `requests` and the census modules, which the worker should not load.
   - The worker needs the compiled search (`quick_search`, numba) in the judge's environment, or a block's baseline
     takes the plain search's time: about 105 s for 13 beams compiled, measured in step 1.
3. The arrangement check. Then a first live cell, under common's go and the weekly stop, beside R5's cells.


## Step 1, measured (23 December 2026)

`tools/r4_fetch.py --per-class 3 --quick`, three development scans a half, one block each (cj `r4-fetch-dev3`):

| Block | Usable | Fetch | Search, 13 beams compiled | Save |
|---|---|---|---|---|
| upper G245.12+1.41-58354_11330-004 | yes | 40 s | 105 s | 3 s |
| upper G261.22+2.63-58373_71758-043 | yes | 27 s | 119 s | 3 s |
| upper G51.22-2.22-58305_48775-035 | yes | 32 s | 105 s | 3 s |
| lower G274.17+6.06-58664_26327-004 | no: beams 4, 8, 12, 13 at 2,000 hits | 29 s | 122 s | |
| lower G19.60-3.64-58269_67442-001 | yes | 30 s | 100 s | 3 s |
| lower G260.87+0.00-58338_07998-018 | yes | 27 s | 119 s | 3 s |

Every block has 19 spectra, so a block is 1.04 GB. Each takes about 2.5 minutes to fetch and search, so 20 usable blocks
a class take about 2 hours with spares.

**Reads** (`tools/r4_readtime.py`, in WSL):
- **Through `/mnt/c`:** one block read in 94 s, then 86 s again (about 11 MB/s). The second block then read short
  ("could only read 992 elements"), as R5's blocks have under memory pressure; WSL had 3 GB available.
- **On WSL's own disk:** 16.3 s and 16.8 s. Copying the block there took 84 s.

**So the blocks live on WSL's disk** (`~/ssy-r4-blocks`, or `SSY_R4_BLOCKS`). Later fetches write there directly.
- **Disk:** WSL's disk has 104 GB free, so development starts at 20 blocks a class (about 42 GB with spares), not 40.
  It grows only with room.
- **The baseline on one block** (`tools/r4_check_adapter.py`, upper G245.12+1.41):
  - about 2 minutes an arrangement;
  - no passes as recorded, nor in any of the three controls;
  - a reference trial at strength 30 took 5 minutes, and the baseline kept 8 of its 15 planted signals.

**The lower half's development blocks (27 December 2026).** One scan a development day gave 29 lower-half days and 17
usable blocks. One of them is a scan of 3 spectra. The domain lists only whole scans of 19 spectra, as the brief says,
which leaves 16. Development may fetch any unread scan of a development day (above), so once every day has given one,
`r4_fetch.py` takes a second scan a day, in the same order: the next in each day's order whose beams recorded together
(01b7f78). The first round is unchanged. Blocks of one day share its interference, so a second block of a day adds
less than a block of a new day; this is development, not the gate, whose draw is unchanged.
