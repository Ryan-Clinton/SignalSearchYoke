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

Every CRITIC_EVERY generations the best candidate is sent to a critic,
asked to argue it is wrong: overfitted to the blocks, a known method, a
statistical fault. Its answer joins the record the next requests see.

Generators:

- api (the default): the Anthropic API, Claude Opus 5.5 at high effort, the
  brief and onoff.py sent as a cached system prompt; every call's tokens
  and dollars logged in calls.jsonl, and no call made that could take this
  month's spend past --monthly-cap-usd (100, the free credit);
- claude: Claude Code headless on its subscription (`claude -p`, no tools,
  no saved session), its reply's notional cost logged with the
  subscription's weekly usage, which every call reports; no call is made
  once the last reading is at or over --weekly-stop (0.75 of the week);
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
ALLOWED, no file, process or network access, no dunder tricks. That keeps a
model from reading the planted signals off the disk by accident or design;
it is a filter, not a sandbox, and the candidates are still read.
"""
import argparse
import ast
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
SEED = "from onoff import judge  # the production cadence test, unchanged\n"
ALLOWED = {"math", "itertools", "collections", "functools", "heapq", "statistics", "numpy", "onoff", "searching",
           "dataclasses", "typing", "bisect"}
FORBIDDEN_NAMES = {"open", "exec", "eval", "compile", "__import__", "globals", "locals", "vars", "input",
                   "breakpoint", "memoryview", "setattr", "delattr"}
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


def board():
    """Each scored candidate once, best first: (score, sha, path, sessions, note)."""
    seen = {}
    for t in trials():
        seen[t["sha"]] = t
    return sorted(seen.values(), key=lambda t: t["score"], reverse=True)


def parents(kind, gen):
    """The candidates a request of this kind is built on."""
    ranked = board()
    if not ranked:
        return []
    if kind == "combine" and len(ranked) > 1:
        other = ranked[1 + gen % min(4, len(ranked) - 1)]
        return [ranked[0], other]
    return [ranked[0]]


# --- the request ---------------------------------------------------------------

def _summary(t):
    s = "; ".join(f"{k}: cut {v['cut']}, share {v['share']}, lowest false rate {v['lowest_rate']}"
                  for k, v in t["sessions"].items())
    return f"score {t['score']} ({s})"


def record_text(n=40):
    """The running record: each trial in one line, and the critics' notes."""
    lines = [f"- {Path(t['candidate']).name}: {_summary(t)}. {t.get('note', '')}" for t in trials()[-n:]]
    notes = sorted((OUT / "notes").glob("critic_*.md")) if (OUT / "notes").exists() else []
    crit = "\n\n".join(p.read_text(encoding="utf-8")[:4000] for p in notes[-3:])
    return "\n".join(lines) or "(nothing scored yet)", crit or "(no critic yet)"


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
        parts.append(f"\n## Candidate {i + 1}: {Path(p['candidate']).name}, {_summary(p)}\n\n```python\n{code}```\n")
    parts.append(f"\n## What has been tried\n\n{record}\n\n## The critic's last notes\n\n{critics}\n")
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
    best = board()[0]
    code = Path(best["candidate"]).read_text(encoding="utf-8")[:MAX_PROMPT_PARENT]
    return stable(), (
            f"\n## The best candidate so far: {_summary(best)}\n\n```python\n{code}```\n\n"
            "## Your task\n\nArgue that this candidate is wrong or not new. Try each: is it tuned to the 40 "
            "development blocks rather than to the problem (what would happen on a new session)? Is its gain a "
            "look-elsewhere effect or a threshold moved? Is it a published method (name it, with a reference you "
            "are sure of, or say you are not sure)? Is there a statistical fault? Then say what would convince "
            "you it is real. No code. At most 400 words.\n")


# --- the model's answer ---------------------------------------------------------

def extract(answer):
    """The last ```python block of an answer, and the text before it."""
    blocks = re.findall(r"```python\s*\n(.*?)```", answer, flags=re.S)
    if not blocks:
        return None, answer.strip()
    return blocks[-1], answer.split("```python")[0].strip()


def guard(code):
    """Problems that refuse a candidate before it is run: [] when none."""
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
        elif isinstance(n, ast.Attribute) and n.attr in ("load", "save", "loadtxt", "fromfile", "tofile", "memmap",
                                                         "genfromtxt", "savetxt", "savez", "read_text", "write_text"):
            out.append(f"file access .{n.attr}")
    if not any(isinstance(n, ast.FunctionDef) and n.name == "judge" for n in tree.body) and \
            not any(isinstance(n, ast.ImportFrom) and any(a.name == "judge" for a in n.names) for n in tree.body):
        out.append("defines no judge")
    return out


def score_file(path, note, timeout=3 * 3600):
    """tools/discovery.py score in its own process; its trial, or None."""
    got = subprocess.run([sys.executable, str(ROOT / "tools" / "discovery.py"), "score", str(path), "--note", note],
                         capture_output=True, text=True, timeout=timeout)
    if got.returncode:
        return {"error": (got.stderr or got.stdout)[-2000:]}
    sha = hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]
    return next((t for t in reversed(trials()) if t["sha"] == sha), None)


