# The exploration engine: many hypotheses, each tested on the data

> Do not optimise the system to find the alien signals we imagine.
> Optimise its ability to discover what we have not yet imagined.

Written 4 December 2026. Nobody knows what an intelligent signal looks
like. Testing an inkling used to cost too much, so the field tested the
few it could justify. Here models propose ideas and the machine tests
them. Every result goes into a register, and the next proposals read it.
Most results will be failures. They are kept.

The evolution loop ([ai-discovery-tools.md](ai-discovery-tools.md)) keeps
the signal fixed (the textbook tone) and varies the detector. Here the
signal varies too.

Built: `tools/explore.py` (Windows side), `tools/explore_worker.py` (the
sandbox, in WSL), four hand-made seeds in `tools/explore_seeds/`, tests in
`tests/test_explore.py`. Not yet run live: a live run needs
`discovery.py check` passed.

## What a hypothesis is

A folder in `data/explore/hypotheses/` and a row in
`data/explore/register.jsonl`. Three kinds of record:

- **signal**: an idea, `signal.py` and `detector.py`.
  `plant(looks, rng, strength)` puts one such signal into the six looks
  and says where it put it. `detect(looks)` gets the six looks and
  nothing else, and returns places with scores.
- **observation**: `measure.py`, `measure(looks)`, one number from the
  plain looks. Nothing is planted. The result is the number on the true
  ON/OFF order less its mean over wrong orders, with a 95% interval.
- **reasoning**: no code. A critic judges it. It can be "argued" or
  "argued against", never "supported": a critic agreeing is not
  evidence. To be supported it has to become a signal or an observation
  that the engine runs.

The idea says which assumption of the conventional search it breaks, why
it might be real, and what prior work the model knows of.

## The sandbox

Each block is tested in its own worker inside WSL, in its own user,
mount, network and process namespaces, as the cadence-test sandbox
(`tools/judge_worker.py`) is. The worker loads the six looks, then hides
every other file. It runs each call of the hypothesis's code in a forked
child with a memory and CPU limit, and kills it past its time.

- **plant** runs on copies of the looks. What it changed comes back over
  a pipe inside WSL, checked for shape and finite values.
- The worker, not the hypothesis, then runs this project's search and
  cadence test on the planted looks.
- **detect** runs in another child, on the planted looks only. It never
  sees what plant returned, and nothing is kept between calls (each call
  is a fresh fork). A test plants a signal that leaves its position in
  module state; the detector finds nothing there.
- Only numbers go back to Windows.

## The stages of a signal hypothesis

Each stage is recorded. A failure records the stage it failed at.

1. **Clean**: 10 clean cached blocks (KIC 8462852).
   - The detector runs on each block's plain looks with 4 wrong choices
     of ON looks. Its threshold is the score that at most 0.1 of those
     runs a block pass (strictly over).
   - The signal is planted at 6 strengths, 0.3 to 300 (log-spaced), with
     a fresh seed for each block and strength.
   - The pipeline's share: planted signals with a candidate on them
     (±6 Hz). The detector's share: planted signals it scores over its
     threshold. A place either already flags on the plain looks does not
     count.
   - **The same false rate for both.** The pipeline's candidates are
     counted on the same wrong choices, at each cut from 10 (production)
     down to 6. Its cut is the lowest at which at most 0.1 of those runs a
     block give a candidate, the detector's rule. If no cut gets there,
     the production cut is used and marked unmatched; if 6 passes, it is
     marked as the lowest cut tried, since a lower one might pass too.
     Cut 5 is left out: at the search's shadow floor no shadow hits are
     left, and its cadence test took about 75 s a call against 3 s at 6,
     which made a block 5-10 times slower. Its share at the production cut is kept beside
     it. Both are matched on the share of control runs with anything over
     the line, not on the number of false detections: those are counted
     for both (below) but not matched.
   - **The gap**: a strength where the detector finds at least half and
     the pipeline, at its matched cut, at most a fifth. The gap is against
     this project's pipeline (`searching.search` and `onoff.judge`). A
     comparison with turboSETI or BLISS is for later.
2. **Crowded**: the same on 10 of HIP 17147's crowded cached blocks, with
   their own threshold and pipeline cut. A crowded failure does not stop
   the hypothesis, but it decides where the search may go (stage 4).
3. **Independent version**: another model writes its own `signal.py` from
   the idea's words alone. It sees no code. The gap counts only at
   strengths where the detector also finds that version, and the
   pipeline does not.
