"""An evolution loop over cadence tests: an AI model writes a candidate
`judge(looks)`, tools/discovery.py scores it on the blocks held on disk, and
the scores, the best candidates and a running record of what was tried go
back into the next request. AlphaEvolve's loop, run on the subscriptions
already held (docs/research/ai-discovery-tools.md).

Each request is one of three kinds, in turn:

- refine: the best candidate, its score by session, asked to do better;
- combine: two of the best, asked for one that keeps what each does well;
- explore: a technique from another field (FIELDS) asked for, applied to
  the cadence test, with the best candidate only as the baseline to beat.

Candidates belong to families (lineages): the production test and the
two-ON-hit control start theirs, each explore request starts a new one, and
refine and combine keep their parents'. Parents are drawn across families,
not only from the leader, so an idea that starts weak is not dropped.

A candidate is scored first on 20 blocks (the quick stage) and goes on to
all 120 (those 20 not run again) if it is not clearly worse there than the
production test, or if it starts a family (explore), so that a new idea is
not dropped on 20 blocks.

Every CRITIC_EVERY generations the best candidate is sent to a critic,
asked to argue it is wrong: overfitted to the blocks, a known method, a
statistical fault. The critic's model is --critic-model (Claude Opus 5.5 by
default): another model than the generator's only if they differ, which the
run warns about and each note's first line records with whether it could
search the web for prior art (the claude route can; the api route cannot).
Its answer joins the
record the next requests see. Every answer is kept whole (population/answers),
and every trial, refused one and critic's note goes into the record each
request carries, in one line each.

Nothing runs live until `discovery.py check` has passed on today's code and
blocks (discovery.check_passed).

Generators:

- api (the default): the Anthropic API, Claude Opus 5.5 at high effort, the
  brief and onoff.py sent as a cached system prompt; every call's tokens
  and dollars logged in calls.jsonl, and no call made that could take this
  month's spend past --monthly-cap-usd (100, the free credit);
- claude: Claude Code headless on its subscription (`claude -p`, no tools,
  no saved session), its reply's notional cost logged with the
  subscription's weekly usage, which every call reports; no call is made
  once the last reading is at or over --weekly-stop (0.75 of the week), nor
  after a call that brought no reading (the stop could not be kept);
- manual: the request is written to data/discovery/inbox/ for pasting into
  another assistant (ChatGPT); the answer saved beside it as NAME.answer.md
  is taken by `collect`.

Nothing calls a model without --live: a dry run writes the requests and
says how long they are, so their cost can be judged first.

    python tools/evolve.py run [--generations N] [--live] [--generator api|claude|manual] [--model M]
    python tools/evolve.py spent            dollars spent on the API this month, the week's usage
    python tools/evolve.py collect          score the answers dropped in the inbox
    python tools/evolve.py board            the candidates by score

A candidate must pass guard() before it is scored: only the imports in
ALLOWED, no file, process or network access, no dunder tricks, no frames,
no getattr. It is a first filter; the isolation is the sandbox every score
runs in (tools/judge_worker.py). The file written is the file guarded.
"""
import argparse
import ast
import functools
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import yoke     # noqa: E402

OUT = yoke.DATA / "discovery"
POP = OUT / "population"
INBOX = OUT / "inbox"
BRIEF = ROOT / "docs" / "research" / "discovery-brief.md"
CONTROLS = ROOT / "tools" / "discovery_controls"
SEEDS = {"production": CONTROLS / "production.py", "two_on_hits": CONTROLS / "two_on_hits.py"}
SEED = SEEDS["production"].read_text(encoding="utf-8")
ALLOWED = {"math", "itertools", "collections", "functools", "heapq", "statistics", "numpy", "onoff", "searching",
           "dataclasses", "typing", "bisect"}
FORBIDDEN_NAMES = {"open", "exec", "eval", "compile", "__import__", "globals", "locals", "vars", "input",
                   "breakpoint", "memoryview", "setattr", "delattr", "getattr"}
