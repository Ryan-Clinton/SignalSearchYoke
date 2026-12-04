"""Run inside WSL by tests/test_research_engine.py: common's research engine on SignalSearchYoke's domain, one
sandboxed worker on one real cached block, with the code it is given (the guard bypassed on purpose: the sandbox
must hold alone). Its orders are a JSON file (its path the first argument): {"common": the engine's folder,
"domain": the domain file, "out": a folder for the worker's error log, "block": a block folder or null (the first
clean block), "sources": {role: source}, "ops": [request, ...], "secret": text put in the launching environment}.
It prints one JSON line: {"block": ..., "answers": [answer or {"failed": why}, ...]}."""
import json
import os
import sys
import tempfile


def main():
    orders = json.loads(open(sys.argv[1], encoding="utf-8").read())
    os.environ["SSY_RESEARCH_OUT"] = orders["out"]
    os.environ["RESEARCH_STATE"] = tempfile.mkdtemp(prefix="ssy-research-state-")
    if orders.get("secret"):
        os.environ["SSY_FAKE_SECRET"] = orders["secret"]      # in the launching process: it must not reach the code
    sys.path.insert(0, orders["common"])
    import engine
    e = engine.Engine(orders["domain"], say=lambda *a, **k: None)
    block = orders.get("block") or e.d.blocks_of("clean")[0]
    answers = []
    try:
        w = e.worker(orders["sources"], block)
    except engine.Failed as x:
        print(json.dumps({"block": block, "failed": str(x)}))
        return
    try:
        for op in orders["ops"]:
            try:
                answers.append(w.ask(op))
            except engine.Failed as x:
                answers.append({"failed": str(x)})
    finally:
        w.close()
    print(json.dumps({"block": block, "answers": answers}))


if __name__ == "__main__":
    main()
