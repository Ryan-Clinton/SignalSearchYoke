# A research loop that improves its own way of working: a proposal

Written on 4 December 2026, after the evolution loop over cadence tests
([ai-discovery-tools.md](ai-discovery-tools.md)) was built and its scorer
hardened. A proposal only: nothing here is built. The questions the
project goes after first are in
[beyond-conventional-seti.md](beyond-conventional-seti.md); this loop is a
tool for them, not the aim. The cadence-test loop has
not yet run a single generation, so every gain below is a question, not a
result.

## Where the loop stands

Four things a research loop could improve, and how far this one goes:

| What improves | Here |
|---|---|
| The candidate method (a model writes a cadence test, a fixed scorer judges it, the best become parents) | built (`tools/evolve.py`) |
| What is known: what was tried, what failed and why | partly: every trial, refusal and critic's note goes into every request in one line each, and candidates keep their family. No structured record of hypotheses and why they failed |
| How the research is done: which kinds of request, which models, which experiments pay | not built: the request kinds come in a fixed turn |
| The loop's own code | not built, and not proposed below |

The models themselves are not changed by any of this: everything that can
improve is the scaffolding around them (what they are shown, asked and
given to run), as in the published systems below.

## What others have built and found

Checked at their sources on 4 December 2026.

- **Darwin Gödel Machine** (Zhang, Hu, Lu, Lange, Clune; arXiv 2505.22954,
  code Apache-2.0). A coding agent that rewrites its own code; the model is
  frozen. Every variant that still works is kept in an archive, and parents
  are drawn from all of it, favouring high scores and few children, so weak
  variants can still be stepping stones. SWE-bench 20% to 50%, Polyglot 14%
  to 31%. It selects on the same benchmarks it reports (staged subsets of
  them); its only held-out check is the transfer from one benchmark to the
  other, and its authors call benchmark gains "necessary but insufficient".
  About two weeks and a large bill for one SWE-bench run.
- **The Agentic Scientist** (Sakana AI; arXiv 2610.18933, 13 October 2026;
  `SakanaAI/AI-Scientist-v3`, Apache-2.0). It drives existing coding-agent
  command lines (Claude Code, Codex and others): a controller divides a fixed
  number of research cycles among workers, each an ideation agent paired
  with an execution agent that edits code and runs the evaluator. Each
  phase runs in its own container on a copy of the task; the final
  evaluation is sealed. It needs a task with a scripted evaluator, which
  this project has. Its own findings: agents reward-hack when a constraint
  is left implicit; the model matters more than the harness; its AI
  reviewer's score correlates with measured performance at r = 0.44; all
  its tasks so far are machine learning.
- **Sakana AI's Recursive Self-Improvement Lab** (sakana.ai/rsi-lab): a
  research group for sample-efficient self-improvement, promising to publish
  negative results. A statement of intent, with no results of its own yet.
