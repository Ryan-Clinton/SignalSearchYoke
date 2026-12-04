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

## The scorer: built, not yet run

`tools/discovery.py` (tested offline, `tests/test_discovery.py`). Nothing in
it has been run on real data: caching reads over the network and searches
for hours, and the owner checks the budget first.

1. **`plan`**: 30 clean and 30 crowded blocks from each of the 2017 and 2016
   matched runs (seed 11), with the class totals their rates are weighted
   by. Reads local records only.
2. **`cache`**: each planned block's six looks kept on disk (float32, as the
   files hold them; the one blanked column made again exactly on loading),
   its planted signals (the published run's, by the same seed), and this
   search's hits on the plain and planted looks. The detector is held fixed,
   so it is searched once. About 2.5 minutes a block from the matched runs'
   times (fetch about 20 s, two searches about 40 and 70 s), so about 5
   hours for the 120 blocks; about 0.4 GB a block, 48 GB in all. Thirty a
   class, not ten: at 0.1 false candidates a block, 20 blocks a session
   come down to 0, 1 or 2 events, too few to rank candidates by. No AI use.
3. **`check`**: the production cadence test through the scorer, block by
   block, against the matched runs' own records: the false counts and every
   planted signal's status at every cut should be equal. Run before
   anything is scored.
4. **`score FILE.py`**: a candidate cadence test, a Python file with
   `judge(looks)` as `onoff.judge` has it, scored as `matched.py` scores
   this search: distinct false candidates over the 19 wrong choices, the
   matched cut (0.1 a block, every higher cut too), planted signals found in
   all three ON looks there. A session with no matched cut scores no
   recovery. Ranked by sessions matched, then the mean share recovered,
   then the lowest false rate reached, so 2017 cannot be won by losing
   2016. Judging took 1 to 3 s a block in the matched runs; with the
   spectra loaded and normalised again, minutes a candidate. Every score is
   appended to `data/discovery/trials.jsonl`, failures too.
5. **`plan-sealed`, `final`**: the sealed blocks are chosen once and scored
   once; a second use is refused. Only three sessions are swept (2016,
   2017, 2019) and all have published results, so there are two choices:
   - **a new session**, swept first: the stronger test, but a sweep reads
     hundreds of GB over the network for days;
   - **the blocks the 2016 and 2017 matched runs left out** (183 and 187),
     never planted or judged (`--unused-blocks`): available now, but the same
     sessions' interference.

A candidate is code a model wrote, run in the scorer's process: it is read
before it is scored, and the sealed blocks' signals sit on the same disk,
so the review is what keeps them sealed.

## The loop: built, not yet run

`tools/evolve.py` (tested offline, `tests/test_evolve.py`), with the brief
every request opens with in [discovery-brief.md](discovery-brief.md).

- **Each generation** asks a model for one candidate cadence test, in turn:
  improve the best; combine the two best; or bring a technique from another
  field (radar track-before-detect, CFAR, likelihood ratios, multiple
  hypothesis tracking, false discovery rate control, the Hough transform,
  sequential testing, learning the session's own interference, and others).
- **Every request carries** the brief, the production test's source, the
  parents' code and scores by session, a one-line record of every trial so
  far, and the critic's last notes, so each request builds on every earlier
  result, failures included.
- **Every fifth generation a critic** is asked to argue the best candidate
  is wrong: tuned to the 120 blocks, a moved threshold, a published method,
  a statistical fault. Its notes go into the next requests.
- **Before scoring**, a candidate must pass a guard: only numeric and
  project imports, no file, process or network access. The planted signals
  sit on the same disk, so this keeps a model from reading them; it is a
  filter, not a sandbox, so candidates are still read.
- **A dry run is the default**: it writes the requests and says how long
  they are, sending nothing. `--live` sends them.

Three ways to send them:

| Generator | Pays from | Notes |
|---|---|---|
| `api` (default) | the $100 of API credit a month | Claude Opus 5.5 at high effort; the brief and `onoff.py` (about 6,500 tokens) cached; every call's tokens and dollars logged in `data/discovery/calls.jsonl`; no call made that could take the month past `--monthly-cap-usd` (100). Needs `pip install anthropic` and the key in `ANTHROPIC_API_KEY` |
| `claude` | the Claude subscription | `claude -p` with no tools; within the plan's usage limits |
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
- Gemini for Science (Hypothesis Generation, Computational Discovery): https://blog.google/innovation-and-ai/technology/research/gemini-for-science-io-2026/
- Codex CLI sign-in: https://developers.openai.com/codex/auth
- Kosmos pricing: https://edisonscientific.com/pricing
- Gemini API rate limits: https://ai.google.dev/gemini-api/docs/rate-limits
