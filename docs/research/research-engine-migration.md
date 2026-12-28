# Moving the exploration engine to common's research engine

Written 4 December 2026. The exploration engine ([exploration-engine.md](exploration-engine.md),
`tools/explore.py`) was made general in Ryan's `common` repository the same day: `~/common/research`, one
engine any project can use, with a domain and an adapter of the project's own. Common's `MIGRATING.md` plans
the move in seven steps. This page records steps 1 and 2: SignalSearchYoke's domain and adapter, the check that
its baseline is the old pipeline, and common's sandbox probes run on this project's data. Nothing has been run
through the new engine yet (step 3), and the old engine, its seeds and its records (`data/explore`) are left as
they are.

**Common pinned at `9ec0f27` (4 Dec 2026, "Research worker refuses a held-out block itself").** Everything below
was built and checked against that commit, with nothing uncommitted in common's research folder. Every block a
stage stores records the commit it ran on (`provenance.common`), so a run on another commit shows.

## What was built

| File | What it is |
|---|---|
| `tools/research_domain.py` | the domain: blocks, classes, held-out blocks, settings, the words of the brief |
| `tools/research_adapter.py` | the adapter, run inside the engine's sandboxed worker: a block's arrays, controls, view, planting, hits and baseline |
| `tools/research_seeds/` | the four seeds, copied from `tools/explore_seeds` with their record kind renamed ("signal" is "recovery" in common); code unchanged |
| `tools/research_equivalence.py` | the check that the adapter's baseline is the old pipeline at each of its cuts |
| `tests/test_research_engine.py`, `tests/research_probe_run.py` | the domain's and adapter's tests, and common's sandbox probes on a real block |

- **A block** is one cached six-look ON/OFF block of one coarse channel (`data/discovery/blocks/TARGET-NNN`, the
  discovery scorer's cache): the six looks' raw spectra with the receiver's spike blanked, their headers and the
  production search's hits on them (`block.json`). Classes: clean (every session's clean development blocks) and
  crowded (HIP 17147's crowded development blocks), in plan order, as `explore.cached_blocks` gives them.
- **Controls** are the old engine's four wrong choices of three ON looks, each arranged ON, OFF, ON, OFF, ON, OFF.
  Every arrangement, the true one too, gets the cadence's start times in order, as `explore.py` does, so the view
  carries nothing that says which arrangement is true. The view is the old engine's list of six look dicts, so a
  hypothesis written for the old engine runs unchanged.
- **Planting and hits** are the old worker's: `plant(looks, rng, strength)` on copies of the looks in the true
  arrangement; what it says it planted is checked as the old worker checked it (1-50 items, each a frequency or a
  band of at most 100 kHz); a detection hits a planted signal when its frequency lies in the band, 6 Hz either
  side of a single frequency. The planting seed is the old engine's: the domain's `block_key` is `TARGET:K`, so
  `hypothesis:block:strength` is the string `explore._seed_of` hashed.
- **The baseline** is the production search (`searching.search`) on every changed look and the production
  cadence test (`onoff.judge`) on the six, as `explore_worker.conventional` runs them, at each of the old cuts
  (10, 9, 8, 7, 6). It returns scored candidates; how they are scored is the next section.
- **Where results go:** `OUT` is `data/explore_common/`. Nothing writes to `data/explore` or its register.
  `DEPENDS` names `searching.py` and `onoff.py`, so a change to either reruns stored results.
- **Held-out blocks:** `held_out` refuses every block that is not a folder of the discovery scorer's development
  plan (`data/discovery/plan.json`), and every block of a sealed plan (`data/discovery/sealed_plan.json`, the
  blocks kept for `discovery.py final`; none is chosen yet). The sealed blocks would share the development
  blocks' folder, so this is decided by the plans, not by the path. `data/discovery/secret.json` and each
  block's hidden-seed planting (`planting_secret.json`) are never read by the adapter and cannot be reached
  from the sandbox (the probes below). A block's fingerprint is its `block.json` and six looks only, so the
  scorer's planting files written beside them change nothing.
- **Settings closest to the old engine:** `CONTROL_SPLIT = "arrangement"`, `FALSE_RATE_GATE = "record"` (the old
  engine recorded its false rates and gated nothing on them), `PUBLISH` off. `REQUIRED`, `REPLICATE` and `SEARCH`
  are left at the engine's defaults, which are what the old engine did: a gap required in clean blocks before
  anything goes further, the independent version tested on clean blocks, a search only where a gap showed.
  Strengths, `TEST_BLOCKS` (10), the rate (0.1), the gap's 0.5 and 0.2, and the limits (120 s and 6 GB a call,
  an hour a trial) are the old engine's. The project's own settings are step 4, with Ryan.
- **Where it runs:** the engine runs inside WSL on the judge's Python (`~/.venvs/ssy-judge/bin/python`, Python
  3.14, numpy), with `SANDBOX = "unshare"`, the setting common's tests cover. `SANDBOX = "wsl:Ubuntu-26.04"` from
  Windows was tried and does not work on this PC at this commit: the engine runs the WSL interpreter's path on
  Windows to record its version (`Engine.runtime`, a FileNotFoundError), `wsl.exe` prints its own warning about
  the S: drive on the worker's output (the worker's first answer is then not JSON), and common's commit cannot
  be read through the `\\wsl.localhost` path (provenance would say none). Common was told; none of it matters
  when the engine runs inside WSL.

    wsl -d Ubuntu-26.04 -- ~/.venvs/ssy-judge/bin/python ~/common/research/engine.py \
        --domain /mnt/c/Projects/SignalSearchYoke/tools/research_domain.py register

## The baseline is the pipeline at each of its cuts

The engine cuts the baseline's scored candidates at a false rate it sets itself. The old engine ran its
pipeline at a fixed list of cuts (10, 9, 8, 7, 6: an ON hit under the cut is a shadow hit, and the cadence test
groups the hits above it into events). A stricter cut is not a filter of a looser one: with fewer hits the
cadence test can group them differently. So the baseline had to be shown to give, cut at each of those cuts,
the pipeline's own candidates at that cut.

**The score:** the adapter runs the cadence test at all five cuts and scores each distinct candidate (its
frequency and drift) by the highest cut at which the test gives it. Candidates with a score of c or more are
exactly the test's candidates at c whenever a candidate at a stricter cut is still one at every looser cut.
Where that failed, no single score could reproduce the pipeline, and the check below would show it. Since the
engine's cut is always one control run's highest score, cutting strictly over it keeps the pipeline's
candidates at the next cut up; with no control candidates at all it keeps the pipeline at 6, the old engine's
"lowest cut tried".

