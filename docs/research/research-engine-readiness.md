# Ready for a first live cell? (common's MIGRATING.md step 6)

Written 5 December 2026 and updated with the full comparison the same day, for Ryan's decision. The cell would be six hypotheses, two each from Fable, Opus and
Sonnet, through common's research engine on this project's blocks. Nothing here starts it: who
says go is under the next heading.

## When live research runs

Only in the last two or three days of the week, if Ryan has spare credits. The week resets on Sunday at 16:00.

Within that window, under the 75% weekly stop and with the domain's `ready()` passing, the go comes from common's
coordinating session, not from Ryan each time (Ryan, 11 December 2026: "i want you to be able to say go to the 3
research sessions and co-ordinate the research"; confirmed 12 December). Still Ryan's: raising the stop, running
outside the window, and the Fable burn, which is on hold.

## What a hypothesis costs here

Measured in the full comparison ([research-engine-migration.md](research-engine-migration.md)): the four seeds
on ten blocks a class through common `b8ec42f`, two block workers, 5 December. The machine was shared with
another project's jobs.

| | Time a block, first hypothesis on it | Later hypotheses (pipeline reused) |
|---|---|---|
| clean (KIC 8462852, 10 blocks) | 4-24 min | 1-10 min |
| crowded (HIP 17147, 10 blocks) | 10-32 min; blocks 41, 53, 54: 0.7-0.9 h; block 60: 4.0 h | block 60: 1.8 h |

The pipeline on a block's plain looks and controls runs once and is reused by every later hypothesis, so the
first hypothesis on a block pays most.

- **Stops at the clean stage** (no gap, the usual case): 8-30 min wall at two workers (noise only, textbook tone).
- **Goes the whole way** (crowded stage, then waits for an independent version): 3.5 h (flat band) to 6.9 h
  (edge tone, which ran first and paid for the pipeline). HIP 17147 block 60 sets the length, since one block
  runs on one worker. The old engine took 5.3 h and 6.3 h.

For the cell of six, on blocks the comparison has already run: about 8 h wall if four stop at the clean stage
and two go the whole way, and about 21 h if all six do (hypotheses run one after another). That excludes the independent versions' tests
and the cross-tests, each a clean-stage run.

## Memory

- **Each sandboxed call**: at most 1.7 GB (planting, which holds copies of the six looks), 0.8 GB for a
  detector. The limit is 6 GB a call.
- **The whole tree** (engine, two workers, their children), sampled every 5 s for the whole 11-hour run, crowded
  blocks included: at most 5.3 GB and 9 processes, about 2.6 GB a worker.
- **The machine**: WSL had 35 GB, about 31 GB free when quiet, and 16 threads. Since the restart of 12 December
  it has 22 GB, about 20 free when quiet.

**Workers: three since 12 December.** Three take 8-10 GB, beside SungrazerYoke's two workers and one Tradingbots job at
a time. The number changes no result: it is in neither the key of a kept block nor that of a kept baseline.

**Before that, four, while WSL had 35 GB.** At the measured 2.6 GB a worker (3.2 GB if a worker and its largest call peak together),
four take 10-13 GB. SungrazerYoke's five workers have peaked at 16.4 GB, so both projects at once would take
about 27 GB of WSL's 35. Six (16-19 GB) would fit only on an otherwise quiet machine. More workers shorten the crowded
stage only up to block 60, which takes one worker 2-4 h on its own.

**Shared memory: the safeguard so far.** On 6 December WSL ran out of memory. Another project's backtest
held 16.7 GB and five `research.stream` processes about 10.5 GB, leaving 2 GB of 35. The fresh-block check
died at its first block, and a later read of a look file over `/mnt/c` came back short. WSL later stopped
answering for hours, and the computer had to be restarted.
- cj shares CPU threads between projects but not memory. `bigmem` is one project's own exclusive resource, not
  a shared measure.
- Until cj has one, every engine job here starts through `tools/research_when_memory.sh 11:3,8:2`: three workers
  (at the measured 2.6-3.2 GB each) once WSL has 11 GB free, or two if it has only 8. Below that it waits.
- The engine's own limit (MEM_GB 6 a call) stops one call running away, not several projects at once.
- The fix that covers every project is a memory reservation in cj, like its CPU one: `--needs mem:GB`, started
  only when what is reserved fits and that much is free. That is common's code; it goes to common when its session is next running.
- A ceiling on WSL itself (`.wslconfig`) would cover every project on the computer, so it is Ryan's call.

## Model calls

Each hypothesis gets a proposal and, unless it fails, its lessons. An independent version is asked for when
there is a gap. The critic (with web search) runs on every fourth request, not every hypothesis. That is 13-19
calls for the cell. No seed is owed an independent version any more: the edge tone is refused at planting and the
flat band was stopped by its false rate. They go through the Claude subscription, which stops at 75% of the
weekly limit.

## Settings proposed for the cell (step 4: Ryan decides)

| Setting | Proposed | In the comparison | Note |
|---|---|---|---|
| CLASSES | clean, crowded | the same | crowded is HIP 17147 only |
| REQUIRED | clean | clean (engine default) | a gap in crowded data is recorded apart, not required |
| REPLICATE | clean | clean (engine default) | the independent version is tested on clean blocks |
| SEARCH | where_gap | where_gap (default) | |
| CONTROL_SPLIT | arrangement | arrangement | the runs that test the threshold come from the same blocks, so they are correlated |
| FALSE_RATE_GATE | stop_failed | record | stops a hypothesis only on a "failed" verdict; "insufficient" goes on. In the full comparison the edge tone's clean verdict was "failed" (7 of 20 held-out runs over), so this gate would have stopped it at the clean stage |
| TEST_BLOCKS, RATE | 10, 0.1 | 10, 0.1 | RATE is a run in common (by design: one search of one block) and was a block in the old engine (four runs), so common allows four times as many runs over. Which suits this data is Ryan's choice (below) |
| SCREEN | off | off | |
| PUBLISH, RECEIVE | off, on | off, on (default) | |
| PROPOSERS | Fable, Opus, Sonnet | not set: common's default is Opus and Sonnet | Ryan put Fable in the rotation on 4 December; the domain sets it after the comparison |

Ten blocks a class is screening, not proof. The edge tone shows why. It had a crowded gap on HIP 17147's
first three blocks in the old engine and none on all ten. In common's engine it has one on all ten, but only
because RATE counts runs rather than blocks: two control runs, arrangement 0 of blocks 53 and 54, score far over
the rest. If those are false alarms a search would really meet, counting runs is right and the gap stands. If they
are a property of those two blocks, counting blocks is right and the gap goes. Common has put this to Ryan. The
data lean to a property of the blocks. Arrangement 0 contrasts the session's first half with its second. On the
true, interleaved cadence the detector scores under 1 on both blocks
([research-engine-migration.md](research-engine-migration.md)).

**The false rate cannot be shown at 0.1 with these blocks.**
- With "arrangement", 10 blocks give 20 runs that test the threshold. Twenty runs with none over give an upper
  bound of 2.996/20 = 0.15 a run, not 0.1; showing 0.1 needs 30 runs with none over.
- The runs come from the same blocks, so they are not independent.
- With "block", one run of each odd block tests it: 30 independent runs need about 60 blocks.

What could show it is a larger detector-only check for hypotheses with a gap. It would freeze the threshold, use
blocks kept apart from development, plant nothing new, and leave the sealed blocks for `discovery.py final`.
That belongs in common's engine. Common has put it to Ryan as his decision, for after the cell; it is not built.

## Still to finish before the cell

1. **The full comparison** (step 3): done on 5 December. Every measurement compared is the same on all 60 blocks (scores within 1e-9, counts,
   changed looks, verdicts; the planted arrays not byte for byte), and
   every stage difference is explained. One is a rule that differs by design: the false rate counts runs in
   common and blocks in the old engine. That rule gives the edge tone a crowded gap (above). Then comes the
   second pass, with the settings common chooses. Its memory figures set four workers (above).
2. **The settings, with Ryan** (step 4): above, with the false rate's unit for this data.
3. **Common's newer commit**: done. `7c1f70f` is pinned in `~/common-7c1f70f` (5 December), and the engine
   tests and sandbox probes pass against it (17 of 17, questions() included). It brings exact Poisson bounds at
   large counts, a seed retested when what it rests on changes, and waiting independent versions asked for first
   (item 5). Its FORMAT is still 3, and a stored block's key holds neither the stage arithmetic nor the domain
   file. So the second pass reuses the comparison's block measurements, and only the stage summaries are
   recomputed. The domain sets WORKERS = 4.
4. **The domain's questions()**: built (`tools/research_questions.py`). It gives the old engine's question word
   for word: the KIC 8462852 session's 389 unconfirmed events, 332 seen in one ON look and 57 in two (tested
   against `explore.one_look_events`). Done: the domain calls it and sets PROPOSERS (Fable, Opus, Sonnet),
   checked inside WSL. It was held back while the comparison ran, since common records the domain file's hash.