def _log(name, entry):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def take(answer, name, kind, say=print):
    """An answer made a candidate: extracted, guarded, saved, scored."""
    code, why = extract(answer)
    if code is None:
        _log("rejected.jsonl", {"name": name, "why": "no python block"})
        say(f"  {name}: no code in the answer")
        return None
    problems = guard(code)
    if problems:
        _log("rejected.jsonl", {"name": name, "why": problems, "sha": _sha(code)})
        say(f"  {name}: refused ({'; '.join(problems[:5])})")
        return None
    POP.mkdir(parents=True, exist_ok=True)
    path = POP / f"{name}.py"
    path.write_text(f'"""{kind}: {why[:600]}"""\n' + code, encoding="utf-8")
    t = score_file(path, f"{kind}: {why[:200]}")
    say(f"  {name}: {t.get('error', '')[-300:] if t and 'error' in t else (_summary(t) if t else 'no score')}")
    if t and "error" in t:
        _log("rejected.jsonl", {"name": name, "why": "scoring failed", "error": t["error"]})
    return t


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


def call_claude(text, model=None, budget_usd=None, stop=WEEKLY_STOP):
    """One request through `claude -p`. Refused before it is sent when the last
    reading of the week's usage is at or over `stop`; each call's own reading
    (its stream's rate_limit_event) is logged for the next."""
    last = weekly_reading()
    if last and last[0] >= stop:
        raise yoke.Refusal("INVALID_REQUEST", f"the subscription's week is {last[0]:.0%} used (stop at {stop:.0%}); "
                                     f"it resets {time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime(last[1]))}")
    for attempt in range(3):
        try:
            return _claude_once(text, model, budget_usd)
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


def _claude_once(text, model, budget_usd):
    cmd = ["claude", "-p", "--tools", "", "--no-session-persistence", "--output-format", "stream-json", "--verbose"]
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
    if board():
        return
    POP.mkdir(parents=True, exist_ok=True)
    path = POP / "g000_production.py"
    path.write_text(SEED, encoding="utf-8")
    say("scoring the production test as the first parent")
    say("  " + str(score_file(path, "the production cadence test")))


PRICES = {     # $ a million tokens: input, output, cache read, cache write (5 minutes); November 2026
    "claude-opus-5-5": (4.0, 20.0, 0.20, 5.0),
    "claude-sonnet-5-5": (2.0, 10.0, 0.10, 2.5),
    "claude-haiku-5-5": (0.10, 0.50, 0.01, 0.125),
}
DEFAULT_MODEL = "claude-opus-5-5"
MONTHLY_CAP_USD = 100.0         # the free credit a month: no call is made that could pass it
CALL_RESERVE_USD = 2.0          # the most one call is taken to cost, when the cap is checked before it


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
    spent = spent_this_month()
    if spent + CALL_RESERVE_USD > cap:
        raise yoke.Refusal("INVALID_REQUEST", f"${spent:.2f} spent this month; the cap is ${cap:.2f}")
    import anthropic
    client = anthropic.Anthropic()
    with client.beta.messages.stream(
            model=model, max_tokens=64000, output_config={"effort": effort},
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


def ask(fixed, varying, generator, model=None, cap=MONTHLY_CAP_USD, budget_usd=None, stop=WEEKLY_STOP):
    if generator == "api":
        return call_api(fixed, varying, model, cap)
    return call_claude(fixed + varying, model, budget_usd, stop)


def run(generations, live=False, generator="api", model=None, budget_usd=None, cap=MONTHLY_CAP_USD, say=print,
        stop=WEEKLY_STOP):
    INBOX.mkdir(parents=True, exist_ok=True)
    if live:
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
        fixed, varying, _ = request(kind, gen)
        if generator == "manual":
            (INBOX / f"{name}.md").write_text(fixed + varying, encoding="utf-8")
            say(f"{name}: paste {INBOX / (name + '.md')} into the assistant; save its answer as {name}.answer.md")
            continue
        say(f"{name}: asking (about {(len(fixed) + len(varying)) // 4:,} tokens)", flush=True)
        try:
            take(ask(fixed, varying, generator, model, cap, budget_usd, stop), name, kind, say)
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
            (OUT / "notes" / f"critic_{gen:03d}.md").write_text(
                ask(*critic_request(), generator, model, cap, budget_usd, stop), encoding="utf-8")
            say(f"{name}: critic's notes written")
        if generator == "api":
            say(f"  ${spent_this_month():.2f} of ${cap:.2f} spent this month")
        elif weekly_reading():
            say(f"  the subscription's week {weekly_reading()[0]:.0%} used (stop at {stop:.0%})")


def collect(say=print):
    for ans in sorted(INBOX.glob("*.answer.md")):
        name = ans.name[:-len(".answer.md")]
        if (POP / f"{name}.py").exists():
            continue
        take(ans.read_text(encoding="utf-8"), name, name.split("_", 1)[-1], say)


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
    sub.add_parser("collect")
    sub.add_parser("board")
    sub.add_parser("spent")
    a = ap.parse_args(argv)
    if a.cmd == "run":
        try:
            run(a.generations, a.live, a.generator, a.model, a.max_budget_usd, a.monthly_cap_usd, stop=a.weekly_stop)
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
        for t in board():
            print(f"{Path(t['candidate']).name}: {_summary(t)}")


if __name__ == "__main__":
    main()