FORBIDDEN_ATTRS = {"f_back", "f_locals", "f_globals", "f_builtins", "f_code", "gi_frame", "cr_frame", "ag_frame",
                   "tb_frame", "tb_next", "gi_code", "co_code", "func_globals"}
FIELDS = (
    "radar track-before-detect (integrating weak returns along hypothesised tracks before any threshold)",
    "constant false alarm rate (CFAR) detection with locally estimated clutter",
    "a likelihood ratio or Bayesian evidence for 'in the ON looks only' against 'in every look' and 'noise'",
    "multiple hypothesis tracking and data association across scans",
    "false discovery rate control over many simultaneous tests",
    "the Hough or Radon transform for lines across discontinuous looks",
    "robust statistics and order statistics for the OFF-look veto",
    "learning the session's interference from its own hits (an empirical background model)",
    "sequential testing (Wald's SPRT) across the six looks in time order",
    "information-theoretic measures of how much each look adds",
)
CRITIC_EVERY = 5
MAX_PROMPT_PARENT = 60000       # characters of a parent's code put in a request


# --- the population ------------------------------------------------------------

def _sha(text):
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def trials():
    p = OUT / "trials.jsonl"
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]


@functools.lru_cache(maxsize=2)
def _experiment(stage="full"):
    """A stage's development experiment's fingerprint (once a run: the code and blocks do not change under it);
    None with no plan or no hidden-seed planting yet. Trials of another fingerprint are not ranked with these."""
    import discovery
    try:
        return discovery.experiment(discovery.stage_plans(stage), "secret", "chronological")[0]
    except FileNotFoundError:
        return None


def board(stage="full", experiment=None):
    """Each candidate scored at `stage` in this stage's experiment once, best first."""
    experiment = experiment or _experiment(stage)
    if experiment is None:
        return []
    seen = {}
    for t in trials():
        if t.get("experiment") == experiment and t.get("stage", "full") == stage:
            seen[t["sha"]] = t
    return sorted(seen.values(), key=lambda t: t["score"], reverse=True)


def lineage():
    """{candidate file name: {"family", "parents"}} from population/index.jsonl."""
    p = POP / "index.jsonl"
    rows = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []
    return {r["name"]: r for r in rows}


def family_of(t):
    return lineage().get(Path(t["candidate"]).stem, {}).get("family", Path(t["candidate"]).stem)


def families(ranked=None):
    """{family: its candidates, best first}, the families in order of their best."""
    out = {}
    for t in ranked if ranked is not None else board():
        out.setdefault(family_of(t), []).append(t)
    return out