4. **Search**: with a counted gap, the detector runs on the cached
   blocks' plain looks in true order, each class at its own stage's
   threshold: clean blocks at the clean one, crowded blocks only if the
   crowded stage showed a gap, at the crowded one. Blocks left out are
   counted in the record. Anything over the threshold is a lead, always
   marked exploratory.

A detector with a clean gap is also run on the planted signals of up to
three earlier hypotheses (3 clean blocks each). The results are kept as a
matrix in `data/explore/cross.json`.

Outcomes: failed (with its stage), no gap, gap awaiting an independent
version, gap not confirmed by the independent version, gap with nothing
over the threshold, gap with exploratory leads. For observations: real
differs from controls, or no difference. All are kept.

## What is measured, and what is not combined

Each hypothesis keeps its measures apart:

- the clean gap, the crowded gap and the independent gap;
- for an observation, the real-minus-controls difference and its interval;
- the critic's plausibility (1-5) and prior-art verdict (published,
  close, none found), with references;
- the proposer's lessons, and whether they matched the measurements.

No single score ranks the register.

`data/explore/ledger.jsonl` lists every test and search, with its blocks
and threshold. Three numbers are kept apart, for the detector and for the
pipeline at its cut, each with its Poisson 95% upper bound a block:

- control runs with anything over the threshold (the rate the threshold
  is set by);
- false detections over it in all (a run with one and a run with a
  thousand differ here);
- the true order's own count over it: the work a search of such blocks
  would make.

The first is in-sample: the threshold was set on the same control runs.

Stored results carry a fingerprint of the code that made them (the
worker, the search, the cadence test, the strengths and the control
choices) and of the blocks' stored records (headers and the search's
hits). A stage stored under another fingerprint is run again; one stored
under the same is reused, not run again. A register row made by other
code is out of date.
The true order is not used to set it, because a real signal could be in
it.

## Asking for hypotheses

Requests rotate strictly. Nothing is drawn by what has paid off so far.

- Kinds, in turn: new, mutate, explain-observation, new, combine, explain,
  new, revisit. A kind with nothing to work on (no hypothesis with a gap,
  no open question) becomes new.
- Viewpoints, in turn: information theory, radar, telecommunications,
  cryptography, statistical mechanics, astrophysics, biology, game
  theory, the history of SETI, an engineer's "what would I build", and no
  field at all.
- Assumptions to break, in turn, from the list in
  [beyond-conventional-seti.md](beyond-conventional-seti.md).
- Every other request carries the register, the checked lessons and the
  critics' notes. The others carry none of them, so that some proposals
  start from nothing.

Two kinds answer questions queued in `data/explore/questions.jsonl`:

- **explain**: queued when a cross-test finds a detector recovering
  another hypothesis's signal (at least half, at its own threshold) where
  the pipeline finds that signal at most a fifth of the time. Why do they
  share a property? The answer is a new hypothesis linked to both, with
  the measurement that triggered it.
- **explain-observation**: something in the data nothing explains. To
  start: the 389 unconfirmed events of the KIC 8462852 session in the
  store (a hit at the cut in one ON look (332) or two (57), nothing in
  the OFF looks), summarised by frequency, drift, S/N and the strongest
  40. Leads from any search are queued the same way.

A live run first asks for every independent version still waiting (the
seeds' among them), each from a model other than the proposer, before
any new idea.

After a signal hypothesis is tested, its proposer is shown the
measurements and asked for lessons. Its answer must restate the outcome
and the gap. Lessons that do not match the numbers are kept but not
shown to later proposers.

A critic, on the model that did not propose, with web search on the
claude route, runs on every fourth hypothesis and on every reasoning
record.

Proposers take turns, Fable, Opus, then Sonnet, request by request,
unless one model is named. The independent version and the critic go to
the next model in that turn, never the proposer. Ideas from other providers' models (ChatGPT,
Gemini) come in by hand: the request in the inbox is pasted to them and
the answer saved beside it, and `collect` tests it like any other. Each
record names its proposer.

Models are called through `tools/evolve.py`'s routes and stops: the
Claude CLI (stopped at 75% of the weekly subscription), the API (a
monthly cap), or by hand (`collect` takes in answers saved in
`data/explore/inbox/`). Every answer is kept whole. A dry run, the
default, writes the next request to the inbox and sends nothing.

## The seeds

