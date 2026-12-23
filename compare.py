"""Record two scheduling policies on the same two view changes.
Book: Chapter 12, section 12.5
Run: python compare.py replay
"""
import ast
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import sys
import time
import gateway
from factory import tasks, view_source

HERE = Path(__file__).resolve().parent
ROLES = ("cli", "board")


def validate(role, source):
    """Admit only the exact exercise syntax. Never execute arbitrary replies."""
    if role not in ROLES or len(source) > 2048 or not source.isascii():
        raise ValueError("Unknown view or unexpected text")
    if ast.dump(ast.parse(source)) != ast.dump(ast.parse(view_source(role, True))):
        raise ValueError("Review the unexpected edit offline")
    return source


def payload(role, initial=False):
    title = "Ready" if role == "cli" else "Board"
    result = ("the ready list" if role == "cli" else
              "a tuple of two function calls: call ready with project, then call waiting with project. Empty lists are wrong")
    if initial and role == "board":
        result = "a pair of the ready list followed by the waiting list"
    spec = (f"Finish {role}_view.py for TaskFlow. Here is the starter:\n{view_source(role)}"
            f"\nSet TITLE to {title}. Replace the placeholder return value with {result} "
            "for the requested project. Call the imported functions directly on project. "
            "Keep both imports unchanged. No extra statements, comments, hints or markdown. "
            "Return JSON with key source containing the complete Python module. "
            f"Sample rows: {json.dumps(tasks('integration'))}")
    return dict(model=gateway.LOCAL, think=False, stream=False, format="json",
                options=dict(temperature=0, seed=17, num_predict=256),
                messages=[dict(role="user", content=spec)])


def rejected():
    runs = json.loads((HERE / "first-attempt.json").read_text())
    row = runs[1]["calls"][1]
    source = json.loads(row["response"]["message"]["content"])["source"]
    if row["usage"]["feature"] != "parallel-board" or "return [], []" not in source:
        raise ValueError("Missing failed board proposal")
    return source


def record(initial=False):
    path = Path(".edualc") / f"pair-{time.time_ns()}"
    path.mkdir(parents=True)
    print(path, flush=True)
    def send(role):
        row = gateway.local(payload(role, initial), mode + "-" + role)
        (path / f"{mode}-{role}.json").write_text(json.dumps(row, indent=2))
        return row

    runs = []
    for mode in ("serial", "parallel"):
        start = time.monotonic_ns()
        if mode == "serial":
            calls = list(map(send, ROLES))
        else:
            with ThreadPoolExecutor(2) as pool:
                calls = list(pool.map(send, ROLES))
        runs.append(dict(mode=mode, wall_ns=time.monotonic_ns()-start, calls=calls))
    target = path / "runs.json"
    target.write_text(json.dumps(runs, indent=2)+"\n")
    replay(target, initial)


def replay(path=HERE / "view-runs.json", initial=False):
    runs = json.loads(path.read_text())
    if [r["mode"] for r in runs] != ["serial", "parallel"]:
        raise ValueError("Need both runs")
    proposals = {}
    for run in runs:
        rows = []
        for role, item in zip(ROLES, run["calls"], strict=True):
            if item["request"] != payload(role, initial):
                raise ValueError("Different task")
            reply = item["response"]
            source = json.loads(reply["message"]["content"])["source"]
            if initial and role == "board":
                print(run["mode"], "review only", source.splitlines()[-1])
            else:
                proposals[run["mode"], role] = validate(role, source)
            usage = item["usage"]
            if (usage["feature"] != run["mode"] + "-" + role or usage["api_usd"] != 0
                    or reply["model"] != gateway.LOCAL or reply["done_reason"] != "stop" or usage["model"] != gateway.LOCAL
                    or usage["input"] != reply["prompt_eval_count"]
                    or usage["output"] != reply["eval_count"]):
                raise ValueError("Incomplete response or inconsistent usage")
            rows.append(usage)
        overlap = max(0, min(x["end_ns"] for x in rows) - max(x["start_ns"] for x in rows))
        print(run["mode"], sum(x["input"] for x in rows), sum(x["output"] for x in rows),
              "wall_ms", round(run["wall_ns"]/1e6), "overlap_ms", round(overlap/1e6))
    return proposals


if __name__ == "__main__":
    if sys.argv[1:] == ["record"]:
        record()
    elif sys.argv[1:] == ["first"]:
        replay(HERE / "first-attempt.json", True)
    elif sys.argv[1:] == ["record-first"]:
        record(True)
    elif sys.argv[1:2] == ["replay"]:
        print("First board (review only):", rejected(), sep="\n")
        result = replay(*[Path(p) for p in sys.argv[2:]])
        for key, text in result.items():
            print(*key, text, sep="\n")
    else:
        raise SystemExit("Use first, replay [runs.json], record-first or record")
