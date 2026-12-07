# AI-led method discovery: what can be run here, and at what cost

Looked into on 2 December 2026, after M04 ([method-originality.md](../method-originality.md))
found the detector's parts published and the cadence test the distinct part,
with 2016's false candidates its known weakness. The question: which of the
published ways of using AI to find new methods could be tried on this
project with the subscriptions already held (Claude, and OpenAI's), for
free, or for little. Nothing here has been installed or run.

## What the published systems have in common

The systems that produced checked results (AlphaEvolve, ShinkaEvolve,
DeepEvolve, Google's Co-Scientist) share one piece: **an evaluator the model
cannot argue with**. Candidate programs are written by a model, run, scored
by fixed code, and the best kept as parents for the next. The models are
replaceable; the evaluator is the project's own.

Here the evaluator mostly exists already: planted signals, matched
false-candidate rates (`matched.py`), the independent setigen planting, and
sessions of light (2017) and heavy (2016) interference.

## The options

| Option | What it gives | Cost | Verdict |
|---|---|---|---|
| Separate deep-research sessions in each assistant, kept apart until each has written its proposals | ideas from more than one model without one anchoring the other | included in both subscriptions (monthly limits) | **do** |
| Asking each to prove and to disprove the same proposal (Google's "balanced prompting") | fewer ideas that only sound new | nothing | **do** |
| An evolution loop run by Claude Code headless (`claude -p`) or OpenAI's Codex CLI, each signed in with its subscription | AlphaEvolve's loop, with the assistants already paid for writing the candidates | included, within each plan's usage limits; whether Codex's non-interactive runs draw on the plan was not confirmed | **do, once the evaluator is ready** |
| OpenEvolve (open-source AlphaEvolve) | a ready loop and program database | needs a pay-per-token API, not a chat subscription. Its own estimates: Gemini 2.5 Flash about $0.01–0.05 an iteration, Pro $0.08–0.30, so 100 iterations about $1–30. Gemini's free API tier can also be used, at low rate limits | **cheap fallback** |
| ShinkaEvolve (Sakana AI) | the same, built to need few evaluations (about 150 on its circle-packing test); picks between several models by cost | API calls; Sakana's ICFP case: 320 trials for about $60 | **cheap fallback**, if evaluations turn out slow |
| DeepEvolve | literature research fed into the evolution loop | its requirements were not found; open source | **read the code first** |
| Google Labs: Hypothesis Generation (from Co-Scientist), Computational Discovery (from AlphaEvolve and ERA), and the Co-Scientist Workbench | Google's own tournament and algorithm search | free to ask for: an "Express interest" button on each at labs.google/science, the Workbench's early access apart; access opened gradually. No degree or affiliation required; the intended-use policy names physics and computer science, though it was validated mostly in life sciences | **applied** on 2 December 2026 for the Workbench, Hypothesis Generation and Computational Discovery; an answer by email if chosen. Access, if granted, comes through an eligible Google AI plan subscription. Computational Discovery fits best, as it scores algorithms by the user's own metric |
| Gemini Deep Think | Google's strongest reasoning mode | Google AI Ultra, about $250 a month | **no**: two strong reasoners are already paid for |
| Kosmos (Edison Scientific) | a 12-hour autonomous research run | 200 credits a run; the free plan gives 10 a month, the paid plan $200 a month; built for biology data | **no** |
| A local model on the GTX 1080 (8 GB) | free generation | only small models fit; weak at new algorithms | **no**: the GPU is better used evaluating |

## Scope

This is a first experiment, not the whole of the question: the detector
(`searching.py`) and its hits are held fixed and a candidate replaces the
cadence test. A candidate may still measure the looks' spectra anywhere, and
since the open count (below) asks only where an event is, an event needs no
hit in any one look: joint detection across the cadence can be tried here.
New detectors, interference models and detection limits would need
evaluators of their own and are not built.

## The scorer: built; checked on real blocks, not yet run in full

`tools/discovery.py`, with `tools/judge_worker.py` (tested offline,
`tests/test_discovery.py`, and against cheating candidates,
`tests/test_discovery_adversarial.py`).

1. **`plan`**: 30 clean and 30 crowded blocks from each of the 2017 and 2016
   matched runs (seed 11), with the class totals their rates are weighted
   by. Reads local records only.
2. **`cache`**: each planned block's six looks kept on disk (float32, as the
   files hold them; the one blanked column made again exactly on loading),
   its planted signals (the published run's, by the same seed), and this
   search's hits on the plain and planted looks. About 2 minutes a block,
   0.4 GB a block, 48 GB in all. Thirty a class, not ten: at 0.1 false
   candidates a block, 20 blocks a session come down to 0, 1 or 2 events,
   too few to rank by.
3. **`plant`**: the same blocks planted again from a seed kept in
   `data/discovery/secret.json` (never committed), their ON looks searched.
   Candidates are scored on these signals, not on the published run's, whose
   seed is in the code. A block gets 1, 3, 10 or 30 of them (the published
   runs plant 110), chosen by the hidden seed, so that how many there are
   does not tell a candidate it is being shown planted looks: a block with
   one looks like the sky with one signal in it. The sealed blocks get a
   seed of their own and a second planting by setigen.
4. **`check`**: the production cadence test through the scorer, block by
   block, against the matched runs' own records, with the real times and the
   published planting: the false counts and every planted signal's status at
   every cut must be equal, and none of its events refused. A pass is
   recorded with the experiment's fingerprint; `evolve.py run --live`
   refuses without one for today's code and blocks. On two blocks so far
   (2017 blocks 14 and 17) the production test came out the same.

   The first full check (4 December 2026, 120 blocks) failed on 7 of
   HIP 17147's crowded blocks (54, 60, 64, 78, 183, 189, 202). Every
   other block came out the same, and on block 54 so did all 110 planted
   signals. The difference was one false candidate in about 2,000 at cuts 8
   and 10. The cause was the data, not the scorer. The matched records are
   from 13 November. On 20 November the reader was corrected to blank the
   DC bin at the coarse channel's middle; 2016's coarse channels are
   1,033,216 channels and its storage chunks 2^20, and before then it
   blanked by chunk. The cache read the blocks with the corrected rule. In
   all 60 of HIP 17147's blocks the two rules blank different channels, so
   the search's hit lists differ by a hit or two near the spike, and in 7
   blocks that moves one candidate. Read again with the old rule, block 54's
   hits sit at the record's indices for all 2,528 member hits of its six
   looks. KIC 8462852 (2019) is unaffected.

   So a block that differs, where the two rules blank different channels and
   whose record predates the change, is read again as its record was. That
   copy is kept apart in `data/discovery/check_blocks/` and used only by the
   check. The block is then compared on it. The scorer keeps the corrected
   reading for everything it scores. A pass lists the blocks compared this
   way.

   Run again on 5 December 2026: 113 blocks came out the same as read, and
   the 7 came out the same on their re-read copies, so 0 of 120 differ,
   with no events refused. The pass is recorded in
   `data/discovery/check_pass.json`. It lets `evolve.py run --live` start,
   but starting the loop is still Ryan's decision.
5. **`score FILE.py`**: a candidate, run in the sandbox, on the hidden-seed
   planting. From the same calls two counts are kept:
   - **open** (what ranks): events are where the candidate says, by
     frequency and drift alone, however it found them. A planted signal is
     recovered when a planted-look event is within 6 Hz and 0.05 Hz/s of it
     and no plain-look event was; false candidates are the plain-look events,
     distinct within 3 kHz (as the published runs counted them). The planted
     looks' own wrong events are counted too and taken off the signals
     recovered: one event is allowed near each planted signal (they lie more
     than 6 kHz apart), every other one counts, as does every event near no
     signal and not in the plain run. Without it, guessing many drifts around
     a hit (one false candidate on the plain looks, inside 3 kHz) or reporting
     more whenever signals are planted would have cost nothing. The
     production test makes 0 to 2 such events a block of 110 signals (its
     split events), so the count costs it about 1.5%. The one event allowed
     near a signal is allowed within 3 kHz, not within the 6 Hz of a
     recovery: it gains nothing unless it recovers the signal, and a
     slightly mismeasured event is then charged once (the signal missed),
     not twice. Beside the 3 kHz count, the wrong choices' guesses are also
     counted one by one, by frequency and drift together (cells of 6 Hz and
     0.05 Hz/s), and reported, not ranked;
   - **production rules** (kept beside it): matched.py's count, with the
     evidence measured by the scorer itself: the event's strongest ON hit
     above the cut, every pair of its ON hits within the production test's
     matching distance, every ON look without a hit showing the track
     (S/N 5) when the scorer measures it. A candidate's own numbers are not
     read.

   False candidates come from two sources: every wrong choice of three ON
   looks (19), **each shown in time order** (the looks in position order get
   the cadence's start times in order: with their real times, a wrong choice
   was the only kind out of order, and a candidate returning nothing then
   scored no false candidates at no cost), and the true choice on the plain
   looks (real sky, real order, nothing planted). The matched cut is the
   lowest from which both stay at 0.1 a block or under, every higher cut too.
   Ranked by sessions matched, then the mean share recovered (less the
   extra events), then the lowest false rate. Every rate and share keeps its bootstrap interval,
   recovery is split by class, and each candidate is compared with the
   production test block by block (paired, each at its own cut).
6. **Stages**: `--stage quick` scores the first 5 blocks of each class in
   each session (20), with its own fingerprint and board; the loop takes a
   candidate on to all 120 if it matches as many sessions as production did
   there and recovers no more than 0.02 less, or if it starts a family (an
   explore request), so that a new idea is not dropped on 20 blocks. The 20
   are not run again on the full stage: their scores are reused.
7. **`plan-sealed`, `freeze`, `final`**: the sealed blocks are chosen once
   (one or more targets); `freeze` then fixes the protocol before anything
   is scored on them: the candidate, the production test and the two-ON-hit
   control, each file's hash, each one's cut from its development score, the
   sealed experiments' fingerprints (every array hashed), and the criterion,
   at two levels. **Better**: more planted signals found (less extra events)
   than **both** the production test and the control, each at its frozen
   cut, in every sealed session and in both plantings, with the candidate's
   false rate at its cut at or under 0.1. **Demonstrated**: better, every
   one of those paired differences' 95% intervals over blocks above zero,
   and the upper end of the candidate's false-rate interval at its cut at
   or under 0.1.
   Only the second is a result; the first is a lead.
   `final` runs all three once, on the same blocks, and refuses if anything
   moved since `freeze`. The owner decides when.

**The sandbox** (`tools/judge_worker.py`): a candidate runs in WSL, started
with an empty environment, in user, mount, network and process namespaces of
its own: the Windows disks (where the planted signals' record and the sealed
blocks are), /home, /root, /run, /tmp, /srv, /opt, /var/tmp and /dev/shm
hidden under empty file systems, no network, a /proc of its own. The worker
holds one set of looks, plain or planted, never both. Before it reads any
look it forks a judge, which holds only the candidate's compiled source. Each
call is a child of the judge forked for it alone and given only that call's
looks, pickled, through a pipe made for the call: never the request, the
order, the other looks or an earlier answer (which would tell it a planted
call from a plain one, or a wrong choice of ON looks from the true one). Its
answer goes straight back to the worker. The child's stdin and stdout are
/dev/null and every other descriptor is closed (a print cannot forge an
answer); it can write no file and fork nothing. Both processes hide their
files and then lock that in (a nested user and mount namespace, an
unprivileged id, no capabilities, no new privileges), so the hiding cannot be
undone even through ctypes, and neither can be read through /proc. A call has
120 s and 6 GB, and its CPU time is logged. `tests/test_discovery_adversarial.py`
probes each of these: unmounting the hiding, searching memory for the request
or other looks, forging an answer line, writing or forking, reading other
processes. Each probe got through the worker before 7 December 2026 and is
stopped now (the design and probes are common's research engine's,
`research/worker.py`). Only each event's label, frequency,
drift, seed position and matches come back. On a real 2017 block the
production test gave the same counts in the sandbox as in the scorer's
process, in 35 s a block (10 s in process, which keeps a track cache a
sandboxed call cannot): about 70 minutes a candidate on 120 blocks, 12 on
the quick stage. A hundred generations come to about 20 hours of quick
stages and, if every explore request (a third) and a third of the rest go
on, 55 full ones at 58 minutes (the quick stage's 20 blocks reused): about
73 hours, three days of the PC, before the models' own time.

**Every score carries a fingerprint** (`experiments/`): the scoring code,
the plan, every block's record, every look array's full SHA-256
(`arrays.json` beside each block, made again when an array's size or time
changes), the planting and how times are shown. The board ranks only trials
of today's fingerprint.

**What is still not closed**: a candidate could, in principle, learn from
the data alone that a wrong choice's drifting interference does not line up
in time, and clear it; the true choice's own count in the matched cut is
there so that clearing only the wrong choices does not pay. A block of 30
planted signals can still be told from plain looks by its hits, so a
candidate behaving differently there is priced (the extra events), not
prevented. Hundreds of
generations against one development set will fit it: the sealed test, run
once, is the answer to that, not the development score.

**What it can find at all**: every planted signal is a steady tone in the
ON looks drifting in a straight line, so the best the loop can find is a
better detector of that signal. Questions outside it are in
[beyond-conventional-seti.md](beyond-conventional-seti.md); the loop is not
started until one of them gives it something else to look for.
[exploration-engine.md](exploration-engine.md) is the engine built for
that: models propose the signal as well as the detector, and each
proposal is tested in the sandbox on cached blocks, with its results kept
in a register the next proposals read.

## The loop: built, not run

`tools/evolve.py` (tested offline, `tests/test_evolve.py`), with the brief
every request opens with in [discovery-brief.md](discovery-brief.md).

- **Each generation** asks a model for one candidate cadence test, in turn:
  improve a family's best; combine the bests of two families; or bring a
  technique from another field (radar track-before-detect, CFAR, likelihood
  ratios, multiple hypothesis tracking, false discovery rate control, the
  Hough transform, sequential testing, learning the session's own
  interference, and others), which starts a family of its own.
- **Families**: the production test and the two-ON-hit control start one
  each; refine and combine keep their parents' (`population/index.jsonl`).
  Refine takes the leader every other time and another family's best in
  between, so an idea that starts weak is not dropped at once; a family's
  first candidate is always scored on all the blocks.
- **Every request carries** the brief, the production test's source, the
  parents' code and scores by session with their intervals and their paired
  difference from production, one line for every trial and every refused
  answer, and the critics' notes (the last three whole, the earlier ones'
  first lines).
- **Every fifth generation a critic** is asked to argue the best candidate
  is wrong: tuned to the 120 blocks, a moved threshold, a published method,
  a statistical fault, a gain inside the interval. Its model is
  `--critic-model` (Opus 5.5 by default): another model than the
  generator's only when they differ, so independence is offered, not
  enforced. The run warns when they are the same, and each note's first
  line records the critic's model, the generator's and whether it could
  search the web (the `claude` route can, the `api` route cannot).
- **Before scoring**, a candidate must pass a guard: only numeric and
  project imports, no file, process or network access, no dunders, frames
  or getattr. The model's reasons are written as comment lines, and the file
  as written is guarded again. The guard is a first filter; the sandbox is
  the isolation. Every answer is kept whole in `population/answers/`.
- **A dry run is the default**: it writes the requests and says how long
  they are, sending nothing. `--live` sends them.

Three ways to send them:

| Generator | Pays from | Notes |
|---|---|---|
| `api` (default) | the $100 of API credit a month | Claude Opus 5.5 at high effort; the brief and `onoff.py` (about 6,500 tokens) cached; every call's tokens and dollars logged in `data/discovery/calls.jsonl`; no call made unless the month's spend plus the request's worst case (every character a token at the dearest input price, 64,000 tokens out at the dearest output price) stays under `--monthly-cap-usd` (100). Needs `pip install anthropic` and the key in `ANTHROPIC_API_KEY` |
| `claude` | the Claude subscription | `claude -p` with no tools (the critic: web search); every call's weekly usage reading logged; no call once it is at or over `--weekly-stop` (0.75), checked again before every retry, nor after a call that brought no reading. A reading is one call old: other use since is not in it |
| `manual` | the ChatGPT subscription | each request written to `data/discovery/inbox/` to paste; the answer saved beside it is scored by `collect` |

**Estimated cost on the API**, before any call has been measured: about
15,000 tokens in (6,500 of them cached after the first) and 10,000 to
25,000 out with its reasoning, so roughly $0.30 to $0.60 a candidate with
Opus 5.5, half that with Sonnet 5.5: about 150 to 300 candidates a month
on the credit. `python tools/evolve.py spent` gives the month's real
figure from the log.

## What would count

Not a few per cent more found on 2017. A change that keeps 2017's recovery
and passes 2016's false rate, on the sealed set, with no published
equivalent found, would be new. The ideas already on the table aim there:
detecting across all six looks jointly, without a hit in any one; a single
evidence model in place of hard thresholds; interference learnt from the
session's own hits.

## Sources

- OpenEvolve: https://github.com/algorithmicsuperintelligence/openevolve
- ShinkaEvolve: https://arxiv.org/abs/2509.19349, https://sakana.ai/icfp-2025/
- DeepEvolve: https://arxiv.org/abs/2510.06056
- Where the loop could go next (a proposal): [self-improving-research.md](self-improving-research.md)
- Gemini for Science (Hypothesis Generation, Computational Discovery): https://blog.google/innovation-and-ai/technology/research/gemini-for-science-io-2026/
- Codex CLI sign-in: https://developers.openai.com/codex/auth
- Kosmos pricing: https://edisonscientific.com/pricing
- Gemini API rate limits: https://ai.google.dev/gemini-api/docs/rate-limits
