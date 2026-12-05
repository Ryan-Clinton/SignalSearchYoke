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

## Not done yet

- Step 3's full comparison (running), then the same with the settings common chooses.
- The old engine queued one unexplained observation for its proposers (the KIC 8462852 session's unconfirmed
  events, `explore.one_look_events`); the domain has no `questions()` yet.
- `ready()`, which a live run calls, asks the Windows environment whether `discovery.py check` has passed for
  today's code and blocks, as the old engine did. The check passed on 5 December (all 120 blocks); `ready()`
  itself has not been called yet.