**The check** (`tools/research_equivalence.py`, results in `data/explore_common/equivalence.json`, 4 Dec 2026):
four development blocks, two clean (KIC 8462852 blocks 17 and 32) and two crowded (HIP 17147 blocks 3 and
12). On each: the plain looks in the true arrangement, the four control arrangements, and five planted trials,
each with the old engine's seed for that block: the textbook tone at strengths 19 and 75, the flat band at 300,
the edge tone at 75, and a planting of the check's own, 20 textbook tones at S/N 5 to 14, where the cuts give
different answers. The old pipeline's side is the old worker's code copied into the check (its true
arrangement with the files' own start times, its controls with them in order), computed apart from the adapter.

| | comparisons | equal |
|---|---|---|
| candidates at each cut (40 cases, 5 cuts) | 200 | 200 |
| each planted signal's verdict at each cut, as the old engine counted it (20 trials, 5 cuts) | 100 | 100 |

The near-cut plantings found by the old pipeline, at cuts 10, 9, 8, 7, 6, out of 20 a block: 1, 3, 7, 9, 9
(KIC block 17); 0, 2, 4, 7, 12 (KIC 32); 5, 8, 11, 16, 17 (HIP 3); 1, 1, 3, 6, 11 (HIP 12): 7, 14, 25, 38 and
49 of 80. The adapter's scores gave the same signals at every cut, and the same candidates, the ones near no
planted signal included. The textbook tone at 19 in KIC block 32 is found at 9 and below but not at 10, and
that matched too. Every block's files hold their looks in time order, so the old worker's own start times and
the ordered ones are the same.

What this does not show: the plain looks and the control arrangements of these four blocks have no candidate
at any cut, so regrouping was tested on planted looks only, and in none of the 40 cases did a stricter cut
give a candidate a looser one lost. A second score, the candidates at cut 6 scored by their strongest hit's
S/N, also matched everywhere here; it is not used because nothing makes it exact, where the level score is
exact whenever the cuts nest. The route taken is therefore the baseline as scored candidates; a kind of
record of the project's own running the pipeline at its own cuts (`EXPERIMENTS`) was not needed. Step 3, the
seeds through both engines on ten blocks a class, is where a block on which the cuts do not nest would show.
Four blocks took 37 minutes on a busy machine.

## Common's sandbox probes, on this project's data

`tests/test_research_engine.py` ports common's `test_sandbox_*` probes to this project: the engine started
inside WSL (`tests/research_probe_run.py`) on SignalSearchYoke's domain, a sandboxed worker on a real cached
block (KIC 8462852 block 17), the guard bypassed on purpose so the sandbox holds alone. All hold (4 Dec 2026,
15 tests including the domain's and adapter's own, about 2.5 minutes):

| Probe | Code run | What it found |
|---|---|---|
| files hidden, environment empty | a detector, true and a control arrangement | /home, /mnt, /root, /tmp, /run, /srv, /opt, /var/tmp, /dev/shm empty (but for mount's own empty /run/mount); at most 2 variables; working directory / |
| unmount | a detector calling umount2 through ctypes | refused for /mnt, /home and /tmp; still empty after |
| writes | a detector | none to /var/tmp, /dev/shm, /tmp, /, /etc, /usr, the repo's data folder or the block's folder |
| fork, network | a detector | fork refused; a TCP connect refused |
| other processes | a detector reading every /proc/PID/environ and mem | none readable |
| secret.json unreachable | a detector and a signal | `data/discovery/secret.json`, the block's `planting_secret.json`, `block.json` and a look, directly and through every /proc/PID/root and cwd: none readable |
| memory: truth, plain data, control flag | a detector searching its objects and its whole memory, on the true arrangement, two controls and a planted trial (the textbook tone at 75, three looks changed) | no other copy of the looks, no request or control flag, no planted truth, none of the block's hits, neither a secret put in the launching environment nor the block's name; over 300 MB of its own memory read |
| a forged answer | a detector printing an answer | the engine read the real one |
| a held-out block | a block not in the development plan | the worker refused it |

Run unsandboxed (`SANDBOX = "none"`), the same reading probe saw the home and drive folders, read the secret
and block files through 190 paths and read 48 other processes' files: the probes can fail.

## Step 3, the small comparison (5 December 2026)

Common pinned at `b8ec42f` ("a project's own kind can ask a stream in order", FORMAT 3), in a worktree of its own
(`~/common-b8ec42f`), so common's own checkout is not touched. Our engine tests and common's sandbox probes pass
on it (15 tests; `SSY_COMMON` points the tests at the worktree).

**The old side is not rerun.** It is the old engine's seed run of 4-5 December (commit `fdd909e`, `tested_by`
`8791290ed7579de3`). Its stored stages (`data/explore/hypotheses/*/stages/`) keep every block's raw results. The
720 look arrays it read were hashed during the run (`data/explore/look-arrays-during-seed-run.sha256`). They
hashed the same after it, and none was written after the run began.

**The new side:** `engine.py seed --blocks 3 --no-search` under cj, writing only to
`data/explore_common_small/`. It ran all four seeds on the first three blocks of each class in plan order:
KIC 8462852 blocks 17, 32 and 39, and HIP 17147 blocks 3, 12 and 22. That is every strength, with SCREEN off,
`CONTROL_SPLIT = "arrangement"` and `FALSE_RATE_GATE = "record"`. It took 2 h 20 min.

**Block by block** (`tools/research_compare.py`), every one of the 18 seed-block pairs, both engines:

| Compared | Same | Different |
|---|---|---|
| the detector's score on each control arrangement | 18 blocks | 0 |
| the detector's scores on the plain looks | 18 blocks | 0 |
| the pipeline's candidates on each control, at each of the cuts 10 to 6 | 360 | 0 |
| the pipeline's candidates on the plain looks, at each cut | 90 | 0 |
| the looks each planting changed, and how many signals it planted | 108 + 108 | 0 |
| the detector's score on each planted signal | 108 | 0 |
| whether the pipeline found each planted signal, at each cut | 540 | 0 |

**Stage by stage** (`tools/research_compare_stages.py`): the old engine's rules on its own stored results for
the same three blocks, against common's stage record:

| Seed, class | Outcome and gap | Shares at every strength | Threshold, old rule / common | Pipeline cut, old rule / common |
|---|---|---|---|---|
| edge tone, clean | gap at 19, 75, 300, both | same | 0.432 / 0.058 | 9 / none (all candidates) |
| edge tone, crowded | gap at 19, 75, 300, both | same | 0.221 / 0.020 | 6 (lowest tried) / none |
| flat band, clean | gap at 75, 300, both | same | 38.33 / 38.33 | 9 / none |
| flat band, crowded | no gap, both | same | 918.0 / 918.0 | 6 (lowest tried) / none |
| noise only, clean | no gap, both | same | 38.33 / 38.33 | 9 / none |
| textbook tone, clean | no gap, both | same | 1.150 / 0.873 | 9 / none |

Every difference, with its cause:

- **The threshold.** Common sets it on the even control runs of each block and tests it on the odd ones. The old
  engine set it on all four. With three blocks, at most 0.1 of the runs may pass, which is none, so the threshold
  is the highest control score: of the six even runs in common, of all twelve in the old engine. Where that
  highest score is an odd run (edge tone, textbook tone), common's threshold is lower. It is exactly the even
  runs' highest in every row, checked. Where the highest is an even run (flat band, noise only), they are equal.
  No share changed: no planted signal scored between the two thresholds.
- **The pipeline's cut.** Common cuts the baseline at the score over which at most 0.1 of the even control runs
  go. On these blocks no even run has a pipeline candidate at any cut, so the cut is minus infinity (stored as
  none) and every candidate down to cut 6 counts. The old engine took the lowest cut at which at most 0.1 a
  block of all its runs had a candidate. One odd run of each clean block set has a candidate at cut 8, so its
  cut was 9. No share changed: every planted signal the pipeline found, it found at cut 9 or above.
- **The false rates.** Common measures them on the odd runs only (6 a class here) and gives a verdict
  ("insufficient": showing 0.1 a run needs 30). The old engine recorded them on all runs, in-sample. These are
  different measures by design; neither gates anything under `FALSE_RATE_GATE = "record"`.
- **Not seen here.** On HIP 17147 blocks 3, 12 and 22 no control has a pipeline candidate. On the old engine's
  ten crowded blocks 13 of 40 control runs had one at cut 10. The busy blocks come later in plan order, so the
  full comparison is where the crowded cut gets tested.

Every difference is explained. The full comparison (10 blocks a class, the same settings, with the search
stage) runs next under cj, into `data/explore_common_full/`.

## Step 3, the full comparison (5 December 2026)

The four seeds through common `b8ec42f` on the old engine's ten blocks a class: KIC 8462852 blocks 17, 32, 39, 54,
68, 72, 108, 113, 119, 121 and HIP 17147 blocks 3, 12, 22, 23, 30, 41, 44, 53, 54, 60. The settings were as
in the small comparison: the engine's defaults, `FALSE_RATE_GATE = "record"`, two workers. It ran under cj as
`ssy-full-comparison`, 08:36 to 19:35 UT, with memory sampled from the start. It sent no model calls. The
independent versions edge tone and flat band are owed were written to the inbox and not sent.

| Seed | Outcome, common | Outcome, old engine | Wall time |
|---|---|---|---|
| edge tone | gap at 19, 75, 300 (clean); crowded gap at 19, 75, 300 | gap at 19, 75, 300 (clean); no crowded gap | 6.9 h |
| flat band | gap at 75, 300 (clean); no crowded gap | the same | 3.5 h |
| noise only | no gap | the same | 8 min |
| textbook tone | no gap | the same | 28 min |

**Block by block** (`tools/research_compare.py data/explore_common_full`): 60 blocks (the two that stop at
clean on 10, the two that go on also on 10 crowded), every measurement compared the same.

What "the same" covers: the detector's scores, equal within a relative tolerance of 1e-9; the pipeline's
candidate counts at each cut; the looks each planting changed and how many signals it planted; whether each
planted signal was found; and the outcomes and verdicts. The planted arrays themselves were not compared byte
for byte. Their agreement is inferred from the scores on them.



| Compared | Same | Different |
|---|---|---|
| the detector's score on each control arrangement, and every control score | 60, 60 | 0 |
| the detector's score on the plain looks | 60 | 0 |
| the pipeline's candidates on each control at each cut 6-10 | 1200 | 0 |
| the pipeline's candidates on the plain looks at each cut | 300 | 0 |
| the looks each planting changed, and the signals planted | 360, 360 | 0 |
| the detector's score on each planted signal | 360 | 0 |
| whether the pipeline found each planted signal, at each cut | 1800 | 0 |

The comparison first showed 5 differences, all one weak flat band signal on HIP 17147 block 54. The pipeline
had a candidate where it was planted, and so did the plain looks: both engines count that as not found. The
comparison script had left out the plain looks' exclusion, which common's record keeps as `baseline_plain`. With
it put in, the 5 agree, and the small comparison still agrees everywhere (540 of 540).

**Stage by stage** (`tools/research_compare_stages.py data/explore_common_full`):

| Seed, class | Threshold, old rule / common | Pipeline cut, old rule / common | Shares |
|---|---|---|---|
| edge tone, clean | 0.544 / 0.168 | 7 / none | same |
| edge tone, crowded | 70.86 / 0.380 | 10 (unmatched) / 10 | detector differs at 19, 75, 300 |
| flat band, clean | 39.35 / 30.78 | 7 / none | same |
| flat band, crowded | 582.1 / 447.5 | 10 (unmatched) / 10 | same |
| noise only, clean | 39.35 / 30.78 | 7 / none | same |
| textbook tone, clean | 1.056 / 0.821 | 7 / none | detector 0.5 / 0.6 at 300 |

Every difference, with its cause:

- **The false rate's unit.** The old engine let `floor(RATE x blocks)` control runs go over the threshold, out of
  all of them: at 10 blocks, 1 run in 40. Common lets `floor(RATE x runs)` go over, out of the runs that set it:
  2 of the 20 even runs. A block has four control arrangements, so common's limit is four times looser a run. At
  three blocks both allow none, which is why the small comparison did not show it. Common's per-run rule on the
  even runs gives each of its six thresholds exactly, checked.
- **The edge tone's crowded gap** comes from that alone. Two even runs score far over every other control on
  HIP 17147: 116.1 (block 53) and 70.86 (block 54), both arrangement 0. The old rule allows one run over, so its
  threshold is 70.86, and no planted edge tone reaches it. Common's allows two, so its threshold is the third
  highest, 0.380. The detector then finds half the signals at 19 and all at 75 and 300, and the pipeline none.
  The held-out (odd) runs have none over 0.380 (0 of 20), so common's verdict is "insufficient", not "failed".
  Under the per-block rule on the same even runs the threshold would be 70.86 again, and the gap would not be there.
- **The textbook tone at 300**: common's lower threshold counts one more block (0.6 against 0.5). Neither
  reaches a gap: the pipeline finds the textbook tone at 19 and above.
- **The other thresholds** (edge tone clean, flat band, noise only) are lower in common for the same reason, and
  no share changes.
- **The pipeline's cut on clean blocks**: as in the small comparison. No even run has a candidate at any cut,
  so common keeps every candidate down to cut 6. The old engine's cut was 7. No share changed. **On crowded
  blocks**, which the small comparison could not test, both give cut 10. The old engine had marked its cut
  unmatched (more control runs than allowed have a candidate even at 10).
- **The false rates.** These were measured on the held-out runs (20 a class) with a verdict each. The edge
  tone's clean verdict is "failed": 7 of 20 runs over 0.168, lower bound 0.16 a run. Under `"record"` it goes
  on. Under the `"stop_failed"` gate proposed for the cell it would stop at the clean stage. Every other
  verdict is "insufficient".

Each difference has a cause. One is a rule that differs by design: the unit of the false rate. Common's RATE is
the false rate of one search of one block, and each control arrangement stands in for one such search, so it
counts runs (common's README, settings table, 81cac2c). The old engine counted blocks. The edge tone's crowded
gap rests on that choice alone. Its held-out verdict is "insufficient" (0 of 20 runs over), and the two runs
that score far over the rest are arrangement 0 of HIP 17147 blocks 53 and 54, no others. Which reading is right
for this data is this project's question. If arrangement 0 of those blocks is a false alarm a search would
really meet, per run is right. If it is a property of those two blocks, per block is. Common has put the
choice to Ryan rather than add a setting now.

What the data say about it:
- Arrangement 0 calls looks 0, 1 and 2 ON and 3, 4 and 5 OFF, so it contrasts the first half of the session
  with the second. The other three arrangements and the true cadence (0, 2, 4) interleave the looks.
- On blocks 53 and 54 the edge tone detector scores 116.1 and 70.86 on that split. On the true cadence it
  scores -1.41 and 0.87, and on the other arrangements under 0.3.
- On block 53 the split also has a second run far over the rest (60.9). These two blocks seem to change between
  the session's halves.
- A search in the true, interleaved cadence did not meet that change on either block. Arrangement 0 meets it
  every time.
- That points to a property of these two blocks, which favours counting blocks, but it is evidence for Ryan's
  choice, not a test of it.

**Cost and memory.**
- Crowded blocks are uneven: HIP 17147 block 60 took 4.0 h for the edge tone (the old engine 3.4 h) and 1.8 h for
  the flat band. For the edge tone, blocks 41, 53 and 54 took 0.7-0.9 h, the rest 10-32 min. Clean blocks took
  4-24 min for the first hypothesis on them.
- The first hypothesis on a block pays for the pipeline on its plain looks and controls, and later ones reuse
  it. That is why noise only took 8 minutes.
- The whole tree peaked at 5.3 GB and 9 processes with two workers. The largest sandboxed call was 1.7 GB
  (planting) and a detector 0.8 GB.

## Step 3, the second pass (5-6 December 2026)

The settings Ryan agreed (20eeda1) and the blind-end rule (ac92828), on common `7c1f70f`, four workers, the same
ten blocks a class, into `data/explore_common_pass2`. It ran under cj as `ssy-pass2b`, 22:38 to 23:59 UT, with no
model calls. The tree peaked at 8.2 GB and 17 processes.

| Seed | Second pass | Full comparison (old controls, gate "record") |
|---|---|---|
| edge tone | failed: refused at planting (look 0 changed at channels 1048351-1048355 of 1048575, within the 421 blind channels) | gap at 19, 75, 300; crowded gap |
| flat band | gap at 19, 75, 300, but its clean false rate failed: stopped there | gap at 75, 300; no crowded gap |
| noise only | no gap; false rate failed | no gap; insufficient |
| textbook tone | no gap; insufficient | no gap; insufficient |

**Why the flat band's false rate failed.** The flat band and noise only share one detector (ON-OFF band power).
With the new controls its threshold is 11.84 (the third highest of the 20 even runs), and 6 of the 20 odd runs
go over it. All the high control scores come from three of the ten clean blocks, in every arrangement:

| KIC 8462852 block | Control scores (four arrangements) | True cadence, best |
|---|---|---|
| 39 | 19.1, 16.0, 11.8, 20.1 | 9.0 |
| 54 | 32.4, 29.9, 10.4, 36.5 | 5.8 |
| 108 | 11.6, 13.6, 6.0, 17.1 | 4.5 |
| the other seven | 4.0-6.5 | 4.5-5.1 |

As with HIP 17147 blocks 53 and 54, the alarms belong to blocks, not to one arrangement. These three blocks
have something broadband that changes from look to look. In these blocks it falls so that the true cadence
scores low, and in any wrong choice of ON looks it scores high. Counting runs, the three blocks are 12 of the 40
runs. The verdict depends on which side of the even/odd split they fall. The gate is doing what it says, on
the definition it was given. Whether these blocks are false alarms a search would meet is the question the
fresh blocks (below) can begin to answer.

**What those three blocks hold.** The band's shape changes through the session, unevenly across frequency.
- At the channels where the controls score highest (block 54: about 95,600, 499,300, 527,100, 557,300), the
  level runs 0.93, 0.92, 0.99, 1.03, 1.10, 1.02 of its mean from look 0 to look 5. Across the band as a whole
  the rise is only 4-6%. Blocks 39 and 108 are the same.
- The true cadence puts each ON look just before its OFF look, so the change largely cancels in ON against OFF.
  Wrong choices of ON looks that take look 3 or 5 as ON do not cancel it.
- It is not a gain change of the whole look: scaling each look to the same level changes the controls' scores
  by under 5% (block 54: 36.5 to 35.1). An earlier note here called it a rising gain; that was wrong.

**Can it be corrected? Measured, 6 December** (`tools/gain_trend_study.py`, `data/gain_trend_study.json`).
The test removed each channel's trend across the six looks, fitted to the looks' true start times (which only
the adapter knows), after planting, in two variants (linear and quadratic). It ran the flat band's detector on
the true cadence and the four controls, and planted one flat band a strength a block, on the 30 clean blocks
(the first ten and the twenty fresh):

| 30 clean blocks | raw | linear trend out | quadratic trend out |
|---|---|---|---|
| held-out control runs over the threshold | 8 of 60 | 8 of 60 | 11 of 60 |
| blocks whose true cadence goes over it | 1 | 5 | 5 |
| planted flat bands found at 19 / 75 / 300 | 1.0 / 1.0 / 1.0 | 1.0 / 0.97 / 1.0 | 1.0 / 0.97 / 0.97 |

Neither correction cools the controls. Both make the true cadence alarm where it did not (block 54: 5.8 to 21.8;
block 108: 4.5 to 11.9), and both cost a little recovery. The band-shape change sits on the same channel scales
as a flat band (thousands of channels), so a per-look correction cannot remove one without the other. Only the
cadence separates them, and the true cadence already does.
- **No correction is made.**
- What remains is that on some blocks (3 of the first ten clean blocks, none of the next twenty) the controls run
  hotter than the true cadence for band-power detectors. It shows as a failed false rate on those block sets.

The flat band's gap now includes strength 19: the new controls give a lower threshold (11.84 against 30.78).

## The new controls on fresh blocks (6 December 2026)

The four seeds on blocks 11-30 of each class in plan order (`SSY_RESEARCH_SKIP=10`, `seed --blocks 20`), which
played no part in choosing the controls, on common `d33376b`, into `data/explore_common_fresh`. It ran under cj
as `ssy-fresh` and `ssy-fresh-retry`, 00:18 to 11:41 UT, with no model calls. Two problems on the way, neither in
the data:
- The first start ran out of memory: another project's jobs held 27 GB of WSL's 35. The job now waits for 14 GB
  free (`tools/research_when_memory.sh`).
- A look file read short over `/mnt/c` while memory was tight. All 720 look files are whole. The retry reran
  the failed seeds, reusing the blocks already stored.

| Seed | Fresh blocks (20 a class) | First ten (second pass) |
|---|---|---|
| edge tone | refused at planting | refused at planting |
| flat band | gap at 19, 75, 300 (clean), false rate insufficient (6 of 40 runs over 6.78); no crowded gap, insufficient (5 of 40). Awaits an independent version | gap at 19, 75, 300, false rate failed (6 of 20): stopped |
| noise only | no gap; insufficient | no gap; failed |
| textbook tone | no gap; insufficient | no gap; insufficient |

On the fresh clean blocks one block holds high control scores in every arrangement: KIC 8462852 block 227
(60.7-105.6). There the true cadence scores high too (60.0), so a real search would meet that alarm. Block 207
is high in one arrangement only. No fresh clean block is like blocks 39, 54 and 108, where the controls ran hot
and the truth did not. So the failed verdict on the first ten came from three blocks. The fresh blocks do not
show it, and the frozen controls hold there. A 40-run verdict is still only "insufficient": 30 runs with none
over would be needed to show 0.1.

The fresh blocks' flat band row is owed an independent version (its request is in
`data/explore_common_fresh/inbox`, not sent). The cell runs in `data/explore_common_pass2`, where it is owed
nothing.

## Step 7, retiring the old engine: what it would take (6 December 2026)

Retiring the old engine needs Ryan's agreement (MIGRATING.md step 7). This is what it touches.

**What still uses it:**
- `tools/explore_worker.py`: only `tools/explore.py`.
- `tools/explore.py`:
  - `tools/research_compare_stages.py`, which applies the old engine's stage rules for the comparisons above;
  - `tests/test_explore.py`;
  - one test in `tests/test_research_engine.py`, which checks the domain's `questions()` word for word against
    `explore.one_look_events`.
- `tools/evolve.py` only names it in comments. It does not import it.

**What retiring would mean:**
- Delete `tools/explore.py`, `tools/explore_worker.py`, `tools/explore_seeds/` and `tests/test_explore.py`.
- Retire `tools/research_compare_stages.py` with them: the comparisons are done and recorded above.
- Pin the `questions()` test to its recorded result: 389 events, 332 seen in one ON look and 57 in two.
- Keep the old engine's records (`data/explore`, 654 KB), which the comparisons cite.
- Git keeps the code.

**What it does to the four sandbox holes.** It removes them from `explore_worker.py`, the only worker left
with them.
- `tools/judge_worker.py` had the same four. It is not part of the old engine: it is the discovery scorer's
  sandbox (`discovery.py score` and `final`), and `evolve.py` uses it too.
- They were closed on 7 December 2026, before any model-written code ran in it. The worker was rebuilt on
  common's design (`research/worker.py`): a judge forked before the looks are read, and each call's child given
  only its own looks. Probes for each hole are in `tests/test_discovery_adversarial.py`. Each got through
  the old worker and is stopped by the new one. The section on the sandbox in `ai-discovery-tools.md` says
  what each stops.

**Recommendation: retire it.** Common's engine reproduced every one of its measurements on 60 blocks. The
cell runs on common's engine, and nothing measures with the old one any more. Keeping it means a sandbox with known
holes left in the tree.

## Not done yet

- The fresh-block check (below), queued under cj as `ssy-fresh` on common `d33376b`: the four seeds on blocks
  11-30 of each class (`SSY_RESEARCH_SKIP=10`, `seed --blocks 20`) into `data/explore_common_fresh`.
- **Plantings where the search never looks are refused** (`research_adapter.verify`, 5 December). The
  production search blanks its scores within `most + wmax + WINDOW_CHANNELS` channels of each end of the slice
  (421 on KIC 8462852, 409 on HIP 17147). A signal there is missed by any search, so a detector that beats the
  pipeline on it measures where the search does not look. The rule is about place, not kind: a signal of a
  shape the search was not built for still counts anywhere else. The brief tells proposers. It follows a lesson
  from SungrazerYoke, passed on by common: one of its ideas won only by planting where production does not
  search. The edge tone seed is that case on purpose (80-220 channels from an end). Its clean gap was the blind
  spot, as the exploration engine's notes said, and under this rule its plantings are refused. The second pass
  was restarted for it (the adapter is part of every stored block's key).
- **The new controls need a check of their own.** They were chosen after the edge tone's results were seen, so
  the false rates they give on these blocks are not evidence that they are better. The definition is frozen
  (`research_adapter.control_choices`, 20eeda1). Its check is the four seeds on blocks that played no part in
  choosing it: the next 20 of each class in plan order. The false rate is recorded there. The half-split
  arrangements stay as a diagnostic that gates nothing. The full comparison above holds them for the four
  seeds on its 20 blocks; recording them for new hypotheses would need a hook in common's engine.
- The old engine queued one unexplained observation for its proposers (the KIC 8462852 session's unconfirmed
  events, `explore.one_look_events`); the domain has no `questions()` yet.
- `ready()`, which a live run calls, asks the Windows environment whether `discovery.py check` has passed for
  today's code and blocks, as the old engine did. The check passed on 5 December (all 120 blocks); `ready()`
  itself has not been called yet.

## The first live cell (11 December 2026)

Started on Ryan's go for the week-end's research ("ok start the other 2 projects going", relayed by common's
coordinating session), 17:13 UT, cj `ssy-cell1`, common `d33376b`, four workers, into
`data/explore_common_pass2`; a second cell queued behind it until the Sunday 16:00 reset.

**x0001 (Fable, echo-rippled noise band).** A noise band times a cosine ripple across frequency (a signal plus
its own delayed copy), in the ON looks only; the detector is a cepstrum along frequency. Gap at 19, 75 and 300 on
the clean blocks (the pipeline found none below 300), but its false rate failed: 6 of 20 held-out control runs
over the threshold (3.43). The controls over it, block by block (best score in each of the four arrangements, then
the true cadence's):

| KIC 8462852 block | Controls | True | Over |
|---|---|---|---|
| 39 | 2.43, 7.53, 3.43, 3.94 | 2.51 | 2 |
| 54 | 3.21, 3.64, 3.83, 3.50 | 3.01 | 3 |
| 108 | 2.24, 2.96, 3.76, 5.23 | 3.25 | 2 |
| 121 | 2.99, 2.86, 2.59, 3.85 | 2.50 | 1 |
| the other six | 2.46-3.39 | 2.39-4.16 | 0 |

Seven of the eight runs over come from blocks 39, 54 and 108: the three whose band shape drifts through the
session, which stopped the flat band in the second pass. So a second broadband idea has met the same three
blocks. While the cell's clean class holds them, any detector that sums power over thousands of channels is
likely to be stopped there, whatever it proposes. The twenty fresh blocks showed none like them. Which blocks the
cell uses is a setting Ryan agreed, so changing it is his decision; the cells run as agreed meanwhile.

**x0002 (Opus, sparse frequency-hopped energy bundles).** One single-pixel pulse a spectrum, at a random channel of
a 32,768-channel hop band, in the ON looks only; the detector counts distinct 256-channel cells with pixels over
5 sigma, ON against OFF. Clean: gap at 19 only (detector 0.6, 0.1, 0.4 at 19, 75, 300; the pipeline 0, 0, 0.1),
false rate insufficient (2 of 20 runs over), the true cadence over in no block. Crowded: no gap, the detector
finding none. Its stages took 5.0 h, HIP 17147 block 60 most of it. It waits for an independent version.

The gap at 19 alone is probably chance. A pulse of 0.6 x strength sigma clears the detector's 5-sigma cut at 19
(11 sigma) and at every strength above it, so the detector sees the same thing at 19, 75 and 300. Its recovery
should be the same there, and each strength's 10 trials plant at new places. Pooled, it is 11 of 30 (0.37),
under the gap's 0.5. 6 of 10 at 19 crossed 0.5 by the luck of the draw. The independent version, written by
another model from the words alone, is the engine's own guard against that.

For common: a gap could be judged on the strengths pooled where a detector's response has stopped changing, so
that one lucky strength cannot pass a detector whose recovery is under the cut at all of them. That is common's
engine to decide; this is the case that shows it.

Common agreed (11 December): a strength will be a gap only if the detector's share, pooled over it and every
higher strength tested, is at least GAP_DETECTOR (x0002 pools to 11/30: no gap). It goes into the engine after the
Sunday 16:00 reset. This project adopts it when it moves its pin from `d33376b`, so this week-end's cells still
judge by the old rule.

x0002's independent version (another model's own signal.py from the words alone) did not confirm the gap in clean,
as the pooled reading expected (12 December, 00:2x UT, 3,521 s).

**x0003 (Sonnet, noise-like wideband excess power): the cell's first lead (exploratory).** A transmitter near
maximum entropy looks like noise, so it shows only as a small rise in total power over about 30,000 channels, in
the ON looks. The detector averages each look over time, clips each channel at 3 x its 32,768-channel block median,
sums over 32,768-channel windows, takes ON minus OFF over the mean, removes the median across windows (the session's
gain change) and scales by the MAD across windows to a z score.

| Stage | Detector at 4.8 / 19 / 75 / 300 (pipeline 0 at all) | Gap | Held-out control runs over | True cadence over |
|---|---|---|---|---|
| clean | 0.8 / 1.0 / 1.0 / 0.9 | 4.8 up | 0 of 20 (threshold 3.28) | 0 blocks |
| independent version, clean | 0.8 / 0.9 / 1.0 / 0.8 | 4.8 up | 0 of 20 | 0 blocks |
| crowded | 0 / 0 / 0 / 0.7 | 300 only | 0 of 20 (threshold 6.66) | 4 blocks |

- Blocks 39, 54 and 108 put none of its control runs over. That is unlike the flat band and x0001. Subtracting
  the median across windows removes what changes along the whole slice, and the robust scale absorbs the rest.
- At strength 4.8 the excess is 0.14% of the noise. The pipeline cannot see it at any strength, as it looks for
  lines.
- The false rate is still "insufficient", not "passed": 0 of 20 runs over, and 30 are needed to show 0.1.
- In the crowded class the true cadence goes over in 4 blocks. A real search there would meet those alarms. They
  are interference until shown otherwise.
- Integrated ON-OFF power is radio astronomy's oldest measurement (continuum radiometry), so the idea is not new.
  What may be new is running it beside a narrowband SETI search on the same blocks. The critic's prior-art reading
  and the engine's search stage come next.

**The restart of 12 December.** Windows restarted for updates at about 03:30 UT, partway through x0004's crowded stage;
`ssy-cell1` and the cell queued behind it were lost. x0004's ten clean blocks and two crowded ones were kept. Running
again from 08:57 UT on three workers: `ssy-x0004` (the engine's `test` on its folder, no model asked), then one live job
a hypothesis, each after the last, `ssy-x0005` to `ssy-x0012` (the first cell's last two, then the second cell's six).
Each first asks for what earlier hypotheses are owed. `tools/research_until.sh` starts none after Sunday 13 December 10:00
UT and ends any still going at 15:50. The weekly stop alone would not keep a run out of the new week: once the week
resets there is no reading, and the first call goes through.

**x0004 (Fable, brick-wall noise pedestal): a gap awaiting its independent version.** The same thought as x0003
(an efficient transmitter looks like noise) given a shape: a flat, sharp-edged band of 8,192 channels (22.9 kHz), in
the ON looks only. The detector takes ON/OFF - 1 for each pair, which cancels the band shape, then slides boxes of
2-69 kHz against their flanks, and a box must stand out in all three pairs.

| Stage | Detector at 4.8 / 19 / 75 / 300 (pipeline 0 at all) | Gap | Held-out control runs over | True cadence over |
|---|---|---|---|---|
| clean | 0 / 1.0 / 1.0 / 1.0 | 19 up | 3 of 20 (threshold 15.37) | 0 blocks |
| crowded | 0 / 0 / 0 / 0.2 | none | 1 of 20 (threshold 304) | 0 blocks |

- The three runs over in clean are again blocks 39, 54 and 108, one each (34.8, 32.4, 16.0). The calibration runs of
  the same blocks set the threshold (36.3, 33.1, 15.4). No control run of the other seven blocks passes 5.8. So three
  blocks set this detector's threshold about three times higher than the rest would, and dividing ON by OFF does not
  remove what they do.
- 3 of 20 is "insufficient", not "failed", so it goes on. It is over the 0.1 asked for, and the runs over are not
  chance ones: they come from known blocks.
- At strength 19 the excess is 0.6% of the noise. At 4.8 (0.15%) it finds none.
- On three blocks it also finds x0001's and x0003's signals at 19 and above, and none of x0002's. x0001, x0003 and
  x0004 are one family, extra noise power in a band, so they are not three separate discoveries.
- In the crowded class interference sets a threshold of 304, so nothing there is usable.

**x0004 is confirmed: the cell's second lead (exploratory).** Opus's own version of the signal, from the words alone,
gives the same gap in clean (1.0 at 19, 75 and 300; 12 December, 12:10 UT). The search then took in the 60 clean
blocks (crowded is not searched, having no gap) and put 33 places in four blocks over the threshold:

| Block | Places over | Around | Best score | What works there |
|---|---|---|---|---|
| HIP 17147-078 | 10 | 1254-1256 MHz | 93.9 | radar and satellite navigation (1215-1300 MHz) |
| HIP 17147-082 | 9 | 1268-1269 MHz | 25.7 | the same |
| HIP 17147-088 | 4 | 1285-1287 MHz | 29.6 | the same |
| KIC 8462852-227 | 10 | 2484-2486 MHz | 56.6 | satellite phone downlinks (2483.5-2500 MHz) |

All four lie in bands full of transmitters, and blocks 82 and 88 were also among x0003's. They are taken as interference;
none has been checked further.

Its critic (Opus, with a web search) rates it 3 for plausibility, prior art "close". Its points that matter here:
- The gap follows by construction: the pipeline flattens away broad weak excess, so any radiometer beats it there.
- The detector compares a box with its flanks and never tests for a flat top or sharp edges, the claimed mark of
  technology. A natural line as wide would score too.
- Hydrogen at 1420 MHz differs between the ON and OFF positions and repeats in every pair, so it would pass every
  test here, and the scrambled controls cannot show it. The same holds for x0003.

**x0005 (Sonnet, one-pulse-per-slot frequency-position code): stopped by its false rate.** One pulse a spectrum at a
random channel of a 40 kHz band, in the ON looks only: x0002's idea with a narrower band and four plants a block.
Clean: the detector finds all 40 at 19, 75 and 300 and none at 4.8 (the pipeline at most 2 of 40), but 6 of 20
held-out control runs go over the threshold (1.18), and so does the true cadence in four blocks. The runs over come two
each from blocks 54, 72 and 113, so this is not the three drifting blocks again. Scores on plain data crowd just under the
threshold in most blocks, so a little interference carries a block over.

**x0006 (Opus): no usable answer, so the first cell ends with five tested of six.** Opus replied as if it had a shell:
two scripts with draft code to try out, and no JSON block saying what the hypothesis is. Proposers have no tools, so the
scripts are only text. It is recorded as failed at the answer and left so: the description is missing, and one
written here would not be the proposer's. The engine asks no one again for a number already used. The cell's count by
proposer and memory is therefore one short (Opus without the register).

(The verdicts below are provisional until the re-test under corrected controls, described at the end.)
The first cell: two exploratory leads (x0003, x0004), two stopped by their false rate (x0001, x0005), one gap not
confirmed (x0002), one not read (x0006). The second cell started at 12:38 UT.

### The second cell (from 12 December, 12:38 UT)

Its verdicts are provisional until the re-test under corrected controls, at the end of this section.

**x0007 (Sonnet, x0001's echo ripple with a new detector): confirmed gap, its one lead interference.** The signal is
x0001's: a 28,000-channel (79 kHz) noise band times a cosine ripple, in the ON looks only. The detector takes the
ripple's complex amplitude in each look, subtracts OFF from ON pair by pair, and sums the three differences.

| Stage | Detector at 4.8 / 19 / 75 / 300 | Pipeline | Gap | Held-out control runs over | True cadence over |
|---|---|---|---|---|---|
| clean | 0.4 / 1.0 / 1.0 / 1.0 | 0 / 0 / 0 / 0.3 | 19, 75 | 3 of 20 (threshold 33.6) | 0 blocks |
| clean, Opus's own version of the signal | 0.5 / 1.0 / 1.0 / 1.0 | 0 / 0 / 0 / 0.2 | 19, 75 confirmed | the same | 0 blocks |
| crowded | 0 / 0.8 / 0.8 / 0.9 | 0 | 19, 75, 300 | 2 of 20 (threshold 66.9) | 0 blocks |

- x0001 was stopped by its false rate on the same signal (6 of 20); this passes the gate at 3 of 20, "insufficient".
  The three runs over are from blocks 39 and 54. Blocks 39, 54 and 108 again set the threshold: no other clean block's
  controls pass 24.2.
- It finds none of x0003's, x0004's or x0005's signals, so it answers to the ripple, not to extra power in a band.
- **It cannot tell ON from OFF.** The score is the size of the summed difference, which is the same when every ON and
  OFF change places. A ripple in the OFF looks only would score as high as one in the ON looks only.
- **So its held-out false rate is only half held out.** The fourth control arrangement is the first with ON and OFF
  swapped, and in all twenty blocks the two give identical scores. The first helps set the threshold, the fourth is
  counted against it. Leaving the copies out, 1 of 10 runs is over in clean and 1 of 10 in crowded: still
  "insufficient". No earlier hypothesis of these cells has two control runs alike.
- **The lead is interference.** The search of 90 blocks put one place over the threshold: HIP 17147-172, 1533.988 MHz,
  score 70.0, in the satellite-phone downlink band. Measured again with separate code (same score), the ripple repeats
  every 100.3 Hz and is in all six looks, stronger in the OFF ones: power 64, 24, 69 in ON against 258, 145, 237 in
  OFF, where noise gives about 1. A source on the target would be the other way round.

Proposed for after this week's runs, not changed while the cell is going: in `research_adapter.control_choices`, replace
the fourth arrangement (1, 3, 4) with (1, 3, 5), the true cadence with ON and OFF swapped. No two of the four would then
be swaps of each other, and a detector blind to the swap would show it. It changes the controls, so kept blocks would
not carry over, and results before and after would not be under the same controls.

**x0008 (Fable, the echo ripple with its phase free in each look): stopped by its false rate.** x0001's signal again,
but the ripple may slide between ON looks, as a Doppler drift would make it. The detector adds the ripple's power over
the three ON looks, no phase used, and marks down any ripple also in an OFF look and any window with raised ripple power
throughout.

- Clean: it finds all ten at 4.8, 19 and 75, the pipeline none. No other ripple detector here found all ten at 4.8 (x0007
  found 0.4). At 300 it finds none, and the pipeline 0.1.
- 8 of 20 held-out control runs go over the threshold (30.3), so it is "failed" and crowded was not run.
- All eight come from four blocks, two each: 39, 54, 108 and 113. The true cadence is over in 39, 108 and 113 too. No
  control run of the other six blocks passes 23.5.
- Blocks 39, 54 and 108 are the drifting three, behind most of the runs over for x0001, x0004, x0007 and x0008
  alike (x0003 had none). Block 113 was over for x0005 as well.
- Fable expected masking and whitening to cure x0001's false alarms. They did not: the rate is 8 of 20 against 6.

**x0009 (Fable, the same sliding ripple, without having seen x0008): stopped by its false rate.** Shown only x0001,
Fable proposed the signal it had proposed for x0008 and nearly the same detector: ripple power summed over the ON looks,
less the OFF looks' power in place of x0008's vetoes.

- Clean: it finds all ten at 4.8, 19, 75 and 300 (the pipeline 0.1 at 300, else none). It keeps 300, which x0008 lost.
- 8 of 20 held-out control runs are over (threshold 17.3): "failed", crowded not run. They are again two each from blocks
  39, 54, 108 and 113, and the true cadence is over in 39 and 113. No control run of the other six blocks passes 15.2.
- x0008 and x0009 are one idea tested twice, so they count as one result.

**The held-out controls run higher than the calibration ones in the drifting blocks.** In blocks 39, 54 and 108, every
held-out run of x0008 and x0009 scores above both calibration runs of its block (x0009, block 39: 17.3 and 16.4 against
70.4 and 40.3). Both held-out arrangements, (0, 3, 4) and (1, 3, 4), put looks 3 and 4 together in ON; neither calibration
one, (0, 2, 5) or (1, 2, 4), does. Two neighbouring looks share whatever the session was doing then. So for these
detectors the threshold is set too low and the failure rate reads high. The alarms are still real ones: both detectors
also go over in the true cadence. The arrangements are to be looked at together with the swap above, after this week's
runs.

**x0010 (Sonnet, phase-locked ripple with a slow drift): not tested.** Its `plant` draws a band 24,000 to 40,000 channels
wide, and 40,000 channels is 113 kHz: over the 100 kHz a planted band may cover, so the engine stopped it in the clean
stage (6 minutes in). About three in ten of its plants would be too wide. It is left as failed: taking the saved answer in
again would run the same code, and a narrower band would be a change to the proposer's hypothesis.

**x0011 (Opus, the echo ripple ten times wider, phase-locked): confirmed gap, the most sensitive so far; no lead stands.**
The signal is x0001's at the same excess a channel, but 280,000 channels wide (0.79 MHz), so ten times the total power.
The detector takes the complex ripple in windows of up to 262,144 channels, subtracts mean OFF from mean ON, and marks
down a ripple that disagrees between looks of one kind, rests on one quarter of its window or is stronger in OFF. Opus
was shown only x0001.

| Stage | Detector at 1.2 / 4.8 / 19 / 75 / 300 | Pipeline | Gap | Held-out control runs over |
|---|---|---|---|---|
| clean | 0.69 / 1.0 / 1.0 / 0.99 / 1.0 | 0, 0.03 at 300 | 1.2 to 300 | 5 of 20 (threshold 15.8) |
| clean, Sonnet's own version of the signal | 0.46 / 0.99 / 0.99 / 0.99 / 1.0 | 0 | 4.8 to 300 confirmed, 1.2 not | the same |
| crowded | 0 / 0.9 / 0.81 / 0.9 / 0.93 | 0 | 4.8 to 300 | 1 of 20 (threshold 28.8) |

- Both false rates are "insufficient". Clean is one run from the 6 of 20 that stopped x0001 and x0005. The five are
  from blocks 39, 54, 72, 108 and 121. Unlike x0007's, its score tells ON from OFF and no two control runs are alike.
- 1.2 is at the edge of noise: Opus worked out a mean score of 17 there, against a noise maximum of 14 to 16. The gap to
  quote is the confirmed one, from 4.8.
- It is not a like-for-like gain on x0007 at the same strength number, as its signal has ten times the power. On x0007's
  own narrow signal, in the few blocks of the cross test, it found all at 4.8 and none at 1.2.
- The search of 90 blocks (60 clean, 30 crowded) put 263 places over the thresholds. The engine stores the highest 200, and those fall in eleven
  blocks. Each was measured again with separate code, look by look:
  - **HIP 17147-053, 1180.2 to 1182.3 MHz (81 places, score up to 66): satellite navigation.** At the strongest window the
    ripple looks like a source (power 80, 68, 54 in ON, phases within 6 degrees; 15, 0.2, 4 in OFF). But its delay is
    53.000 ms, and the block has ripple at nearly every whole millisecond of delay, in all six looks: peak power there
    averages 62 to 984 a look, against 2 to 4 in between. Navigation codes repeat every 1 ms, and their signals fill this
    band. With some 65 such delays to choose from, one that is by chance stronger in ON is expected.
  - **HIP 17147-094, 1302.888 MHz: interference.** The ripple is in all six looks with nearly one phase (62 to 121 in ON,
    13 to 24 in OFF).
  - **HIP 17147-023, 1091.346 MHz: interference most likely.** Strong ripple in ON (28, 21, 9), but also in two of the OFF
    looks (11, 6), beside the aircraft transponder channel at 1090 MHz.
  - **The eight clean blocks (scores 16.4 to 20.2, threshold 15.8): nothing beyond what the controls give.** Ripple power
    is 1 to 12 in ON and 0.4 to 8 in OFF, where noise gives about 1. Of 60 clean blocks
    searched, 15 would go over at the held-out controls' rate (5 of 20) and about 10 at all the controls' (7 of 40). The 63
    places not stored all score 16.4 or less, so they are clean-block ones of this kind too.
- For a later version: a ripple at a whole number of milliseconds should be refused in the navigation bands.
- Its lessons were written from 12,000 of the result's 58,879 characters, and are withheld.

**x0012 (Opus, with the memory: the ripple sliding steadily through each look): stopped by its false rate.** The signal is
x0001's with the ripple moving at 5 to 14 mHz, which averaging a look in time wipes out, so this detector keeps time and
transforms each window both ways. It is the first hypothesis under the changed brief.

- Clean: 0.8 at 4.8 and all at 19, 75 and 300; the pipeline finds none up to 75 and 0.7 at 300. Nothing at 1.2.
- 8 of 20 held-out control runs are over: "failed", crowded not run. They are again two each from blocks 39, 54, 108 and
  113, and the true cadence is over in all four. The other six blocks give no score at all, in any arrangement. The
  detector reports nothing below 28 of its own accord, and 2 of 20 calibration runs do report.
- The critic (Sonnet) found the idea close to published work, and suspected drifting combs behind the alarms.

**What trips the ripple detectors in those four blocks: mobile phone networks.** Measured on 12 December with separate
code, a delay and fringe-rate spectrum of each look (peak power; about 14 to 18 is the noise maximum):

| Block | Band | Delay of the ripple | Looks 0 to 5 (ON, OFF, ON, OFF, ON, OFF) |
|---|---|---|---|
| 39 | 1933 to 1936 MHz | 26.668 ms | 15, 18, 16, 41, 402, 119 |
| 54 | 1977 to 1980 MHz | 26.668 ms | 17, 16, 24, 116, 1071, 470 |
| 108 | 2135 to 2138 MHz | 10.000 ms | 15, 15, 17, 17, 187, 37 |
| 113 | 2150 to 2152 MHz | 10.000 ms | 17, 17, 16, 17, 71, 17 |
| 17, 72, 119 | 1870, 2031, 2168 MHz | none | 14 to 18 throughout |

- 26.667 ms is the repeat of the CDMA pilot code, and 1930 to 1990 MHz is the American downlink band it was used in.
  10 ms is the frame of the 3G and 4G systems, whose downlink is 2110 to 2155 MHz. A code that repeats is a signal plus
  delayed copies of itself, so it makes exactly the ripple these hypotheses look for.
- So the alarms of x0008, x0009 and x0012 are real ripples of the kind they describe, sent from the ground. Those of x0001
  and x0007 in the same blocks very likely are too. x0005's detector looks for something else and is not explained here.
- It is strongest in look 4 and present in looks 3 and 5, so an arrangement with looks 3 and 4 both in ON scores highest.
  That is what lay behind the held-out controls reading higher than the calibration ones. In the arrangements chosen
  below, look 4 is in ON once in each half, so nothing in them needs to change, and they stay as fixed.
- For a later version, not for the re-test, which runs each detector as it was written: a ripple at a known repeat time
  should be refused (26.667 and 10 ms in the phone bands, whole milliseconds in the navigation bands). A network that
  comes up in one look cannot be told from a source by ON and OFF alone.

**The second cell, all six:** two confirmed gaps (x0007 from 19, x0011 from 4.8), three stopped by their false rates (x0008
and x0009, one idea, and x0012), one not tested (x0010). No lead stands.

A third cell of six (x0013 to x0018) is queued behind x0012 on common's go for this week-end, with the same settings and
cutoffs. It uses the same control arrangements as the first two cells, so the two faults found in them above apply to it
too, and its results are read with that in mind.

**The brief changed partway through the second cell, from x0012 on** (12 December, 19:12 UT, with x0011 still running on
the old one). It now says that the proposer cannot run code, has no tools and replies once, after x0006 answered with
scripts and no hypothesis and a Tradingbots proposal did the same. It also gives the 0.1 MHz limit on a band as 35,000
channels, after x0010. Nothing else in it changed, and no kept block depends on it. Requests for independent versions and
critics carry the new text too, whichever hypothesis they are for, from the next job on.

**Two lessons are withheld from later proposers: x0003's and x0004's** (12 December, 20:30 UT). The pinned engine shows
a proposer only the first 12,000 characters of its result when it asks what others should learn from it; these two
results ran to 30,021 and 17,118, so their lessons were written without the rest. Common found it and fixed it
(`b45523e`), after this pin. No measurement or verdict is affected. The second cell's memory was fixed before this was
known and holds both lessons: x0008 and x0010 were shown them and x0012 will be, while x0007, x0009 and x0011 were not.
That memory is left as it is, so that the cell's conditions stay the same throughout. From the third cell on they are
left out, and `tools/research_withhold_cut_lessons.py`, run before each job starts, does the same for any later lessons
written from a cut result. Once the pin has moved, that script goes and the withheld lessons can be asked for again.
(It went on 14 December, with the move to common's main: see "The move to common's main" below.)

### The third cell (from 12 December, 23:27 UT)

**Abandoned after x0015: not a complete cell, and its balance of proposers and memory is not to be read as one** (why is
under x0014). The verdicts of x0013, x0014 and x0015 are "nothing to measure in 9 of 10 clean blocks". All six requests were to put the same question: what are the 389 events of the
KIC 8462852 session that the search found in one or two ON looks and in no OFF look?

**x0013 (Fable, with the memory): the events are wide, short interference that the drift search cuts lines through. The
engine's verdict does not test it, but a direct look at the events supports it.** Fable's measure counts wide bursts (268 Hz
or more, in at most 3 of 16 spectra) and compares ON with OFF. It predicts no difference, since interference does not
follow the pointing.

- The engine's verdict is "no difference from controls" (clean: -0.01, 95% range -0.03 to 0.00), which is what was
  predicted. It says almost nothing: by a separate count, nine of the ten clean blocks have no such burst in any look, and
  block 54 has five.
- In crowded blocks, all of HIP 17147's, the measure does differ: +0.27 (0.09 to 0.49), against the prediction. It comes
  mostly from three blocks in the navigation band (53 and 54 at 1180 to 1186 MHz, 60 at 1201 to 1204). In 53 and 54 the
  bursts are nearly all in ON looks (54: 46, 0, 42, 0, 4, 0). What they are is not settled.
- **The events themselves.** Of the 40 strongest, which the question lists, 21 are in blocks kept here. Each was followed
  along its line through the 16 spectra, with the channels 10 to 50 away on both sides:
  - 16 are in the phone downlink band (1956 to 1975 MHz, blocks 46, 50 and 53, look 4). At the peak the neighbouring channels are
    raised by about as much as the line: patches of power hundreds of hertz wide, not lines. They swell and fade over some
    5 to 12 spectra, longer than the bursts the measure counts.
  - 4 are in block 139 near 2226 MHz: narrow, but nearly all their power is in one to three spectra (the strongest, S/N 77, is
    one spectrum of 18 s). A source sending a steady tone would not do that.
  - 1 (2188.417 MHz) lies in a wide feature far stronger than itself.
- So none of the 21 is a steady narrow tone, and most are what Fable said, in the band it named. The other 368 are not
  looked at yet; blocks 51, 96 and 127, with the other 19 of the 40, are not kept here.
- Its lessons are not shown to later proposers: they gave the two differences as a gap. They also read the clean result as the idea failing, when it
  matched the prediction.

**x0014 (Opus, with the memory): the same explanation as x0013's, and the same empty verdict.** Opus too was shown the memory
but not x0013, and also proposed brief patches some hundreds of hertz wide, indifferent to the pointing. They count as
one result.

- It adds an argument from the listed events, checked here: in block 51 a pair of tracks of opposite drift cross 128 s
  into look 4, and another pair 57 kHz away cross at 127 s. Two crossings at one moment fit one burst, not four
  transmitters.
- "No difference from controls": +0.025 (0 to 0.075) in clean, +0.10 (-0.26 to 0.45) in crowded. In clean, nine of the ten
  blocks give 0 in every arrangement, and only block 54 has anything to count.

**The question and the test blocks do not meet, for all six of this cell.** Every listed event that is in a kept block is in
one of the KIC 8462852 session's crowded blocks. The engine's clean stage uses the KIC session's clean blocks, and its crowded stage uses HIP 17147's,
so no measure is ever taken where the events are. That is a fault in how this project set the question, not in the
proposals, and an observation's "no difference" in this cell should not be read as evidence. It is left alone while the
cell runs. Before such a question is put again, the domain should name the blocks it is about. Until then the events
themselves are the test, as for x0013.

Both sets of lessons were refused by the engine's check because it asks for a "gap", which an observation does not have.

**x0015 (Sonnet, with the memory): nothing to measure either; its version fits the four narrow events, not the sixteen wide ones.**
Sonnet proposed intermittent narrow interference: a drift line that reaches the cut on one or two bright spectra. Its
measure counts ON-only hits with more than half their sum in two spectra.

- "No difference from controls": +0.1 (0 to 0.3) in clean, 0 in crowded. The count is 0 in every arrangement in nine of
  the ten clean blocks and all ten crowded ones.
- Against the events measured under x0013: the four near 2226 MHz have 87% or more of their excess in three spectra, as Sonnet
  says. The sixteen in the phone band have 44 to 63%, spread over more spectra, and the channels beside them are as
  bright, as Fable and Opus say. So there are at least two kinds of event in the list.

**The cell was abandoned on common's word, after x0015** (12 December). x0015 had already been asked when the rest were taken
off the queue; x0016 to x0018 were never asked. Its record (`cells/00002.json`) is left as it was. An empty folder,
`hypotheses/x0018_abandoned`, makes the engine start the next cell at x0019. The question is withdrawn for now: putting
it again needs a class of blocks for the events and a place in the rotation, and the direct look at them under x0013
has answered it for the strongest.

### The fourth cell (from x0019)

Six new hypotheses (x0019 to x0024), kind "new", thinking from cryptography, against the assumption that a signal is
steady through the cadence; each proposer once with the memory and once without. Same settings, control arrangements,
memory sizes, cutoffs and weekly stop as before, so its verdicts are provisional too and are part of the re-test.

The brief has one addition from x0019 on, for all six alike: the repeat times of the phone networks and of satellite
navigation found in these blocks, with where each was seen, as facts about the data.

**x0019** (Opus, without the memory; provisional). A noise-like code added to every ON spectrum twice, at two
frequencies a fixed offset apart (800 to 2400 channels), the code and its place redrawn every spectrum, so that the only
thing steady through the cadence is the offset. Its detector sums each window's frequency-lag correlation over the looks
marked ON, and also over all six. Gap at 75 and 300 in both classes (planted found 0.8 to 1.0, plain search 0), the clean
gap confirmed by the independent version; false rates insufficient, clean 4 runs of 20 (block 39 twice, 54, 72) and
crowded 2 of 20 (HIP 17147 blocks 53 and 54, satellite navigation). In five clean blocks (32, 39, 113, 119, 121) every
arrangement and the true one score the same, because the sum over all six looks does not depend on which are marked ON:
there the controls test nothing, and block 39's phone-network score counts against the detector twice.

195 leads in 11 blocks, measured with my own lag correlation, look by look:

| Block | MHz | Top score | What it is |
|---|---|---|---|
| HIP 17147-078 (clean, 119 leads) | 1254.35 | 9.0 | lags 646 and 691, as strong summed over the OFF looks (z 7.5) as over the ON (7.3): not from the ON direction |
| HIP 17147-230 (clean) | 1706.3 | 8.0 | nothing that stands out: best z 4.0 over the ON looks, 3.2 over the OFF, at a different lag in each look |
| HIP 17147-119 (crowded) | 1378.43 | 24.4 | a comb (lags 705, 1058, 2116) in looks 0 and 4 and in OFF look 5 |
| HIP 17147-141 (crowded) | 1442.57 | 14.8 | a comb (lags 1027, 2054, 3081) in five looks, three of them OFF |
| HIP 17147-202 (crowded) | 1625.05 | 12.7 | a lag near 2200 to 2300 that moves look to look, in OFF looks too |
| KIC 8462852-039 (clean) | 1934.0 | 6.0 | the CDMA phone band: lags 536 and 1611, strongest in OFF look 3 |

The other five are single leads at 5.1 to 5.7 in clean blocks, just over the threshold of 5.09, and were not measured; at
a control rate of 4 in 20 that many is what chance gives. No lead stands. Its lessons are withheld, written from part of
the result.

**x0020** (Opus, with the memory; provisional). A carrier that hops to an unrelated channel in each ON look, chosen by a
secret key, and is switched on and off by a public 16-spectrum sync word with low sidelobes, so a receiver can lock on
without the key. Its detector ignores the frequencies and looks for one keying word, up to a cyclic shift, shared by
all three ON looks and absent from the OFF looks. No gap: it found the planted carrier in only 0.17, 0.20 and 0.27 of
plantings at strengths 19, 75 and 300, where even 300 is a tone visible by eye, so the detector misses most of what it
was built for; why was not looked into. No control run went over (0 of 20, too few runs for a sufficient rate) and the
crowded class was not reached. No leads.

**x0021** (Fable, without the memory; provisional). A hopper re-using one short key: in each ON look, spectrum t lights
one channel of a 256-channel band, the same 16 channels in the same order in all three ON looks and none in the OFF
looks. Its detector keeps pixels over 2.5 sigma in all three ON looks at once and under it in every OFF look, and scores
a window by the number of spectra holding such a pixel. Gap at 19 only (the plain search finds 75 and 300). The clean
false rate failed, 6 control runs of 20. The score moves in whole steps, about 1 for one coincident pixel and 2 for two,
while a planting scores up to 16, and the threshold the even arrangements set fell just above 1 (1.037). Any window with
two chance coincidences then counts as a false alarm, which happened in blocks 54 (twice), 68, 72 and 108. The failure is
of where its threshold landed, not of interference, though the verdict stands as the engine gives it. Not searched;
the crowded class was not reached.

**x0022** (Sonnet, with the memory; provisional). A steady-frequency tone switched on in 4 of the 16 spectra of each
ON look by a secret schedule, the same schedule in all three ON looks. Its detector sums each channel's z over the ON
looks spectrum by spectrum and scores the 4 largest such sums less the 4 largest over the OFF looks. No gap: at 19 it
found none of the plantings, and at 75 and 300 the plain search already finds them (0.9 and 1.0). Clean control runs
over: 1 of 20 (block 54, look arrangement 3), too few runs for a sufficient rate; the crowded class was not reached. No
leads.

**x0023** (Fable, with the memory; provisional). A carrier that hops among 16 channels, 125 apart, to a new one every
spectrum of each ON look, by a key. Its detector takes each spectrum's maximum within a 2000-channel window, averages
those over a look, and scores the ON looks less the OFF looks. Gap at 19 in the clean class (0.1 against 1.0), confirmed
by the independent version; in the crowded class at 19, 75 and 300 (0.7 at each, the plain search 0). False rates
insufficient: clean 2 runs of 20 (blocks 72 and 17, where the true arrangement scores over the threshold too), crowded 4
of 20.

230 leads in 18 blocks. A window maximum follows any tone, so the detector cannot tell a hopper from an ordinary line that
drifts or fades between looks. Measured with my own code, look by look (the mean over spectra of the window maximum, and
where the maxima sit):

| Block | MHz | Top score | What it is |
|---|---|---|---|
| HIP 17147-156 (clean) | 1487.485 | 176.5 | a narrow line drifting slowly down through the cadence, strong in OFF looks 1 and 3 too (20.7 and 13.5 against 14.9 to 36.8 ON) |
| HIP 17147-117 (crowded) | 1370.986 | 163.7 | the same kind of drifting line, in OFF looks 1 and 3 as strongly as in ON look 0 |
| HIP 17147-160 (crowded) | 1499.96 | 158.1 | a drifting line, as strong in the OFF looks (23 to 50) as in the ON (41 to 64) |
| HIP 17147-141 (crowded) | 1441.827 | 153.6 | a steady line in all six looks |
| HIP 17147-190 (clean) | 1589.74 | 23.5 | power over many channels in ON look 0 and in OFF look 3, little in the other two ON looks |
| HIP 17147-206 (clean, 46 leads) | 1636.14 | 20.3 | nothing standing out in any look (3.7 to 4.5) |
| KIC 8462852-131 (clean) | 2202.49 | 15.3 | ON look 4 alone (7.3); ON looks 0 and 2 at noise |

The other leads, single blocks scoring 7 to 96, were not measured; several sit within a few kHz of a round frequency
(1089.00, 1155.00, 1215.00, 1427.50, 1507.50, 1870.00 MHz). No measured lead stands.

**x0024** (Fable, with the memory; provisional). A 45 kHz band of 256 chips that flicker by a short key repeating every
3 to 6 spectra, in the ON looks only, each chip's power raised by a fraction of a percent when its bit is set. Its
detector looks for a period, the same in all three ON looks and absent from the OFF looks, in the time autocorrelation of
16-channel bins summed over 16384-channel windows. Gap at 4.8, 19, 75 and 300 in both classes (0.8 to 1.0 against 0),
the clean gap confirmed by the independent version, which also found 0.4 at 1.2. False rates insufficient, 3 control
runs of 20 in each class. The detector returns nothing in most blocks, so its threshold is minus infinity and any
candidate at all counts: the three clean alarms scored 1.52 to 1.62, the crowded ones up to 1.91.

14 leads in 8 blocks, scoring 1.53 to 2.26. Measured with my own period contrast, look by look:

- HIP 17147-094, 1302.81 MHz (crowded, 2.26): every other spectrum alternates in all six looks, ON (93, 95, 122) and
  OFF (73, 23, 28) alike, at the interference seen there by x0011 at 1302.888 MHz.
- HIP 17147-119, 1377.78 MHz (crowded, 2.19): a period of 3 in ON look 0 (28); the other looks within the spread of
  noise. The block holds the comb x0019 found at 1378.43 MHz.
- HIP 17147-245 (clean, 1752.3 MHz) and KIC 8462852-017 (clean, 1870.0 MHz): nothing over the spread of noise.
- HIP 17147-078, 1254.48 MHz (clean, 1.57, under the detector's own highest control): every other spectrum alternates in
  all three ON looks (30, 41 and 46) and in none of the OFF looks (3, -8 and 6). Of the 441 window and period pairs in
  that block, this one scores 24.4 on min(ON) - max(0, max OFF); the next best scores 8.8. It is spread over about
  40 kHz (1254.46 to 1254.50 MHz), with no added mean power (the bins' mean within 1% of the block's), which is
  the shape of the planted signal. How often a window anywhere scores that high when the looks are split ON and OFF
  the wrong way was then measured (`tools/alternation_scan.py`, output `data/discovery/alternation_scan.jsonl`): all
  120 cached blocks, 7578 windows, the true split of looks and the 19 other splits of 3 of 6. A block's best window
  reaches 24.4 under a wrong split in 18 of 2280 block-splits (0.8%), about one block in 120 for any one split. Under
  the true split 4 blocks of 120 reach it: HIP 17147-094 (59.8, the 1302.888 MHz interference), -053 (43.4, satellite
  navigation at 1180.06 MHz), -202 (28.2, 1624.4 MHz, where x0019 found a pattern in the OFF looks too) and -078
  (24.4). Wrong splits reach up to 122.8 (KIC 8462852-035, 1923 MHz, the phone band). So one block in 120 at this
  level is what chance gives, and the true split's excess is three known interferers. HIP 17147-078 is not a lead.

### The fifth cell (from x0025)

On 13 December Ryan let live runs go on until the weekly reset (through common: "we have used a lot less claude credits
than i though so this can keep running"), under the same 75% stop. A fifth cell of six (x0025 to x0030) is queued after
x0024, with starts allowed until 14:30 UT and every run ended by 15:50, so the re-test with the corrected controls follows
it. Its kind comes from the engine's rotation: combine, joining x0004 (the noise pedestal) and x0005 (one pulse per
slot), from statistical mechanics, against the assumption that each event stands alone. Both parents' gaps are
provisional, and x0005 failed its clean false rate, so whatever the cell finds is provisional twice over until the
re-test. A dry plan on a copy of the output folder rendered all six requests (three with the memory, three with the
parents only).

**x0025** (Sonnet, with the memory; provisional). One family running from x0004's flat pedestal to x0005's one pulse a
slot at equal mean power: three 34 kHz bands in the ON looks, with a fraction of 1, 1/32 or 1/512 of their channels
lit in each spectrum, scored by x0004's mean statistic and x0005's tail statistic, each needing every ON-OFF pair to
agree. No gap: it beats the plain search from 4.8 (0.33 against 0.03; 1.0 against 0.33 to 0.63 from 19), but the
plain search finds some at every strength from 4.8, so no strength counts. Clean control runs over: 3 of 20, in blocks
39, 54 and 108, the phone-network blocks, at arrangements 0 and 3 (scores 15 to 36). The crowded class was not reached;
no leads.

The cell ends there. x0026 came up at 15:10, after the last start of 14:30, and the wrapper refused it (exit 3);
x0027 to x0030 were queued behind it and never started. Of the fifth cell one hypothesis was asked, so its balance of
proposers and memory is not complete.

### The control arrangements, corrected: chosen on 12 December, before any score under them

**Until the re-test below, every verdict of the three live cells that its controls decided is provisional, passes and
failures alike.** That covers the failed false rates (x0001, x0005, x0008, x0009), the leads (x0003, x0004, x0007), x0002,
whose threshold they set, and whatever the third cell gives.

The two faults: the first and fourth arrangements are each other with ON and OFF swapped; and both held-out ones, but
neither calibration one, put looks 3 and 4 together in ON.

Seven wrong arrangements are shaped like a real search. The new four are chosen from how they are built, not from any
score:

| ON looks | What it is | Neighbouring looks both ON | Both OFF |
|---|---|---|---|
| 0, 2, 5 | the true cadence, last pair swapped | none | 3, 4 |
| 1, 2, 4 | first pair swapped | 1, 2 | none |
| 0, 3, 4 | middle pair swapped | 3, 4 | 1, 2 |
| 1, 3, 5 | every pair swapped | none | none |

- No two are swaps of each other, so no run is a copy of another for a detector that cannot tell ON from OFF. The last
  is the true cadence's own swap, so such a detector meets its true-cadence score in its controls.
- Two halves, {0 2 5, 1 2 4} and {0 3 4, 1 3 5}. Each has one arrangement with neighbours in ON and one with neighbours
  in OFF.
- In blocks with an even number the first half sets the threshold and the second tests it; in odd ones the other way
  round. So no arrangement only ever calibrates or only ever tests. The ten clean blocks split five and five, the ten
  crowded six and four.

What was known when choosing: the scores of the first three arrangements, which are in use now, for x0001 to x0010. The
fourth has been scored for none of them. The thresholds, the gate, the strengths, the blocks and the hypotheses stay as
they are. Whatever the new controls give stands; the arrangements are not chosen again on the strength of it.

**The re-test**, after this week's runs end on Sunday 13 December (no model is asked, so it can run any day):
1. change `research_adapter.control_choices` and `controls`, with a test of the properties above;
2. run the engine's `test`, under their own ids, on x0001 to x0005, x0007 to x0009, and every third-cell hypothesis its
   controls decided, in a copy of the output folder so that the first results are kept as they were;
3. set the old and new verdicts side by side here. A hypothesis that newly shows a gap is owed an independent version,
   which asks a model and so waits for the next week-end. x0006 and x0010 were never tested, so they have nothing to
   re-test.

**Under way from 13 December, 15:13 UT.** `research_adapter.control_choices(number)` gives the four arrangements in the
engine's order for the block's number, and `controls` takes the number from the block's folder name
(`tests/test_research_engine.py` checks the properties above). The re-test runs in `data/explore_common_retest`, a copy
of the output folder made after the last live run, as a chain of jobs `retest-x0001` to `retest-x0025`, three workers,
no model asked. It covers every recovery of the first, second and fourth cells and x0025 (the controls set every
threshold, so they decide every verdict, a "no gap" included) and the three observations of the abandoned third cell.
It runs `test --no-search`: the verdicts compared are the gap and the false rates; the leads found so far were all
measured with this project's own code, and a search under the new thresholds is owed only to a hypothesis whose gate
now passes. The baseline's controls are run again too, since its cache is keyed by the adapter's code.

### Where the cells stand at the week's end (13 December, 15:53 UT)

Checked at 15:53: no live run of this project is left in WSL and none is queued. The one `engine.py` running is the
re-test (`test --no-search` on the copy). The `ssy-` jobs still listed are blocked and can never start: x0010 to x0012
from the first attempts (behind a job stopped on 12 December) and x0027 to x0030 (behind x0026, refused past the last
start).

| Cell | Hypotheses | Kind | State |
|---|---|---|---|
| First | x0001 to x0006 | new | complete; x0006 never tested |
| Second | x0007 to x0012 | mutate | complete; x0010 never tested |
| Third | x0013 to x0015 | explain-observation | abandoned after three: its question is about blocks the engine never tests |
| Fourth | x0019 to x0024 | new | complete |
| Fifth | x0025 | combine | one of six; the rest past the last start |

Every verdict above is provisional until the re-test with the corrected controls ends, and no lead found so far stands:
each was measured with this project's own code and is interference, chance or nothing. The next live runs are the next
week-end's, under common's weekly stop; they use the corrected arrangements, and the independent versions owed to any
gap the re-test newly shows come first.

### The move to common's main (14 December 2026)

Common asked for the move beside the re-test. Its main was checked out at `e973020` in `~/common-e973020`. FORMAT is
still 3, but a block's key holds the worker's code hash and main's `worker.py` changed (a `_one_thread()` check), so
main measures every block again rather than reading the pin's.

- **This project's research tests against main**: 23 tests, OK (109.9 s, cj `ssy-tests-main2`).
- **The seeds through both**, `seed --blocks 3 --no-search`, two workers, one after the other: the pin into
  `data/explore_common_move_pin` (cj `move4-seeds-pin`, 16:17-17:20 UT), main into `data/explore_common_move_main`
  (`move4-seeds-main`, 17:20-18:24 UT).

| Seed | Pin `d33376b` | Main `e973020` |
|---|---|---|
| flat band | gap at 19, 75, 300 (clean threshold 15.995); crowded no gap (threshold 624.68) | same, same thresholds |
| noise only | no gap (clean threshold 15.995) | same |
| textbook tone | no gap (clean threshold 1.578) | same |
| edge tone | refused at planting (look 0 changed at channels 1048351-1048355, in the blind end) | same |

All 18 stage files (12 seed stages and 6 baseline) match field by field in every score, planted truth and detection.
What differs is cost only: the seconds, CPU and peak memory each trial took, which no verdict reads. The one other
difference is the request for the flat band's independent version (written to each inbox, not sent): main's is
1,698 tokens to the pin's 1,632, because main adds a paragraph saying the model has no tools, nothing it writes is run,
and it has one reply. That changes what a model is asked, not what is measured.

Main has moved on since `e973020` (`3b33553`: a required class that never ran is not counted as gated; `6cb63fe`: a
project may show every request the register, and a replications-only cycle stops when none is left). Neither touches
`worker.py` or a measurement.

**What changes with the move.** `tools/research_withhold_cut_lessons.py`, its call in `tools/research_when_memory.sh`
and its test are gone: main has the lessons fix (`b45523e`). The re-test with the corrected controls stays on the pin
to its end, so that its old and new verdicts differ only in the controls; it asks no model, so asks for no lessons.
The pooled gap rule agreed on 11 December (above) is not in main yet: `engine.py` still judges each strength alone
(`GAP_DETECTOR` per strength), so nothing of it is adopted here until common's engine has it. New live work (a fresh
cell, as common asked) runs on main.

### The first cell on main (14-16 December 2026)

cj `live8-cell`, common `454d1e3` (main with the pooled gap rule), `run --live --hypotheses 6`, two workers, into
`data/explore_common_pass2`, 00:22 UT 15 December to 06:08 UT 16 December. The engine finished the fifth (combine) cell
with x0026 to x0030 and began a sixth (explain) with x0031. Each gap was asked for its independent version and
searched in the same run. Every false-rate gate is short of the runs needed to show the 10% target (20 control runs
each), so every lead below is exploratory.

| Hypothesis | Model | Idea | Gap (clean / crowded) | Control runs over, clean / crowded | Independent version | Search: leads (replicated), distinct blocks |
|---|---|---|---|---|---|---|
| x0026 combine | Fable | hopping noise slab (slab position code) | 19, 75, 300 / 19, 75, 300 | 0 / 3 of 20 | gap at 19, 75, 300 | 4 (1), 3 |
| x0027 combine | Opus | time-position code of a brick-wall noise slab | 4.8 to 300 / 75, 300 | 3 / 3 | gap at 4.8 to 300 | 64 (55), 23 |
| x0028 combine | Sonnet | sub-threshold spectral comb | none | 3 / - | - | - |
| x0029 combine | Fable | mirror-pair code about a suppressed carrier | 19 / 19, 75, 300 | 0 / 1 | gap at 19 | 127 (126), 8 |
| x0030 combine | Opus | look-hopping noise slab | 19, 75 / none | 2 / 2 | gap at 19, 75 | 86 (86), 6; crowded not searched |
| x0031 explain | Fable | net ON-only band power | 4.8, 19, 75 / 300 | 2 / 2 | gap at 4.8 to 300 | 10 (9), 9 |

The large lead lists are interference, not sources. They come from a few blocks and sit in known bands: x0029's
are 100 of 127 near 1590 MHz (satellite navigation L1); x0030's at 1260-1290 MHz (Galileo E6, L-band radar) and
2480 MHz (2.4 GHz band); x0027's at 1250 and 1710 MHz. x0030's true cadence scores over its clean threshold on 11
blocks, which is what an ON-only rise from interference looks like. Before any of these is followed, the leads need
the same check the earlier leads had: whether they repeat in the OFF looks, and whether the band is a known
transmitter's.

**Leads by band** (16 December). `tools/research_lead_bands.py OUT [ID ...]` sorts each hypothesis's leads into known
interference allocations (aircraft DME and transponders, the navigation satellites' L1, L2, L3, L5 and E6, L-band
radar, medical and flight-test telemetry, Inmarsat, Iridium and Globalstar, the mobile networks' PCS, AWS and 2.5 GHz
bands, space telemetry, SiriusXM, 2.4 GHz ISM) and groups the rest by block and frequency. It reads the results and
changes nothing; the search is left as it is, since a band mask inside it would change the domain's code hash and make
every finished stage run again, the re-test's included. The bands cover much of 1.0 to 2.7 GHz, so being inside one
labels a lead and does not rule it out. Over every search so far (x0001 to x0031), all but four places are inside a
band; those four are the list to read first:

| Hypothesis | Block | Frequency | Best score | Note |
|---|---|---|---|---|
| x0003 | HIP17147-272 (clean) | 1831.217 MHz | 3.39, replicated | in 1780-1850, a US federal band (satellite control uplinks) |
| x0024 | HIP17147-270 (clean) | 1826.422 MHz | 1.53, replicated | the same federal band |
| x0011 | HIP17147-137 (clean) | 1432.293 MHz | 17.62, replicated | 0.3 MHz above the medical telemetry band's top |
| x0027 | KIC8462852-068 (clean) | 2020.595 MHz | 4.71, replicated | between the 2000-2020 satellite uplinks and 2025-2110 space uplinks |

**The second cell on main and the place at 1831 MHz** (17 December). The cell x0032 to x0037 (common 454d1e3) was
mostly explanations of x0001's and x0003's wideband power. x0032 (Opus, a radiometer-equation box), x0033 (Sonnet, a
tilt in the majority of channels) and x0036 (Sonnet, a sliding wideband box) each have a clean gap from 4.8 to 300
that their independent versions repeat, a crowded gap at 300 and a false rate still insufficient (held-out 4, 2 and 4
of 20); their searches gave 200, 39 and 145 leads. x0034 (Fable) and x0037 (Opus, new: a narrow ON-only trough) have
clean gaps whose false rate failed (6 of 20). x0035 (Opus) has a clean gap from 4.8, but its independent stage stopped
when the worker read a block file short; every look file is whole, so the read failed in passing (WSL was short of
memory then), and the stage is queued again.

Of the cell's 384 leads, one sat outside every band: HIP17147-272 at 1831.217 MHz, from x0036, the place x0003's search
had left there too. Its looks have no line there. Over the whole block ON is 4.7% brighter than OFF, and the excess
rises smoothly from 4.72% at the top of the block to 4.95% at its low-frequency end; a detector that takes the median
across windows and does not remove a slope finds its largest excess in the last window, which is 1831.2 MHz (z 3.4 raw;
with a straight line removed it is nothing special there, and the largest residual, z 4.5, is at 1832.5). x0024's place
at 1826.4 MHz in HIP17147-270 is the same kind of block edge, and weaker (z 1.6 raw). So both are the end of a slope in
the ON-OFF power, not a source. The band list now also has 1780-1850 MHz (US federal links and military satellite
control uplinks, from the US Table of Frequency Allocations), as a band it should always have held; with it, the places
left outside every band over x0001 to x0037 are x0011's at 1432.293 MHz and x0027's at 2020.595 MHz. A wideband
detector that is to be trusted near a block's edge has to remove the block's ON-OFF slope first.

The same test on the two places left. Neither carries excess ON power: x0011's window at 1432.293 MHz (HIP17147-137,
0.42 MHz below the block's top, 14% of the way in) has z -0.3 raw and 0.3 with a line removed, and x0027's at 2020.595
MHz (KIC8462852-068, 3,747 channels from the block's top) has z -1.0 and 0.6, so a slope does not explain them; nor
need it, since neither detector measures total power. x0027 looks for a wide slab lit in 2 of a look's 16 spectra: the
spectra at its place rise and fall by about 1% in the same pattern as a band in the middle of the block, the whole
receiver's gain drifting in time, with nothing local. x0011 looks for a ripple across channels in the ON-OFF ratio:
the strongest 6 to 60 channel ripple in the 65,536-channel window holding the place is the block's largest (20.3 times
the median power of its periodogram, against 11 to 19 in the other 62 windows), but not by enough to stand apart. So
x0027's place is the gain drift and x0011's is open, the one place worth a closer look with its own detector.
Look by look (each look's spectrum over the six looks' mean), the 32-channel ripple at x0011's place is as strong in
the OFF looks (5.2, 6.1 and 6.8 times the median) as in the ON ones (4.5, 4.5 and 8.1), and no look's strongest ripple
is near 32 channels; nothing there follows the cadence, so x0011's place is not a lead either.

x0021's and x0005's independent versions (written by the cell x0038 on, 18 December) agree with their gaps, so both are
now gaps with exploratory leads: x0021's 200 leads are all inside bands, and x0005's 22 are all but one. That one is
KIC8462852-072 at 2029.661 MHz (score 1.58, replicated), 91% of the way across its block, with no excess ON power (z 0.6,
1.2 with a line removed). x0005 looks for one bright channel in each spectrum within a 40 kHz band; the mean
per-spectrum peak there is 1.552, 1.452 and 1.446 times the median in the ON looks and 1.438, 1.460 and 1.457 in the
OFF ones, so only the first ON look stands out, and the window ranks 17th of 144 in the block (z 2.0). Nothing there
follows the cadence, so it is not a lead.

### The re-test under the corrected control arrangements (13 to 18 December 2026)

Every hypothesis of the first five cells (x0001 to x0025: the 21 with results; x0006 has an answer but no code, x0018 was abandoned, and there are no x0016 or x0017) was
tested again under the arrangements chosen on 12 December, on the pinned engine d33376b in a copy of the records
(`data/explore_common_retest`), with `test --no-search` and no model. The old verdicts are those in
`data/explore_common_pass2` before the re-test, except x0001, x0005 and x0021, whose records there were already
re-tested in place by the live chain; theirs are from the notes made at the time, and x0001's old crowded count was not
kept. The new outcome for x0001, x0005 and x0021 includes their independent versions and searches, run since. Each cell
gives the gap's strengths, then the held-out control runs over the threshold of 20 and the false-rate verdict.

| Hypothesis | Old outcome | New outcome | Clean gap; held-out over, old -> new | Crowded, old -> new |
|---|---|---|---|---|
| x0001 | gap, but its false rate failed in clean | gap; independent agrees, leads (exploratory) | 19/75/300; 6/20 failed -> 19/75/300; 0/20 insuff. | not kept -> 19/75/300; 1/20 insuff. |
| x0002 | gap not confirmed by the independent version in clean | gap (re-test runs no search) | 19; 2/20 insuff. -> 19; 5/20 insuff. | none; 0/20 insuff. -> none; 1/20 insuff. |
| x0003 | gap, leads (exploratory) | gap (re-test runs no search) | 4.8/19/75/300; 0/20 insuff. -> 4.8/19/75/300; 1/20 insuff. | 300; 0/20 insuff. -> 300; 2/20 insuff. |
| x0004 | gap, leads (exploratory) | gap (re-test runs no search) | 19/75/300; 3/20 insuff. -> 4.8/19/75/300; 5/20 insuff. | none; 1/20 insuff. -> none; 0/20 insuff. |
| x0005 | gap, but its false rate failed in clean | gap; independent agrees, leads (exploratory) | 19/75/300; 6/20 failed -> 19/75/300; 2/20 insuff. | - -> 19/75/300; 2/20 insuff. |
| x0007 | gap, leads (exploratory) | gap (re-test runs no search) | 19/75; 3/20 insuff. -> 19/75; 1/20 insuff. | 19/75/300; 2/20 insuff. -> 19/75/300; 3/20 insuff. |
| x0008 | gap, but its false rate failed in clean | gap, independent version owed | 4.8/19/75; 8/20 failed -> 4.8/19/75; 3/20 insuff. | - -> 19/75; 2/20 insuff. |
| x0009 | gap, but its false rate failed in clean | gap, independent version owed | 4.8/19/75/300; 8/20 failed -> 4.8/19/75/300; 3/20 insuff. | - -> 19/75/300; 2/20 insuff. |
| x0010 | failed | failed | - -> - | - -> - |
| x0011 | gap, leads (exploratory) | gap (re-test runs no search) | 1.2/4.8/19/75/300; 5/20 insuff. -> 1.2/4.8/19/75/300; 2/20 insuff. | 4.8/19/75/300; 1/20 insuff. -> 4.8/19/75/300; 3/20 insuff. |
| x0012 | gap, but its false rate failed in clean | gap, independent version owed | 4.8/19/75; 8/20 failed -> 4.8/19/75; 3/20 insuff. | - -> 19/75/300; 2/20 insuff. |
| x0013 | no difference from controls | no difference from controls | - -> - | - -> - |
| x0014 | no difference from controls | no difference from controls | - -> - | - -> - |
| x0015 | no difference from controls | no difference from controls | - -> - | - -> - |
| x0019 | gap, leads (exploratory) | gap (re-test runs no search) | 75/300; 4/20 insuff. -> 75/300; 5/20 insuff. | 75/300; 2/20 insuff. -> 75/300; 2/20 insuff. |
| x0020 | no gap | no gap | none; 0/20 insuff. -> none; 3/20 insuff. | - -> - |
| x0021 | gap, but its false rate failed in clean | gap; independent agrees, leads (exploratory) | 19; 6/20 failed -> 19; 3/20 insuff. | - -> 19/75/300; 3/20 insuff. |
| x0022 | no gap | no gap | none; 1/20 insuff. -> none; 2/20 insuff. | - -> - |
| x0023 | gap, leads (exploratory) | gap (re-test runs no search) | 19; 2/20 insuff. -> 19; 2/20 insuff. | 19/75/300; 4/20 insuff. -> 75/300; 4/20 insuff. |
| x0024 | gap, leads (exploratory) | gap (re-test runs no search) | 4.8/19/75/300; 3/20 insuff. -> 4.8/19/75/300; 3/20 insuff. | 4.8/19/75/300; 3/20 insuff. -> 4.8/19/75/300; 2/20 insuff. |
| x0025 | no gap | gap, independent version owed | none; 3/20 insuff. -> 4.8; 5/20 insuff. | - -> none; 0/20 insuff. |

What changed:
- **Every clean false-rate failure was the old arrangements' doing.** x0001, x0005, x0021, x0008, x0009 and x0012 all
  failed with 6 or 8 held-out runs over; under the new arrangements they hold 0 to 3, the gate passes and each owes an
  independent version and a search. x0001, x0005 and x0021 have had theirs: each independent version agrees, so all
  three are gaps with exploratory leads. The other four (with x0025) are queued in the live lane.
- **x0002's gap is now confirmed.** Its independent version had found a gap only at 300; now it gaps from 19, so x0002
  owes a search.
- **x0004 and x0025 (one family) moved the most.** Their clean threshold fell from 15.37 to 5.18 and 5.24, so x0004's
  gap now starts at 4.8 and x0025 has a gap at 4.8 where it had none; but both hold 5 of 20 held-out runs over against
  2 of 20 calibration runs, so the false rate decides them. Each runs on 40 blocks a class next, which can show a
  failed false rate (not a shown one while the threshold is set at RATE).
- **Everything else stood**: the same gaps (x0023's crowded gap lost its 19), held-out counts moving by 1 to 3 either
  way, x0013 to x0015 still no difference from the controls, x0010 still failed in its worker, x0020 and x0022 still no
  gap.

Copied control runs, the count common asked for to decide whether a run that repeats another should count once: over
the re-test's stage files, a control run is a copy when its whole list of candidate scores equals another run's of the
same block. The detector has 1 copy in 1,544 non-empty runs (x0010, KIC8462852-032). The baseline, shared by every
hypothesis, has 2 in its non-empty runs, in the crowded blocks HIP17147-054 and HIP17147-041; its scores take a few
discrete values (6, 7, 10), so those two may be equal by chance rather than copies. Shared top candidates are commoner
(x0019's four runs in three clean blocks have the same top score to 15 figures and differ below it), but they are not
copies of the run.

**x0004 and x0025 on 40 blocks a class (19 December).** The re-test used the default, 10 blocks a class (20
calibration and 20 held-out control runs). There, x0004's and x0025's held-out clean runs each went over the threshold
5 times in 20. Both were run again on 40 blocks a class (stages reused, one block at a time, the pin):

| | x0004, 10 blocks | x0004, 40 blocks | x0025, 10 blocks | x0025, 40 blocks |
|---|---|---|---|---|
| Threshold | 5.18 | 26.33 | 5.24 | 33.06 |
| Clean gap | 4.8 to 300 | 75 to 300 (19: 5%) | 4.8 | none (4.8: 31%, baseline 0.8%; 19: 62%, baseline 33%) |
| Held-out clean runs over | 5 of 20 | 7 of 80, insufficient | 5 of 20 | 9 of 80, insufficient |

x0004's crowded stage did not finish at first: one block's worker took more than OP_S (an hour) over one order. OP_S
changes no stored run and is not in the stage key, so `SSY_RESEARCH_OP_S` now raises it for a single job. With four
hours it finished (12.8 hours, still under the arrangement split). On all 30 crowded blocks the threshold is 243.22,
the gap is at 300 only (53% found, baseline none), and 4 of 60 held-out runs are over it (insufficient). The
independent version agrees on clean: a gap at 75 to 300. So x0004 stands as a gap, not searched, at strengths of 75
and up on clean blocks and 300 on crowded ones.

**Why the threshold moved: the ten blocks were all one star.** The adapter takes a class's blocks in name order, so
the first 10 clean blocks are all KIC8462852. The 40 are 30 of KIC8462852 and 10 of HIP17147, and the HIP17147 blocks'
control runs score far higher. Measured from the stored 40-block files, with no new runs:

| | x0004 | x0025 |
|---|---|---|
| Threshold from blocks 1 to 20 (all KIC8462852) | 7.50 | 9.14 |
| Threshold from blocks 21 to 40 (10 KIC8462852, 10 HIP17147) | 44.08 | 100.28 |
| Blocks 1-20 threshold on blocks 21-40's held-out runs | 13 of 40 over | 13 of 40 over |
| 10-block threshold on the other 30 blocks' control runs | 39 of 120 over | 45 of 120 over |
| KIC8462852 alone (30 blocks): threshold, held-out runs over | 7.50, 6 of 60 | 9.14, 4 of 60 |
| HIP17147 alone (10 blocks): threshold, held-out runs over | 44.08, 1 of 20 | 109.48, 2 of 20 |
| Blocks with a control run over the 40-block threshold | 9 | 5 |

Within one star, the held-out runs of the same blocks are a fair test (about 10% over). Across stars they are not: a
threshold set on KIC8462852 is exceeded by a third of the other blocks' control runs. The highest control runs are in
KIC8462852-227 and HIP17147-078, -088 and -089. So a gap from a 10-block test (all one star) says nothing about
false alarms on the other star. That includes every gap that starts at 4.8.

### The settings change of 19 December 2026

The re-test above showed that a 10-block threshold says nothing about the other star (see "Why the threshold moved").
With common's agreement, three settings of this project's domain change, in commit cab969a, for every job started after it
(live15-cell and retest10-x0004-crowded, already running, keep the old ones):

| Setting | Until 19 December | From 19 December |
|---|---|---|
| CONTROL_SPLIT | "arrangement": the even control runs of every block set the threshold, the odd ones test it | "block": every control run of the even blocks sets it, one run of each odd block tests it |
| Order of a class's blocks | target after target (the first 30 clean blocks are KIC8462852) | the targets take turns, two blocks at a time |
| TEST_BLOCKS | 10 | 20; re-runs of gap claims use 40 |

The stored block runs are unchanged and reused: the control runs of a block depend on its own number, not its place in
the list, and the split is applied after the runs. What changes is which blocks are run and which runs set the
threshold. **Gaps and false rates from before and after the change are not alike and are not compared as if they
were**: every result before it was calibrated on KIC8462852 alone (10 blocks) or mostly (40 blocks). The adapter's
note on `control_choices` still describes the arrangement split; it is left as it is, because the adapter's code is
part of every stored run's key.

**The blocks that set the high thresholds are all in occupied bands.** Every block with a control run over 20 for
x0004 or x0025 is in a band the lead tool lists:

- HIP17147-078, -082, -088, -089, -108 and -109, at 1254 to 1350 MHz: L-band air-route radar, with GLONASS L2 and
  Galileo E6. The highest control runs are here: x0025 has 448 and 295 in -089 and -088.
- KIC8462852-227, at 2484 MHz: Globalstar downlink.
- KIC8462852-039 and -054, at 1933 to 1979 MHz: PCS mobile downlink.
- HIP17147-157, at 1490 MHz: aeronautical telemetry.

Six of HIP17147's 30 clean blocks are in the radar band (1215 to 1400 MHz), and all six were among the 40. Counted
apart (the domain's `measures`, which every stage records as `project_measures` from 19 December):

| Control runs over the 40-block threshold | x0004 | x0025 |
|---|---|---|
| The 6 radar-band blocks (24 runs) | 9 | 12 |
| The other 34 blocks (136 runs) | 6 | 5 |

So it is the radar band, more than the star, that sets the threshold, and a threshold set where there is no pulsed
radar does not hold where there is. The blocks keep the project's own classes (crowded means more than
matched.CROWDED_HITS narrowband hits, which pulsed radar does not raise). The clean class is the one used everywhere else
in the project, its sealed final blocks included, so it is not changed for research alone. Instead the block split
and the interleaved order make the threshold hold across both kinds of block, and the radar count shows how much of a
false rate comes from the radar band.

The gaps that start at 4.8 are re-run this way, 40 blocks a class, no model, in the re-test copy: x0002, x0004,
x0025, x0021 and x0005 on the pin; x0032, x0033 and x0036, made on 454d1e3, on 454d1e3 (copied from pass2 without
their stages).

**x0002 under the new settings (19 December).** On 40 blocks a class with the block split and the stars interleaved,
x0002 has no gap: threshold 60.30; the detector finds 25%, 17% and 23% at strengths 19, 75 and 300 (the baseline 0
to 3%); 0 of 20 held-out runs are over. Its gap at 19 to 300 on 10 blocks was what confirmed it and made its search
owed. With common's agreement, its search in pass2 (live12-x0002-search) was taken off the queue, so no search is run
on a gap that does not hold. The next live cell is queued after x0035's test instead.

**Pending pass2 steps dropped where the 40-block re-run finds no gap (rule agreed with common, 20 December).** A
40-block re-run under the block split is a stronger test than a 20-block one, and a 20-block run cannot overturn it.
So where it says no gap, the hypothesis's pending steps in pass2 are taken off the queue:

- x0002: its search (19 December).
- x0025: no gap (threshold 60.55; 31% at 4.8; at 75 and 300 it finds 99%, but the baseline finds 65% and 53%; held-out
  1 of 20; 11 of 24 radar-block control runs over, against 2 of 136 elsewhere). Its pass2 test and search are dropped.
  Its pass2 record reads "no gap", so the owed-independent run has nothing of its to write.

The owed chain was queued again in the same order without them (live13-*, then the next cell, live18-cell).

**A retry for block reads (20 December).** Twice (x0035 on 17 December, x0021 on 20 December) a worker read a block's
look file short, though every look file checks whole: a passing read fault on /mnt/c. Common's 98d37c0 starts a
worker whose loading of the block failed once more after 5 s. The change is to engine.py only, outside every stage key,
so no stored stage is affected. It is committed in each engine's worktree on a local branch: f0e82df
(pin-d33376b-retry, the same change by hand on d33376b) and 31fedb9 (main-454d1e3-retry, a cherry-pick on 454d1e3).
Results from jobs started after that record f0e82df or 31fedb9 as the engine's commit.
Common's 992b487 followed the same day: a block whose model code goes over its wall time on under half its CPU
time (a busy computer, as SungrazerYoke's x0035 met while this project's workers ran) is run once more after 60 s; a
second time stops the stage as before. Also engine.py only. It is on the same branches as d8986ec (pin, a cherry-pick
whose test file conflict was settled by appending its one test) and 39d69a8 (454d1e3), which jobs started from then
on record.
On 21 December the load retry outlasted a 5 s wait no longer (x0032's independent stage: two blocks read short,
one of them again 5 s later, with WSL 8 GB into swap), so common's 77e369e tries a block that fails to load again
after 60, 300 and 900 s before the stage fails. engine.py only. On the branches as c95049f (pin, its engine.py taken
over the hand port; the pin lacks the test it edits) and 75635a1 (454d1e3).
The same day a read for a block's fingerprint failed the same way (live13-x0021-search, ENOMEM in the engine
process): this project's own fingerprint() now hashes a file again after 60, 300 and 900 s (811aa35), and common's
file_fingerprint, which this project does not use, does the same since ba107dc (on the branches as 64e0975 and
139e052). Neither changes a hash, so no stage key moves.

### live15-cell: x0038 to x0042 (17 to 20 December 2026)

The cell stopped at 10:31 UT on 20 December at the weekly stop (83% of the week used, against the stop at 75%), while
it was waiting to ask for x0043, which was never written. It began before the settings change of 19 December, so
these results are under the arrangement split.

| Hypothesis | Outcome | Gap (clean) | Gap (crowded) | Leads | Outside known bands |
|---|---|---|---|---|---|
| x0038 jamming-avoidance lattice | gap, leads (exploratory) | 19 | 75, 300 | 196 | 0 |
| x0039 shared metabolism | gap, leads (exploratory) | 19, 75 | 75, 300 | 200 | 0 |
| x0040 random-walking line | gap, leads (exploratory) | 19 | 19, 75, 300 | 20 | 2 |
| x0041 spur forest | failed at the crowded stage: the worker did not answer in 1 h on a busy computer | 19 | | | |
| x0042 spore rain | failed at the crowded stage: a block read short (before the load retry) | 19 | | | |

x0041 and x0042 have their crowded stages queued again (live19-x0041-test, live19-x0042-test: OP_S 4 h, both
retries), with no model asked. x0040 gets a block-split re-run at 40 blocks (retest13-x0040) before its leads count.

x0040's two places outside the bands are in clean KIC8462852 blocks, near the two checked before:
2018.371 MHz in KIC8462852-068 (score 1.70, replicated; x0027's 2020.595 there was gain drift) and 2031.413 MHz in
KIC8462852-072 (score 1.59, replicated; x0005's 2029.661 there was nothing). Neither carries excess ON power: in a
2,048-channel window ON is 1.33% and 1.37% brighter than OFF, the same as the block's median window (1.33% and 1.35%;
z 0.2 and 0.4 raw, 0.0 and 0.4 with a line removed). x0040 looks for a narrow line wandering across spectra, so the
peaks were also taken with its own 8-channel bins: the mean per-spectrum peak over the window's median is
1.122, 1.127, 1.118 ON against 1.114, 1.122, 1.124 OFF at the first place (z 0.9, 26th of 127 windows) and
1.115, 1.119, 1.116 ON against 1.120, 1.113, 1.122 OFF at the second (z -0.8, 103rd of 127). Each look's level at
the places rises and falls with a band in the middle of the block (correlation 0.5 to 0.9 across the 16 spectra):
the whole receiver's gain drifting. Nothing follows the cadence, so neither is a lead. The checks are
tools/research_lead_onoff.py (power, slope, gain drift) and tools/research_lead_peaks.py (narrow peaks by look).

### The 40-block re-runs under the block split, and the cells since (27 December 2026)

**The eight gaps that started at 4.8, and x0040, on 40 blocks a class** (the block split, the stars interleaved, no
model; data/explore_common_retest, its register's last 40-block record for each). x0002, x0004, x0025, x0021 and
x0005 ran on the pin; x0032, x0033, x0036 and x0040 on 454d1e3. The share is the detector's at the gap's lowest
strength, with the baseline's in brackets. The radar column counts calibration and held-out control runs over the
threshold in the 6 radar-band blocks (24 runs) and in the other 34 (136 runs).

| | Threshold | Clean gap | Share at its lowest | Held-out clean runs over | Over: radar / other | Crowded gap (threshold, held-out over) | Stands as |
|---|---|---|---|---|---|---|---|
| x0002 | 60.30 | none | 19: 25% (0%) | 0 of 20 | 5 / 9 | not run | no gap; search dropped (19 Dec) |
| x0004 | 29.02 | 75 to 300 | 100% (0%) | 1 of 20 | 6 / 6 | 300 (252.49, 1 of 15) | gap; independent agrees at 75 to 300; 22 leads, all in known bands |
| x0025 | 60.55 | none | 4.8: 31% (0.8%) | 1 of 20 | 11 / 2 | not run | no gap; test and search dropped (20 Dec) |
| x0021 | 2.05 | 19 | 100% (0%) | 0 of 20 | 5 / 8 | 19 to 300 (7.30, 3 of 15) | gap at 19 only (at 75 and 300 the baseline finds 100% too) |
| x0005 | 1.45 | 19 to 300 | 99% (0%) | 3 of 20 | 5 / 10 | 19 to 300 (2.29, 3 of 15) | gap |
| x0032 | 11.94 | 19 to 300 | 75% (0%) | 3 of 20 | 5 / 11 | 75 to 300 (8.19, 2 of 15) | gap, independent agrees at 19 to 300; not searched |
| x0033 | 8.24 | 19 to 300 | 82.5% (0%) | 4 of 20 | 2 / 17 | 75 to 300 (31.19, 0 of 15) | gap, independent agrees at 19 to 300; not searched |
| x0036 | 5.91 | 75 to 300 | 67.5% (0%) | 1 of 20 | 9 / 3 | 300 (3.03, 1 of 15) | gap, independent agrees at 75 to 300; not searched |
| x0040 | 1.80 | 19 | 98% (6%) | 3 of 20 | 2 / 15 | 19 to 300 (3.32, 2 of 15) | gap at 19 only (at 75 and 300 the baseline finds 40%); independent agrees |

Every false rate is "insufficient": 20 held-out runs cannot show 10% (30 are needed). None of the seven gaps besides
x0002 and x0025 is lost at 40 blocks. x0021's and x0005's 40-block records here have no independent version, but
pass2 has one for each that agrees (x0021 on 25 December, x0005 on 21 December). x0004's gap dropped from 4.8 to 75,
as on 19 December, and x0036's from 4.8 to 75. By the rule of 20 December no pass2 step is dropped, since all of these
gaps hold.

**The live cells since 19 December** (data/explore_common_pass2):

| | Engine | Clean gap (20 blocks) | Result |
|---|---|---|---|
| x0041 spur forest (live19-x0041-test) | 454d1e3 | none | no gap |
| x0042 spore rain (live19-x0042-test, then its independent version and search) | 454d1e3, 2371600 | 19 | gap at 19; independent agrees; 12 leads, all in known bands |
| x0021 key-reuse hopper (live13b-x0021-search) | 64e0975 | 19 | gap at 19; independent agrees; 200 leads, all in GNSS L5/E5 |
| x0043 hidden sparsity ladder (live18-cell) | 454d1e3 | none | no gap |
| x0044 bunched band | 454d1e3 | 19, 75 | independent agrees; 23 leads, all in known bands |
| x0045 periodic power modulation | 454d1e3 | 75, 300 | independent agrees; 9 leads, all in known bands |
| x0046 picket-fence comb | 454d1e3 | 19, 75 | independent agrees; 11 leads, all in known bands |
| x0047 mirror-symmetric band | 454d1e3 | 19 | independent agrees; its search failed (detect over its 120 s on a search block) |
| x0048 frozen spectral fingerprint | 454d1e3 | 19 to 300 | independent agrees; 14 leads, all in known bands |
| x0049 shuffled-page carousel (live20-cell) | 2371600 | 19 to 300 | independent agrees; 15 leads, all in known bands |
| x0050 visual-cryptography shares | 2371600 | 19 | independent agrees; 11 leads, all in known bands |
| x0051 quiet-band fluctuation deficit | 2371600 | 4.8 to 300 | independent agrees; 9 leads, all in known bands |
| x0052 palindromic flash pairs | 2371600 | 19 | awaiting its independent version: live20-cell was stopped by the weekly stop (27 Dec, 13:45 UTC) |

No lead from these cells lies outside the bands research_lead_bands.py lists, so none is followed up.

**The seeds on v0.1.1 (23 to 25 December).** Both worktrees took common's v0.1.1 (the pin at a47876d, main at
2371600) and the four seeds ran on each (data/explore_common_v011_pin and _main). The two engines agree on every seed
in everything but cost. Against the seed runs of 14 December (explore_common_move_pin and _main), seed_edge_tone fails
the same way, seed_noise_only and seed_textbook_tone are still "no gap", but seed_flat_band goes from a gap at 19 to 300
to no gap. That is the settings change of 19 December, not v0.1.1: with the stars interleaved, a seed's third block is
HIP17147-078, in the radar band, where it was KIC8462852-039. Its control runs set the threshold at 592.69 (15.99
before), and at that threshold the detector finds a third of the plants at 300 and none below.

**The seeds' blocks fixed (27 December).** The seeds are the comparison's positive and negative controls, so their
blocks must not move with the order the live cells use. With `SSY_RESEARCH_SEED_BLOCKS=fixed`, set only for seed
runs, the domain lists a class's blocks target after target and leaves out every block in the radar band (c1c2c02).
The first three clean blocks are then KIC8462852-017, -032 and -039, those of the 14 December seed runs, and the
crowded class (HIP17147 alone) is unchanged. Every later seed comparison runs with it, the next one included; the
domain file is not in any stage key, so no stored stage moves.

## The stricter half's threshold, rejudged on the stored stages (28 December 2026)

AIResearchYoke 1de7d1c changes the block split: the threshold and cut in use are now the stricter of the even and odd
halves', so every block enters them. Before, the even blocks alone set them, and with the blocks in a fixed order the
odd blocks never did. Held-out false rates are still judged at the even half's threshold, so no false-rate verdict
moves. `tools/research_rejudge_halves.py` reads the stored stages with that engine's own functions (no worker, no
model) and recomputes each stage's gap at both. It leaves out stages recorded under the arrangement split (the stages
before 14 December), which the change does not touch, and stages whose threshold was given by an earlier stage.

- **Stages rejudged:** 53 recorded under the block split (34 in pass2, 16 in retest, 3 in each of the v0.1.1
  folders), plus R4's 3 seed stages. In every one the recomputed even-half threshold equals the recorded threshold.
- **Which half is harder:** the odd half in 15 of the 53 R5 stages, and in none of R4's 3.
- **Gaps that move** (each still has a gap, so no outcome changes):

| hypothesis | stage | gap, even half | gap, stricter half | threshold |
|---|---|---|---|---|
| x0008_mutate (pass2) | crowded | 4.8, 19, 75 | 19, 75 | 51.54 to 61.11 |
| x0035_explain (pass2) | clean | 4.8, 19, 75, 300 | 19, 75, 300 | 2.15 to 4.83 |
| x0032_explain (retest) | crowded | 75, 300 | 300 | 8.19 to 21.70 |

The baseline's cut moves in none of them. From the next R5 cell and the next R4 cell, the engine is pinned at 1de7d1c.