5. **The seeds' two independent versions.** At `b8ec42f` a live run asked for an independent version only for
   the hypothesis it had just taken. The old engine asked for the waiting ones first
   (`explore.pending_independents`). Common added this in `e9a0d48`: a live run first asks every row whose
   independent stage is pending, a seed's from the proposers in turn and any other's from a model other than
   its proposer, and marks its inbox request taken. Closed by the pin (item 3).
6. **The go** for the live calls: given 11 December. Later cells take common's (above).

Added on 5 December, before the cell:
- the cell runs in the second pass's folder (`data/explore_common_pass2`), agreed with common. There no seed is
  owed anything: the edge tone was refused at planting, and the flat band was stopped by its failed false rate
  (a stopped row has no independent stage, confirmed in common's code). So the cell is new proposals only:
  13-19 model calls, not 15-21. It runs on common
  `d33376b` or later, whose sandbox dies with its engine however the engine ends. The second pass's pin,
  `7c1f70f`, could leave workers running after a stop; on a stop, check with `pgrep -af ssy-judge` and kill
  them.
- plantings within the search's blind ends (about 420 channels at each end of the slice) are refused, and the
  brief says so. The edge tone's gap was that blind spot, so its owed independent version tests nothing new.
  Asking for it would spend a model call on a refused idea.
- the new controls are checked on the next 20 blocks of each class (`SSY_RESEARCH_SKIP=10`), which played no
  part in choosing them.

Not blocking the cell:
- the four sandbox holes in the old engine's worker (`explore_worker.py`; `judge_worker.py`'s were closed on
  7 December). Common's engine has its own hardened sandbox, which its probes test on this project's data, and
  the cell runs there.