def parents(kind, gen):
    """The candidates a request of this kind is built on, drawn across families: refine takes the best of a family
    chosen in turn (the leader's every other time), combine the bests of two different families, explore the
    leader only as the baseline to beat."""
    ranked = board()
    if not ranked:
        return []
    fams = list(families(ranked).values())
    if kind == "combine" and len(fams) > 1:
        return [fams[0][0], fams[1 + gen % (len(fams) - 1)][0]]
    if kind == "refine" and len(fams) > 1 and gen % 2:
        return [fams[(gen // 2) % len(fams)][0]]
    return [ranked[0]]


# --- the request ---------------------------------------------------------------

def _summary(t):
    s = "; ".join(f"{k}: cut {v['cut']}, share {v['share']}"
                  + (f" [{v['share_interval'][0]}, {v['share_interval'][1]}]" if v.get("share_interval") else "")
                  + f", lowest false rate {v['lowest_rate']}, {v.get('cpu_s_a_call', '?')} s a call"
                  for k, v in t["sessions"].items())
    return f"score {t['score']} ({s})"


def _against_production(t):
    """The candidate's recovery less production's on the same blocks, each at its own matched cut, by session."""
    import discovery
    base = next((b for b in board(t.get("stage", "full"), t.get("experiment"))
                 if b["sha"] == discovery._sha(SEEDS["production"])), None)
    if base is None or base["sha"] == t["sha"]:
        return ""
    mine, theirs = discovery.trial_blocks(t["sha"], t["experiment"]), discovery.trial_blocks(base["sha"], base["experiment"])
    if not mine or not theirs:
        return ""
    out = []
    for target, s in t["sessions"].items():
        cut = lambda x: None if x["sessions"][target]["cut"] is None else discovery._float_cut(x["sessions"][target]["cut"])  # noqa: E731
        d = discovery.paired([discovery.view(b, "open") for b in mine[target]],
                             [discovery.view(b, "open") for b in theirs[target]], cut(t), cut(base))
        out.append(f"{target} {d['difference']:+.4f} [{d['interval'][0]:+.4f}, {d['interval'][1]:+.4f}]")
    return "; against production (paired): " + ", ".join(out)


def record_text(n=40):
    """The running record: every trial in one line (the last n with their notes), every refused answer in one
    line, the critics' last three notes whole and the earlier ones' first lines."""
    rows = trials()
    lines = [f"- {Path(t['candidate']).name} [{family_of(t)}, {t.get('stage', 'full')}]: {_summary(t)}"
             + (f". {t.get('note', '')}" if i >= len(rows) - n else "") for i, t in enumerate(rows)]
    rej = OUT / "rejected.jsonl"
    for r in ([json.loads(x) for x in rej.read_text(encoding="utf-8").splitlines() if x.strip()] if rej.exists() else []):
        why = r.get("why")
        lines.append(f"- {r.get('name')}: refused ({'; '.join(why) if isinstance(why, list) else why}"
                     f"{': ' + str(r.get('error', ''))[-160:] if r.get('error') else ''})")
    notes = sorted((OUT / "notes").glob("critic_*.md")) if (OUT / "notes").exists() else []
    crit = [p.read_text(encoding="utf-8") for p in notes]
    first = lambda c: next((x for x in c.splitlines() if x.strip() and not x.startswith("<!--")), "")  # noqa: E731
    older = [f"- {p.stem}: {first(c)[:300]}" for p, c in zip(notes[:-3], crit[:-3])]
    text = "\n".join(older + [c[:4000] for c in crit[-3:]])
    return "\n".join(lines) or "(nothing scored yet)", text or "(no critic yet)"


def stable():
    """What every request opens with and does not change: the brief and onoff.py (cached by the API)."""
    return (BRIEF.read_text(encoding="utf-8") + "\n## The production cadence test (onoff.py), for reference\n\n"
            "```python\n" + (ROOT / "onoff.py").read_text(encoding="utf-8") + "```\n")


def request(kind, gen):
    """(the stable part, this request's part, its parents)."""
    ps = parents(kind, gen)
    record, critics = record_text()
    parts = []
    for i, p in enumerate(ps):
        code = Path(p["candidate"]).read_text(encoding="utf-8")[:MAX_PROMPT_PARENT]
        parts.append(f"\n## Candidate {i + 1}: {Path(p['candidate']).name} (family {family_of(p)}), {_summary(p)}"
                     f"{_against_production(p)}\n\n```python\n{code}```\n")
    parts.append(f"\n## What has been tried (every trial and refusal)\n\n{record}\n\n## The critics' notes\n\n{critics}\n")
    if kind == "refine":
        task = "Improve candidate 1. Say first, in two sentences, what you change and why it should help."
    elif kind == "combine":
        task = ("Write one candidate keeping what candidates 1 and 2 each do well. Say first, in two sentences, "
                "what you take from each.")
    else:
        field = FIELDS[gen % len(FIELDS)]
        task = (f"Bring an idea from {field} to this problem. Candidate 1 is only the baseline to beat; do not "
                "edit it, write from the idea. Say first, in two sentences, what the idea is and why it could "
                "separate a signal from the ON looks from interference.")
    parts.append(f"\n## This request ({kind})\n\n{task}\n\nThen give the whole candidate file in one ```python "
                 "block. It must define judge(looks). Imports allowed: " + ", ".join(sorted(ALLOWED)) + ".\n")
    return stable(), "".join(parts), ps


def critic_request():
    import discovery
    best = board()[0]
    n = sum(len(p["blocks"]) for p in discovery._plans().values())
    code = Path(best["candidate"]).read_text(encoding="utf-8")[:MAX_PROMPT_PARENT]
    return stable(), (
            f"\n## The best candidate so far: {_summary(best)}{_against_production(best)}\n\n```python\n{code}```\n\n"
            f"## Your task\n\nArgue that this candidate is wrong or not new. Try each: is it tuned to the {n} "
            "development blocks rather than to the problem (what would happen on a new session)? Is its gain a "
            "look-elsewhere effect or a threshold moved? Is it a published method (name it, with a reference you "
            "are sure of, or say you are not sure; search the literature if you can)? Is there a statistical "
            "fault? Is the gain within the interval against production? Then say what would convince you it is "
            "real. No code. At most 400 words.\n")


# --- the model's answer ---------------------------------------------------------

def extract(answer):
    """The last ```python block of an answer, and the text before it."""
    blocks = re.findall(r"```python\s*\n(.*?)```", answer, flags=re.S)
    if not blocks:
        return None, answer.strip()
    return blocks[-1], answer.split("```python")[0].strip()


def guard(code, needs="judge"):
    """Problems that refuse a candidate before it is run: [] when none. `needs`: the function it must define
    (judge for a cadence test; plant or detect for tools/explore.py's hypotheses)."""
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return [f"does not parse: {e}"]
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            out += [f"import {a.name}" for a in n.names if a.name.split(".")[0] not in ALLOWED]
        elif isinstance(n, ast.ImportFrom):
            if (n.module or "").split(".")[0] not in ALLOWED or n.level:
                out.append(f"from {n.module} import")
        elif isinstance(n, ast.Name) and n.id in FORBIDDEN_NAMES:
            out.append(f"uses {n.id}")
        elif isinstance(n, ast.Attribute) and n.attr.startswith("__") and n.attr not in ("__init__", "__name__"):
            out.append(f"reaches {n.attr}")
        elif isinstance(n, ast.Attribute) and n.attr in FORBIDDEN_ATTRS:
            out.append(f"reaches {n.attr}")
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and "__" in n.value \
                and n.value != "__main__":
            out.append("a string naming a dunder")
        elif isinstance(n, ast.Attribute) and n.attr in ("load", "save", "loadtxt", "fromfile", "tofile", "memmap",
                                                         "genfromtxt", "savetxt", "savez", "read_text", "write_text"):
            out.append(f"file access .{n.attr}")
    if not any(isinstance(n, ast.FunctionDef) and n.name == needs for n in tree.body) and \
            not any(isinstance(n, ast.ImportFrom) and any(a.name == needs for a in n.names) for n in tree.body):
        out.append(f"defines no {needs}")
    return out


def score_file(path, note, timeout=4 * 3600, stage="full"):
    """tools/discovery.py score in its own process; its trial, or None."""
    got = subprocess.run([sys.executable, str(ROOT / "tools" / "discovery.py"), "score", str(path), "--note", note,
                          "--stage", stage], capture_output=True, text=True, timeout=timeout)
    if got.returncode:
        return {"error": (got.stderr or got.stdout)[-2000:]}
    sha = hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]
    return next((t for t in reversed(trials()) if t["sha"] == sha and t.get("stage", "full") == stage), None)


def _log(name, entry):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def candidate_file(kind, why, code):
    """The file a candidate is saved as: the model's reasons as comment lines (never code), then its code."""
    head = "".join(f"# {line}\n" for line in f"{kind}: {why[:600]}".splitlines())
    return head + "\n" + code


def quick_enough(t, base):
    """Whether a quick-stage trial goes on to the full blocks: no fewer sessions matched than the production
    test's quick trial, and its mean share recovered no more than 0.02 below production's."""
    if base is None:
        return True
    return t["score"][0] >= base["score"][0] and t["score"][1] >= base["score"][1] - 0.02


def take(answer, name, kind, say=print, parents_=()):
    """An answer made a candidate: kept whole, extracted, guarded, saved (the file written guarded again),
    scored at the quick stage and, if close enough to production there or if it starts a family (explore: a
    new idea badly built is not a bad idea, so it is not dropped on 20 blocks), on all the blocks."""
    (POP / "answers").mkdir(parents=True, exist_ok=True)
    (POP / "answers" / f"{name}.md").write_text(answer, encoding="utf-8")
    code, why = extract(answer)
    if code is None:
        _log("rejected.jsonl", {"name": name, "why": "no python block"})
        say(f"  {name}: no code in the answer")
        return None
    text = candidate_file(kind, why, code)
    problems = guard(code) or guard(text)
    if problems:
        _log("rejected.jsonl", {"name": name, "why": problems, "sha": _sha(code)})
        say(f"  {name}: refused ({'; '.join(problems[:5])})")
        return None
    path = POP / f"{name}.py"
    path.write_text(text, encoding="utf-8")
    fam = name if kind == "explore" or not parents_ else family_of(parents_[0])
    _log_pop({"name": name, "family": fam, "parents": [Path(p["candidate"]).stem for p in parents_], "kind": kind})
    note = f"{kind}: {why[:200]}"
    t = score_file(path, note, stage="quick")
    if t and "error" not in t:
        base = next((b for b in board("quick") if b["sha"] == _sha(SEED)), None)
        if kind == "explore" or quick_enough(t, base):      # a new family's first is always scored in full
            t = score_file(path, note, stage="full")
        else:
            say(f"  {name}: quick stage {_summary(t)}: not close enough to production for the full blocks")
            return t
    say(f"  {name}: {t.get('error', '')[-300:] if t and 'error' in t else (_summary(t) if t else 'no score')}")
    if t and "error" in t:
        _log("rejected.jsonl", {"name": name, "why": "scoring failed", "error": t["error"]})
    return t


def _log_pop(row):
    POP.mkdir(parents=True, exist_ok=True)
    with open(POP / "index.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(row) + "\n")


# --- generators ----------------------------------------------------------------

WEEKLY_STOP = 0.75      # claude: no call once the subscription's week (all models) is this used


def weekly_reading():
    """The last weekly usage a claude call reported, (share used, resets at), or None
    when there is none or its week has ended."""
    p = OUT / "calls.jsonl"
    if not p.exists():
        return None
    for c in reversed([json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]):
        w = c.get("seven_day")
        if c.get("generator") == "claude" and w:
            return (w["utilization"], w["resetsAt"]) if w["resetsAt"] > time.time() else None
    return None


def _weekly_ok(stop):
    """Refuses when the last reading of the week's usage is at or over `stop`, or when the last claude call brought
    no reading at all (then the stop cannot be kept). The first call of all, with no history, may go: it brings the
    first reading. A reading is at most one call old: usage elsewhere since (this chat's too) is not in it."""
    p = OUT / "calls.jsonl"
    rows = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []
    last_call = next((c for c in reversed(rows) if c.get("generator") == "claude"), None)
    if last_call is not None and not last_call.get("seven_day"):
        raise yoke.Refusal("INVALID_REQUEST", "the last claude call brought no weekly usage reading: the stop at "
                                              f"{stop:.0%} cannot be kept, so no call is made")
    last = weekly_reading()
    if last and last[0] >= stop:
        raise yoke.Refusal("INVALID_REQUEST", f"the subscription's week is {last[0]:.0%} used (stop at {stop:.0%}); "
                                     f"it resets {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(last[1]))}")


def call_claude(text, model=None, budget_usd=None, stop=WEEKLY_STOP, tools=""):
    """One request through `claude -p`. Refused before it is sent, and before each retry, by _weekly_ok; each
    call's own reading (its stream's rate_limit_event) is logged for the next."""
    for attempt in range(3):
        _weekly_ok(stop)
        try:
            return _claude_once(text, model, budget_usd, tools)
        except RuntimeError:
            five = _last_window("five_hour")
            if attempt == 2 or not five or five.get("status") == "allowed" and five["utilization"] < 0.98:
                raise
            wait = max(60.0, five["resetsAt"] - time.time() + 60)
            print(f"  the five-hour window is used up: waiting {wait / 60:.0f} min", flush=True)
            time.sleep(wait)


def _last_window(name):
    p = OUT / "calls.jsonl"
    rows = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []
    return next((c[name] for c in reversed(rows) if c.get("generator") == "claude" and c.get(name)), None)


def _claude_once(text, model, budget_usd, tools=""):
    cmd = ["claude", "-p", "--tools", tools, "--no-session-persistence", "--output-format", "stream-json", "--verbose"]
    if tools:
        cmd += ["--allowedTools", tools]
    if model:
        cmd += ["--model", model]
    if budget_usd:
        cmd += ["--max-budget-usd", str(budget_usd)]
    got = subprocess.run(cmd, input=text, capture_output=True, text=True, encoding="utf-8", timeout=1800,
                         cwd=tempfile.gettempdir())     # away from this project: its memory and notes are not sent
    reply, windows = {}, {}
    for line in got.stdout.splitlines():
        try:
            m = json.loads(line)
        except ValueError:
            continue
        if m.get("type") == "rate_limit_event":
            windows = m.get("rate_limit_info", {}).get("unifiedWindows") or windows
        elif m.get("type") == "result":
            reply = m
    _log("calls.jsonl", {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "generator": "claude",
                         "chars_in": len(text), "chars_out": len(reply.get("result") or ""),
                         "cost_usd": reply.get("total_cost_usd"), "usage": reply.get("usage"), "model": model,
                         "seven_day": windows.get("seven_day"), "five_hour": windows.get("five_hour")})
    if got.returncode or not reply or reply.get("is_error"):
        raise RuntimeError(f"claude -p failed: {(reply.get('result') or got.stderr)[-1000:]}")
    return reply.get("result", "")


def _seed(say):
    """The production test and the two-ON-hit control, each a family's first, scored at both stages."""
    POP.mkdir(parents=True, exist_ok=True)
    have = {t["sha"] for t in board()}
    for name, src in SEEDS.items():
        path = POP / f"g000_{name}.py"
        path.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        if _sha_file(path) in have:
            continue
        if path.stem not in lineage():
            _log_pop({"name": path.stem, "family": name, "parents": [], "kind": "seed"})
        say(f"scoring {name} as a first parent")
        for stage in ("quick", "full"):
            say("  " + str(score_file(path, f"the {name.replace('_', ' ')} control", stage=stage)))


def _sha_file(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


PRICES = {     # $ a million tokens: input, output, cache read, cache write (5 minutes); November 2026
    "claude-opus-5-5": (4.0, 20.0, 0.20, 5.0),
    "claude-sonnet-5-5": (2.0, 10.0, 0.10, 2.5),
    "claude-haiku-5-5": (0.10, 0.50, 0.01, 0.125),
}
DEFAULT_MODEL = "claude-opus-5-5"
MONTHLY_CAP_USD = 100.0         # the free credit a month: no call is made that could pass it
MAX_TOKENS = 64000


def call_reserve_usd(fixed, varying):
    """The most one request can cost, before it is sent: every character taken as a token at the dearest
    input price of any model (a server-side fallback may change the model), cached or not, and MAX_TOKENS of
    output at the dearest output price."""
    i = max(max(p[0], p[3]) for p in PRICES.values())
    o = max(p[1] for p in PRICES.values())
    return ((len(fixed) + len(varying)) * i + MAX_TOKENS * o) / 1e6


def spent_this_month():
    """Dollars logged for API calls since the start of this calendar month (UTC)."""
    p = OUT / "calls.jsonl"
    if not p.exists():
        return 0.0
    month = time.strftime("%Y-%m", time.gmtime())
    return sum(c.get("cost_usd") or 0.0 for c in map(json.loads, p.read_text(encoding="utf-8").splitlines())
               if c.get("utc", "").startswith(month) and c.get("generator") == "api")


def cost_usd(model, usage):
    i, o, cr, cw = PRICES.get(model, PRICES[DEFAULT_MODEL])
    return (usage.input_tokens * i + usage.output_tokens * o + (usage.cache_read_input_tokens or 0) * cr +
            (usage.cache_creation_input_tokens or 0) * cw) / 1e6


def call_api(fixed, varying, model=None, cap=MONTHLY_CAP_USD, effort="high"):
    """One request on the Anthropic API (ANTHROPIC_API_KEY, or an `ant auth login` profile): the stable
    part as a cached system prompt, the rest as the message. Refused before it is sent if this month's
    spend and CALL_RESERVE_USD would pass `cap`. A model's refusal falls back server-side ("default")."""
    model = model or DEFAULT_MODEL
    spent, reserve = spent_this_month(), call_reserve_usd(fixed, varying)
    if spent + reserve > cap:
        raise yoke.Refusal("INVALID_REQUEST", f"${spent:.2f} spent this month and this request could cost "
                                              f"${reserve:.2f}; the cap is ${cap:.2f}")
    import anthropic
    client = anthropic.Anthropic()
    with client.beta.messages.stream(
            model=model, max_tokens=MAX_TOKENS, output_config={"effort": effort},
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            system=[{"type": "text", "text": fixed, "cache_control": {"type": "ephemeral"}}],
            messages=[{"role": "user", "content": varying}]) as stream:
        msg = stream.get_final_message()
    u = msg.usage
    _log("calls.jsonl", {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "generator": "api",
                         "model": msg.model, "stop_reason": msg.stop_reason, "cost_usd": round(cost_usd(msg.model, u), 4),
                         "input_tokens": u.input_tokens, "output_tokens": u.output_tokens,
                         "cache_read": u.cache_read_input_tokens, "cache_write": u.cache_creation_input_tokens,
                         "request_id": msg._request_id})
    if msg.stop_reason == "refusal":
        return ""
    return "".join(b.text for b in msg.content if b.type == "text")


def ask(fixed, varying, generator, model=None, cap=MONTHLY_CAP_USD, budget_usd=None, stop=WEEKLY_STOP, tools=""):
    if generator == "api":
        return call_api(fixed, varying, model, cap)
    return call_claude(fixed + varying, model, budget_usd, stop, tools)


CRITIC_TOOLS = "WebSearch,WebFetch"     # the critic may look for prior art


def run(generations, live=False, generator="api", model=None, budget_usd=None, cap=MONTHLY_CAP_USD, say=print,
        stop=WEEKLY_STOP, critic_model=None):
    INBOX.mkdir(parents=True, exist_ok=True)
    if (critic_model or model or DEFAULT_MODEL) == (model or DEFAULT_MODEL):
        say(f"warning: the critic is the generator's own model ({model or DEFAULT_MODEL}): give --critic-model another")
    if live:
        import discovery
        if not discovery.check_passed():
            raise yoke.Refusal("INVALID_REQUEST", "no check pass for today's code and blocks: run "
                                                  "`discovery.py check` first (it must pass)")
        _seed(say)
    start = 1 + max((int(p.stem[1:4]) for p in POP.glob("g[0-9][0-9][0-9]_*.py")), default=0) if POP.exists() else 1
    failures = 0
    for gen in range(start, start + generations):
        kind = ("refine", "combine", "explore")[gen % 3]
        name = f"g{gen:03d}_{kind}"
        if not live or not board():
            fixed, varying = request(kind, gen)[:2] if board() else (stable(), "(dry run: no scored parent yet)\n")
            (INBOX / f"{name}.md").write_text(fixed + varying, encoding="utf-8")
            say(f"{name}: request written (about {(len(fixed) + len(varying)) // 4:,} tokens, "
                f"{len(fixed) // 4:,} of them the cached part), not sent")
            continue
        fixed, varying, ps = request(kind, gen)
        if generator == "manual":
            (INBOX / f"{name}.md").write_text(fixed + varying, encoding="utf-8")
            say(f"{name}: paste {INBOX / (name + '.md')} into the assistant; save its answer as {name}.answer.md")
            continue
        say(f"{name}: asking (about {(len(fixed) + len(varying)) // 4:,} tokens)", flush=True)
        try:
            take(ask(fixed, varying, generator, model, cap, budget_usd, stop), name, kind, say, ps)
            failures = 0
        except RuntimeError as e:      # one failed call is skipped; three in a row end the run
            failures += 1
            say(f"  {name}: {str(e)[-300:]}")
            _log("rejected.jsonl", {"name": name, "why": "the call failed", "error": str(e)[-1000:]})
            if failures >= 3:
                raise
            continue
        if gen % CRITIC_EVERY == 0 and board():
            (OUT / "notes").mkdir(parents=True, exist_ok=True)
            who = critic_model or model or DEFAULT_MODEL
            tools = CRITIC_TOOLS if generator == "claude" else ""
            head = (f"<!-- critic: {who}; generator: {model or DEFAULT_MODEL} ({generator}); web search: "
                    f"{'yes' if tools else 'no'}; another model: {'yes' if who != (model or DEFAULT_MODEL) else 'NO'} -->\n")
            (OUT / "notes" / f"critic_{gen:03d}.md").write_text(
                head + ask(*critic_request(), generator, who, cap, budget_usd, stop, tools), encoding="utf-8")
            say(f"{name}: critic's notes written ({head.strip()[5:-4]})")
        if generator == "api":
            say(f"  ${spent_this_month():.2f} of ${cap:.2f} spent this month")
        elif weekly_reading():
            say(f"  the subscription's week {weekly_reading()[0]:.0%} used (stop at {stop:.0%})")


def collect(say=print):
    for ans in sorted(INBOX.glob("*.answer.md")):
        name = ans.name[:-len(".answer.md")]
        if (POP / f"{name}.py").exists():
            continue
        kind = name.split("_", 1)[-1]
        take(ans.read_text(encoding="utf-8"), name, kind, say, parents(kind, int(name[1:4])))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--generations", type=int, default=3)
    r.add_argument("--live", action="store_true")
    r.add_argument("--generator", choices=("api", "claude", "manual"), default="api")
    r.add_argument("--model")
    r.add_argument("--max-budget-usd", type=float, help="claude -p only: its own cap a call")
    r.add_argument("--monthly-cap-usd", type=float, default=MONTHLY_CAP_USD, help="api: no call past this a month")
    r.add_argument("--weekly-stop", type=float, default=WEEKLY_STOP, help="claude: no call once the week is this used")
    r.add_argument("--critic-model", default=DEFAULT_MODEL, help="the critic's model: another than the generator's")
    sub.add_parser("collect")
    sub.add_parser("board")
    sub.add_parser("spent")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        try:
            run(a.generations, a.live, a.generator, a.model, a.max_budget_usd, a.monthly_cap_usd, stop=a.weekly_stop,
                critic_model=a.critic_model)
        except yoke.Refusal as e:
            print(f"stopped: {e}")
            sys.exit(2)
    elif a.cmd == "collect":
        collect()
    elif a.cmd == "spent":
        print(f"${spent_this_month():.2f} spent on the API this month")
        w = weekly_reading()
        print(f"the subscription's week: {w[0]:.0%} used at the last claude call" if w else
              "the subscription's week: no reading this week")
    else:
        for stage in ("full", "quick"):
            print(f"{stage} stage:")
            for t in board(stage):
                print(f"  {Path(t['candidate']).name} [{family_of(t)}]: {_summary(t)}{_against_production(t)}")


if __name__ == "__main__":
    main()
