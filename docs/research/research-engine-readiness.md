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

Each hypothesis gets a proposal and, unless it fails, its lessons. An independent version is asked for when
there is a gap. The critic (with web search) runs on every fourth request, not every hypothesis. That is 13-19
calls for six hypotheses, plus the two independent versions the seeds are owed (edge tone and flat band): 15-21
for the cell. They go through the Claude subscription, which stops at 75% of the weekly limit. From common
`e9a0d48` a live run asks for every waiting independent version first.

## Settings proposed for the cell (step 4: Ryan decides)

| Setting | Proposed | In the comparison | Note |
|---|---|---|---|
| CLASSES | clean, crowded | the same | crowded is HIP 17147 only |
| REQUIRED | clean | clean (engine default) | a gap in crowded data is recorded apart, not required |
| REPLICATE | clean | clean (engine default) | the independent version is tested on clean blocks |
| SEARCH | where_gap | where_gap (default) | |
| CONTROL_SPLIT | arrangement | arrangement | the runs that test the threshold come from the same blocks, so they are correlated |
| FALSE_RATE_GATE | stop_failed | record | stops a hypothesis only on a "failed" verdict; "insufficient" goes on |
| TEST_BLOCKS, RATE | 10, 0.1 | 10, 0.1 | |
| SCREEN | off | off | |
| PUBLISH, RECEIVE | off, on | off, on (default) | |
| PROPOSERS | Fable, Opus, Sonnet | not set: common's default is Opus and Sonnet | Ryan put Fable in the rotation on 4 December; the domain sets it after the comparison |

Ten blocks a class is screening, not proof. The edge tone shows why: it had a crowded gap on HIP 17147's first
three blocks and none on all ten.

**The false rate cannot be shown at 0.1 with these blocks.**
- With "arrangement", 10 blocks give 20 runs that test the threshold. Twenty runs with none over give an upper
  bound of 2.996/20 = 0.15 a run, not 0.1; showing 0.1 needs 30 runs with none over.
- The runs come from the same blocks, so they are not independent.
- With "block", one run of each odd block tests it: 30 independent runs need about 60 blocks.

What could show it is a larger detector-only check for hypotheses with a gap. It would freeze the threshold, use
blocks kept apart from development, plant nothing new, and leave the sealed blocks for `discovery.py final`.
That belongs in common's engine. Common has put it to Ryan as his decision, for after the cell; it is not built.

## Still to finish before the cell

1. **The full comparison** (step 3, running under cj): the four seeds on 10 blocks a class through common's
   engine, against the old engine's stored run, every difference explained. Its memory figures set the number
   of workers. Then the same with the settings common chooses.
2. **The settings, with Ryan** (step 4): above.
3. **Common's newer commit**, `e9a0d48` or later, after the comparison. `d61729d` brings exact Poisson bounds
   at large counts, and a seed retested when what it rests on changes. `e9a0d48` makes a live run ask for
   waiting independent versions first (item 5). Then rerun the engine tests and the sandbox probes. Its FORMAT is still
   3, and a stored block's key holds neither the engine's stage arithmetic nor the domain file. So the
   comparison's block measurements are reused, not run again; only the stage summaries are recomputed.
4. **The domain's questions()**: built (`tools/research_questions.py`). It gives the old engine's question word
   for word: the KIC 8462852 session's 389 unconfirmed events, 332 seen in one ON look and 57 in two (tested
   against `explore.one_look_events`). The domain calls it, and sets PROPOSERS, once the comparison ends. Common
   records the domain file's hash with every run, so editing it during the comparison would show in its
   provenance.
5. **The seeds' two independent versions.** At `b8ec42f` a live run asked for an independent version only for
   the hypothesis it had just taken. The old engine asked for the waiting ones first
   (`explore.pending_independents`). Common added this in `e9a0d48`: a live run first asks every row whose
   independent stage is pending, a seed's from the proposers in turn and any other's from a model other than
   its proposer, and marks its inbox request taken. Pinning `e9a0d48` or later (item 3) closes this.
6. **Ryan's go** for the live calls.

Not blocking the cell:
- the four sandbox holes in this project's old workers (`judge_worker.py`, `explore_worker.py`). Common's
  engine has its own hardened sandbox, which its probes test on this project's data, and the cell runs there.
- the discovery scorer's check, which passed on all 120 blocks on 5 December.