- the discovery scorer's check, which passed on all 120 blocks on 5 December and is run again after the
  worker's change on 7 December (the check runs the production test in-process, so only its code
  fingerprint moves).

## The Fable burn (11 December 2026)

Relayed by common's coordinating session as "Ryan says:": "when trading bots is ready i want everyone to burn as
many fable credits as they can then i will use that token for a reset". It starts when the coordinator relays
that Tradingbots is ready; until then nothing runs.

- A burn run sets `SSY_RESEARCH_PROPOSERS=claude-fable-5-2`. The agreed rotation (Fable, Opus, Sonnet) stays the
  default. Common's engine asks Opus for a Fable hypothesis's independent version and critic, so a cell is two
  Fable requests plus a few Opus calls.
- The end-of-week rule above was about using spare credits. A burn followed by a reset is that, so his words
  cover a burn on any day of that week.
- This project burns slowly. A hypothesis is tested for hours (up to 4 h for a crowded block), so with four
  workers its model calls come a few an hour at most. Running more workers needs WSL memory, which the three
  projects share during a burn (the job waits for 14 GB free).

On hold, 11 December 2026 (relayed as "Ryan says:"): "its valid until until the 9th of march maybe a point will
come before then that will better use the burn. lets leave it for now. maybe use it next week." Tradingbots being
ready no longer starts it; it waits for his word. The switch stays, and changes nothing unless set.

## A final test, when one comes (noted 11 December 2026)

Common has a shared final test, `~/common/research/final.py` (e053fd4): a declared budget of families, each frozen
by its files' SHA-256 and tested once at alpha divided by that number, a one-sided t on units this project
computes from sealed data, prospective units reported but never tested, and a ledger. When a final test of a
research finding comes up here, it uses that, and anything that does not fit goes back to common.
