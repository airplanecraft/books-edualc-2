"""Compare one historic tool call with optional, metered TaskFlow requests.
Book: Chapter 12, section 12.5
Run: python model_lab.py history
"""
import json
from pathlib import Path
import sys
import time
from baseline.final.edualc import gateway

ROOT = Path(__file__).resolve().parent
ROWS = {"Web": [["T5", "open", None], ["T8", "open", "T5"]],
        "API": [["T8", "open", None], ["T9", "open", None], ["T10", "open", "T9"]]}


def historical():
    trace = json.loads((ROOT / "tool-call.json").read_text())
    raw = trace["steps"][0]["text"]
    assistant, end = json.JSONDecoder().raw_decode(raw)
    result = json.loads(raw[end:])
    request, = assistant["tool_calls"]
    if result["tool_call_id"] != request["id"]:
        raise ValueError("Unmatched response")
    print("Recorded:", trace["recordedAt"], trace["model"], "New calls: 0")
    print(request["function"])
    print(result["content"])


def tool(name, fields):
    return {"type": "function", "function": {"name": name, "parameters": {
        "type": "object", "required": list(fields), "additionalProperties": False,
        "properties": {s: {"type": "string"} for s in fields}}}}


def request(role):
    if role == "plan":
        task = "Choose between a serial edit and two separate view edits. Give a reason."
        tools = [tool("delegate", ["strategy", "reason"]), tool("read_rules", ["project"])]
    else:
        output = "ready(project)" if role == "cli" else "(ready(project), waiting(project))"
        task = f"Propose {role}_view.py. Import ready, waiting from core. Set TITLE, define view(project) returning {output}."
        tools = [tool("propose", ["filename", "source"]), tool("read_rules", ["project"])]
    prompt = f"TaskFlow. Two files cli_view.py, board_view.py. Fixed shared API. {task} Use one tool. {ROWS}"
    return {"model": gateway.MODEL, "messages": [{"role": "user", "content": prompt}], "tools": tools}


def call(role, directory):
    started = time.monotonic()
    reply = gateway.send(request(role), "edualc-v2-" + role)
    if "error" in reply:
        raise SystemExit(str(reply["error"]))
    message = reply["choices"][0]["message"]
    record = dict(role=role, message=message, usage=reply.get("usage"),
                  seconds_including_confirmation=time.monotonic()-started)
    (directory / (role + ".json")).write_text(json.dumps(record, indent=2), encoding="utf-8")
    print(record)
    return message


def live():
    folder = Path(".edualc") / str(time.time_ns())
    folder.mkdir(parents=True)
    message = call("plan", folder)
    first, = message.get("tool_calls") or [None]
    if not first or first["function"]["name"] != "delegate":
        raise SystemExit("Planner did not delegate. Review the saved response.")
    print("Review plan. The operator owns the two subsequent requests.")
    for role in ["cli", "board"]:
        message = call(role, folder)
        item, = message.get("tool_calls") or [None]
        if not item or item["function"]["name"] != "propose":
            raise SystemExit("No proposal. Stop and review.")
        args = json.loads(item["function"]["arguments"])
        if args.get("filename") != role + "_view.py" or not isinstance(args.get("source"), str):
            raise SystemExit("Wrong target. Stop and review.")
        (folder / (role + ".txt")).write_text(args["source"], encoding="utf-8")
    print("Review untrusted text only. No files applied:", folder)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["history"]:
        historical()
    elif args == ["check"]:
        print("No network. Three calls maximum. Only synthetic data.")
        for part in ("plan", "cli", "board"):
            print(json.dumps(request(part)))
        print("Model", gateway.MODEL, "reserve USD", 3 * gateway.RESERVE)
        if not gateway.check():
            raise SystemExit(1)
    elif args == ["live"]:
        live()
    else:
        raise SystemExit("Use history, check or live")
