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

## What would have to be built

All of it from what is here:

1. **A development set held on disk.** Blocks are read over the network
   now; an evaluation loop needs them local. A few dozen blocks of 2017 and
   of 2016's crowded ones, planted and unplanted: a few tens of GB of the
   834 GB free.
2. **A sealed set.** Blocks of a session no model has seen results from
   (2019 or another target), chosen and stored before any evolution starts,
   used once, at the end. Everything published so far counts as
   development data.
3. **The score.** Planted signals found at the matched false rate, on both
   sessions together, so a candidate cannot win on 2017 by losing 2016. The
   cadence test as the part allowed to change first, the detector held
   fixed. How long the cadence test alone takes on a block is not yet
   timed; searching a block again takes about 40 s (overhaul.md).
4. **A record of every candidate tried**, kept, failed ones included.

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
- Gemini for Science (Hypothesis Generation, Computational Discovery): https://blog.google/innovation-and-ai/technology/research/gemini-for-science-io-2026/
- Codex CLI sign-in: https://developers.openai.com/codex/auth
- Kosmos pricing: https://edisonscientific.com/pricing
- Gemini API rate limits: https://ai.google.dev/gemini-api/docs/rate-limits
