# Ready for a first live cell? (common's MIGRATING.md step 6)

Written 5 December 2026, for Ryan's decision. The cell would be six hypotheses, two each from Fable, Opus and
Sonnet, through common's research engine on this project's blocks. Nothing here starts it: model calls need
Ryan's go.

## What a hypothesis costs here

Measured in the small comparison ([research-engine-migration.md](research-engine-migration.md)). It ran on
common `b8ec42f`, with two block workers and the machine otherwise quiet. The blocks were three clean and three
crowded (HIP 17147 blocks 3, 12, 22).

| | Wall time a block | Of which the pipeline (baseline) |
|---|---|---|
| clean (KIC 8462852) | 8-12 min | about 70% |
| crowded (HIP 17147 3, 12, 22) | 10-23 min | about 70% |

HIP 17147's busiest blocks (41, 53, 54) took the old engine 30-50 minutes each. The three blocks here are not
the busiest, so the crowded figures are a floor. The pipeline on the plain looks and the controls now runs once
a block and is reused by later hypotheses. On the same six blocks, flat band took 20% less time than edge tone,
which ran first.

A hypothesis at the engine's 10 blocks a class, two workers:

- **Stops at the clean stage** (no gap, the usual case): about 45-60 min wall, about 1.5 CPU-hours.
- **Goes the whole way** (crowded stage, an independent version on clean blocks, three cross-tests): about 3-5 h
  wall and 6-9 CPU-hours. The old engine took 5.3 h (edge tone) and 6.3 h (flat band) while sharing the machine.

For the cell of six: about 8-12 h wall if four stop at the clean stage and two go the whole way, and up to about
30 h if all six go the whole way. That is at two workers. The machine has 32 threads, and more workers would
shorten it if memory allows (below).

## Memory

- **Each sandboxed call**, from the engine's own record of every call: at most 1.6 GB (planting, which holds
  copies of the six looks), 0.8 GB for a detector. The limit is 6 GB a call.
- **The whole tree** (engine, two workers, their children), sampled every 5 s: at most 4.4 GB and 9 processes.
  The sampler started late, so it covered only the last 30 minutes of the run: noise only, textbook tone and a
  cross-test, on clean blocks. The full comparison is sampled from its start
  (`data/explore_common_full/memory.tsv`), crowded blocks included, and its peak will replace this figure.

## Model calls

Three or four a hypothesis: the proposal, the lessons, the critic (with web search), and an independent version
when there is a gap. That is 18-24 for the cell, through the Claude subscription, which stops at 75% of the weekly
limit. Two independent versions are already waiting from the seeds (edge tone and flat band). The engine asks
for those first.

## Still to finish before the cell

1. **The full comparison** (step 3, running under cj): the four seeds on 10 blocks a class through common's
   engine, against the old engine's stored run, every difference explained. Then the same with the settings
   common chooses.
2. **The settings, with Ryan** (step 4): the classes (crowded is HIP 17147 only), REQUIRED, REPLICATE,
   CONTROL_SPLIT and FALSE_RATE_GATE. With CONTROL_SPLIT "arrangement" and 10 blocks, 20 control runs test
   the threshold. Showing a false rate of 0.1 a run needs 30, so every verdict will read "insufficient" unless
   that changes.
3. **Common's newer commit**, `d61729d`, after the comparison. It has fixes this project already has: Poisson
   bounds past a count of about 745, and seeds retried by what they rest on. Pin it, then rerun the engine tests
   and probes.
4. **The domain's questions()**: the old engine gave its proposers one unexplained observation, the KIC 8462852
   session's 389 unconfirmed events. The domain does not yet.
5. **Ryan's go** for the live calls.

Not blocking the cell:
- the four sandbox holes in this project's old workers (`judge_worker.py`, `explore_worker.py`). Common's
  engine has its own hardened sandbox, which its probes test on this project's data, and the cell runs there.
- the discovery scorer's check, which passed on all 120 blocks on 5 December.