Hand-written, in `tools/explore_seeds/`, to check the engine:

- **textbook_tone**: a drifting narrowband tone in the ON looks, with a
  deliberately weak detector. A control: it should show no gap.
- **noise_only**: plants nothing but names a band, with the flat-band
  detector. A control: it should show no gap and no recoveries beyond
  chance.
- **flat_band** (H5 in beyond-conventional-seti.md): a flat-topped band
  2,000-8,000 channels wide in the ON looks, with an ON/OFF band-power
  detector.
- **edge_tone** (H4): a tone within 300 channels of either end of the
  slice, where the search blanks about 420 channels. It measures a blind
  spot of the processing, not a claim about transmitters.

First run, at the production cut only (before the pipeline was matched),
on 4 December 2026:

- **edge_tone**, clean blocks: the pipeline found 0 of 10 at every
  strength; the detector 10 of 10 from strength 19 up, 1 of 40 control
  runs over its threshold. Crowded blocks: its threshold rose from 0.54
  to 71 and it found 4 of 10 at strength 300 only, so no crowded gap.
  Awaiting an independent version.
- **flat_band**, **textbook_tone**, **noise_only**: stopped part-way for
  the matched comparison.

Run again with the pipeline matched, 4-5 December 2026 (fdd909e, tested_by
8791290ed7579de3):

- **edge_tone**: a clean gap at strengths 19, 75 and 300. The pipeline
  found none at its matched cut (7). The detector's threshold, 0.54, had
  1 of 40 control runs over it. Crowded blocks: no gap. Its threshold rose
  to 71. Awaiting an independent version.
- **flat_band**: a clean gap at 75 and 300 (threshold 39). Crowded blocks:
  no gap (threshold 582). Awaiting an independent version.
- **textbook_tone**: no gap. The pipeline finds it from strength 19, as a
  control should.
- **noise_only**: no gap and no recoveries, as a control should.

On the crowded blocks no pipeline cut down to 6 keeps the control runs
with a candidate at 0.1 a block (13 of 40 at cut 10). So the crowded
pipeline is unmatched there and shown at the production cut.

These rows' Poisson upper bound on the crowded pipeline's false
candidates is wrong: 74.5 a block, under the 211.4 counted. Past a mean of
about 745, exp(-mean) is 0 in floats. The bound is now summed in logs,
and 2,114 gives 219.1 a block. No threshold, cut or gap depends on the
bound; every smaller count in the rows is right.

## What it can and cannot claim

- A signal hypothesis is local: the worker takes where a signal is as
  frequencies or bands of at most 100 kHz, in one six-look block. A
  pattern across widely separated frequencies, or across sessions, cannot
  be a signal hypothesis yet; it can be an observation (one number over
  the whole block) or a reasoning record that asks for the test it needs.

- A gap is measured on planted signals in real blocks, against this
  project's pipeline only.
- Every hypothesis tried widens the search, so chance leads grow with it.
  A lead stays exploratory until it is seen again in data the engine has
  not used (another session, the sealed blocks, a re-observation).
- A search with nothing over the threshold is not an upper limit. The
  threshold was set on a few blocks, recovery was measured on planted
  signals the hypothesis itself wrote, and nothing is calibrated for a
  population. A null result on these blocks says only that.
- "Not published" means not found by the model's and the critic's
  searches.
- The engine cannot change its tests, controls, blocks or budgets. A
  hypothesis that needs another test is recorded as such.

## Cost

Measured on the edge tone's first run, two blocks at a time beside the
block cache: a block takes 3-5 minutes (the production search on the
planted looks is most of it: 6 strengths, up to 3 changed looks each),
up to 20 minutes on the busiest crowded blocks. Clean and crowded stages
took 70 minutes in all. With the independent version and three
cross-tests, a signal hypothesis is about 2-2.5 hours of machine time:
10 in a day, 100 in about 10 days, if every one went the whole way. One
with no clean gap stops after the clean stage, about 20-40 minutes, and
most are expected to stop there. Model calls are a few thousand tokens
a request. Where the time goes is in each stage's `cost`.

## Moving to common's research engine

This engine is being moved to the general one in Ryan's `common` repository (`~/common/research`), step by
step. The domain, adapter and seeds for it, the check that its baseline is this engine's pipeline at each cut,
and common's sandbox probes on this project's data are in
[research-engine-migration.md](research-engine-migration.md). Until the move is agreed, this engine, its seeds
and `data/explore` stay as they are.