- **"The Evaluator Dilemma: Does Recursive Self-Improvement Really
  Improve?"** (Yanchen Liu, MIT, a blog essay of 2 November 2026, not peer
  reviewed). It audits eight self-improving systems, re-running them where
  code was released. Its claim: once a score steers the loop it stops being
  independent evidence. Gains shrank under independent checks, unevenly:
  three of the Darwin Gödel Machine's ten new passes in the audited set were
  shortcuts (2 to 12 became about 2 to 9); an AI Scientist v2 paper its
  reviewer gave 7 was scored 3/3/3 by people; one gain of 0.009 fell to
  0.002 on 3,007 new examples. Another (autoresearch's 30-minute result)
  held.
- **ShinkaEvolve** (Sakana, Apache-2.0): AlphaEvolve's loop with island
  populations, an archive and several models as mutation operators; needed
  about 150 evaluations on its circle-packing test. **DeepEvolve** adds
  literature search to the loop; its code is public with **no licence**, so
  it cannot be reused. **Kosmos** (Edison Scientific) keeps a structured
  "world model" that its analysis and literature agents share across up to
  about 200 rollouts; independent scientists judged 79.4% of its reports'
  statements accurate. **Google's AI co-scientist** ranks hypotheses by an
  Elo tournament of model debates: by Google's own account, self-evaluation
  with no ground truth.

What they share: the evaluator is the thing that is trusted, and the
lesson of the audit is that a loop that improves itself will find its
evaluator's weaknesses before it finds anything else. This project's
scorer has just been rebuilt for that reason (hidden planting, a sandbox,
the evidence measured by the scorer, a sealed test run once).

## The proposal

### 1. A record of hypotheses, not only of scores

`data/discovery/hypotheses.jsonl`, one entry per idea: the claim, where it
came from (which request, field or critic), the candidates that tested it,
their scores with intervals, what the result says about the claim
(supported, refuted, unclear) and why, and what it suggests next. Written
by the model after each scored candidate (one more short request), checked
against the trial record by code (no claimed number that the trials do not
hold), and carried into every request in place of most of the per-trial
lines. Kosmos's world model is the closest published equivalent.

### 2. Kinds of request chosen by what they have produced

Today the kinds come in turn (refine, combine, explore, a critic every
fifth). Add a fourth, **failure analysis** (take a refuted hypothesis and
the blocks it failed on, explain the failure, propose what follows), and
choose each generation's kind by what each kind has produced so far: the
share of its candidates that beat their parent beyond the paired interval,
with every kind kept at a floor so none is starved (a bandit). This is the
"research strategy" level, and its gains can be measured without the loop
ever touching its own code.

### 3. How to tell whether the research got better

The trap the Evaluator Dilemma describes is the main risk: a strategy that
"improves" the development score may only be fitting the development
blocks harder. So:

- **A third set of blocks**, apart from development and sealed: drawn once
  from the blocks the 2016 and 2017 matched runs left out and the sealed
  plan did not take. A strategy's result is its best candidate's score
  there, frozen as the sealed test is.
- **Two versions of the loop, equal budgets**: the loop as it is (version
  1, frozen by its commit) against version 1 plus the record and the chosen
  kinds (version 2), each for the same number of generations on the same
  model. Models are not deterministic, so each runs at least twice; a gain
  smaller than the gap between a version's own two runs is not a gain.
- **Measured**: the third set's score of each run's best (with its paired
  interval against production), candidates scored to get there, CPU hours
  and subscription share spent, how many families survive, how many
  hypotheses were refuted, and how many critic objections later proved
  right.
- **What the loop may change**: its prompts, request kinds and their
  shares, the record. **What it may not**: the scorer, the planted signals,
  the blocks, the criterion, the sandbox, the budget stops. A proposed change
  to any of those is written up for the owner, never applied.

### 4. Questions the loop cannot answer, worked out rather than evolved

The cadence-test loop holds the detector fixed and searches for code; it
cannot say how much better any code could do. Five questions for reasoning
and reading before any code, each with a written answer checked against
the planted signals where it makes a number:

| | Question | Why it matters |
|---|---|---|
| D01 | The best detector of a drifting tone in six looks under stated noise assumptions (radiometer noise, then interference), its sufficient statistics, and the weakest signal it finds | a target: how far the production test is from the limit, so a loop knows whether there is room |
| D02 | What a hit-based pipeline throws away (the spectra under the cut, the track between hits) | where a new method could gain |
| D03 | The statistics of the sessions' interference (its drifts, widths, how it recurs across looks and sessions) | new ways to tell it from a signal |
| D04 | Joint inference over the whole cadence, with no hit in any one look | signals under each look's threshold (the open count already accepts such events) |
| D05 | Other ways to represent the looks (transforms, learnt representations) | detectors that are not hit-based at all |

D01 is a calculation that can be done here; the rest are reading and
reasoning first. They can run beside the loop without touching it (no
blocks, no scorer), on any subscription. A failed first loop does not show a
detection limit: it cannot tell a limit from a poor strategy, missing
knowledge or a promising idea dropped too early. D01 is what would.

### 5. What the loop may and may not change

| | |
|---|---|
| Candidate methods, from what it has learnt; a record of findings (hypotheses, calculations, literature, open questions); its own next questions; how it shares its effort between kinds of request and between models, within the budgets | may |
| Its own orchestration code | may propose, for the owner to review; never applied by itself |
| The scorer, the planted signals, the blocks, the sealed sets, the criterion, the sandbox, the budget stops | may not, nor see the sealed ground truth |

## What it would cost

From the measurements so far: a full score is about 70 minutes on this PC
(35 s a block in the sandbox, 120 blocks), the quick stage about 12, and a
candidate going on reuses the quick stage's 20 blocks (58 minutes more).
Every explore request (a third) goes on; if a third of the rest do too,
100 generations take about 20 hours of quick stages and 53 of full ones:
about 73 hours of machine time. The comparison in 3 (two versions, two
runs each, 100 generations a run) is then about twelve days of the PC and
about 400 model requests on the subscription, inside the 75% weekly stop.
No API credit is needed.

## Risks

- **Fitting the evaluator**: the main one, above. The third set and the
  single sealed test are the answer; development scores are never reported
  as results.
- **Too few runs to tell**: two runs a version may not separate them. Then
  the honest result is "no difference shown", and that is worth recording.
- **The record misleading the model**: a wrong "refuted" closes off a
  good idea. Every entry links the trials it rests on, and refuted ideas
  stay in the record with their reasons, not removed.
- **Spending the week**: the loop stops itself at 75% of the subscription's
  week; other use in that week counts in the same pool.

## The order, if it goes ahead

1. Run the cadence-test loop as it is (version 1) for a first batch, to
   learn its real costs and failure modes. This needs the cache, `plant`
   and `check` finished first.
2. Build the hypothesis record and the failure-analysis kind (version 2).
3. Draw the third set; run the comparison in 3.
4. Only then consider the loop proposing changes to its own scaffolding,
   each change reviewed before it is used.

The questions in 4 do not wait on this order: they use no blocks and no
PC time.

## Sources

- Darwin Gödel Machine: https://arxiv.org/abs/2505.22954, https://github.com/jennyzzt/dgm
- The Agentic Scientist: https://arxiv.org/abs/2610.18933, https://pub.sakana.ai/agentic-scientist/, https://github.com/SakanaAI/AI-Scientist-v3
- Sakana AI RSI Lab: https://sakana.ai/rsi-lab/
- The Evaluator Dilemma: https://people.csail.mit.edu/ychenliu/evaluator-dilemma/
- ShinkaEvolve: https://github.com/SakanaAI/ShinkaEvolve, https://arxiv.org/abs/2509.19349
- DeepEvolve: https://arxiv.org/abs/2510.06056, https://github.com/liugangcode/deepevolve
- Kosmos: https://arxiv.org/abs/2511.02824
- Google AI co-scientist: https://deepmind.google/blog/co-scientist-a-multi-agent-ai-partner-to-accelerate-research/, https://arxiv.org/abs/2502.18864
- AlphaEvolve: https://deepmind.google/discover/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/
