# The exploration engine: many hypotheses, each tested on the data

Written 4 December 2026. The aim of the project, as its owner has put it
from the start: nobody knows what an intelligent signal looks like, and
testing an inkling used to cost too much to try more than a few, so the
field tested the few it could justify. With AI doing the reasoning and the
machine doing the testing, every inkling can be tried. This engine is
built for that: models propose what a signal might be, the engine tests
each proposal on the archive's own data, and every result, mostly
failures, goes into a register that the next proposals read.

The evolution loop ([ai-discovery-tools.md](ai-discovery-tools.md)) keeps
the signal fixed (the textbook tone) and varies the detector. Here the
signal varies too: that is the difference.

## A hypothesis

One record in `data/explore/register.jsonl`, written by a model and
completed by the engine:

- **the idea**: what the signal or the overlooked property is, and which
  assumption of the conventional search it breaks (the table in
  [beyond-conventional-seti.md](beyond-conventional-seti.md) is the start
  of that list, not its end);
- **why it might be real**: the physics, the engineering or the reasoning,
  from any field;
- **prior art**: what the model found when it searched, and how close;
- **`signal.py`**: `plant(looks, rng, strength)`, code that puts one such
  signal into the six looks' power spectra, and says where it put it;
- **`detector.py`**: `detect(looks)`, code that looks for that kind of
  signal in the six looks' spectra and returns where it finds one, with a
  score;
- what the engine measured, and what it concluded.

## The test, the same for every hypothesis

The hypothesis's own code never sees what it is tested against: the
signal and the detector each run in the sandbox (tools/judge_worker.py),
in separate calls, so the detector does not know what was planted.

1. **Is it overlooked?** The signal is planted at a range of strengths
   in clean cached blocks, and the production search and cadence test
   are run on them: the share the conventional search finds, by
   strength.
2. **Can it be found?** The hypothesis's detector on the same planted
   blocks (recovery by strength) and on blocks with nothing planted and
   their controls (wrong ON choices, the looks reversed in time, other
   sessions' looks), for its false rate. Its threshold is set where the
   false rate is 0.1 a block.
3. **The gap**: the strengths at which its detector finds the signal and
   the conventional search does not. A gap is a region of signal space the
   field's searches have not covered and this detector does.
4. **Search for it**: a detector with a gap is run on every cached block,
   real data, at its threshold. Anything it finds is a lead, written down
   with its evidence, and checked on a session it has not seen; a clean
   result is an upper limit on that kind of signal, for which there may be
   no published limit at all.
5. **Critic**: another model, with web search, argues the idea is known,
   physically impossible, or already covered by the conventional search.

Outcomes: **no gap** (the conventional search already finds it, or
nothing finds it), **gap, nothing found** (a new limit), **gap, leads**
(followed up), **failed** (its code does not run, or plants nothing).
All are kept.

## Generating hypotheses

Each round asks for one hypothesis, in turn:

- **new**, from a named viewpoint drawn in rotation (information theory,
  radar, telecommunications, cryptography, statistical mechanics,
  astrophysics, biology, game theory, the history of SETI, an engineer's
  "what would I build", none at all) and an assumption to break;
- **mutate** a hypothesis with a gap: a nearby variant;
- **combine** two hypotheses;
- **revisit** a failed one, given what the register now holds.

Every request carries the register in short (each idea, its outcome, its
gap) so the models do not repeat themselves, and the critics' notes. How
often each kind and viewpoint is drawn follows what it has produced
(hypotheses with a gap), with a floor for each, so the engine learns where
its effort pays.

## What it can and cannot claim

- Every hypothesis tried widens the search, so chance leads grow with it:
  a lead is only a lead until it is seen again in data the engine has not
  used (another session, the sealed blocks, a re-observation).
- A gap is measured on planted signals in real blocks, against the
  conventional search as this project runs it.
- "Not published" means not found by the model's and the critic's
  searches.
- The engine cannot change its tests, its controls, the blocks or the
  budgets; a hypothesis that needs another test is recorded as such.

## Cost

About 20 clean blocks a hypothesis for steps 1-3 (planting, searching the
planted ON looks, the detector's calls), then the cached blocks for step 4:
roughly half an hour of the PC and two or three model requests a
hypothesis, so about 40 a day while the weekly subscription allows.
