"""Build and inspect a local request.
Book: Chapter 11, section 11.1
Run: python -m edualc.context
"""
import hashlib
import json
from pathlib import Path

SOURCE = Path(__file__).with_name("context_log.txt")
ALLOW = {"role", "content", "type", "text", "tool_calls", "tool_call_id", "id", "function", "name"}


# region: snapshot
def snapshot(value):
    if isinstance(value, list):
        return [snapshot(item) for item in value]
    if isinstance(value, dict):
        copy = {k: snapshot(v) for k, v in value.items() if k in ALLOW}
        if value.keys() - ALLOW:
            copy["[other fields]"] = "[omitted]"
        return copy
    return value
# endregion


def msg(role, text):
    return {"role": role, "content": [{"type": "text", "text": text}]}


def chars(messages):
    return len(json.dumps(messages, ensure_ascii=False, separators=(",", ":")))


# region: pack
def pack(required, groups, limit, reserve):
    chosen = list(required)
    if chars(chosen) + reserve > limit:
        raise ValueError("Narrow the task.")
    omitted = []
    for name, group in groups:
        candidate = chosen[:-1] + group + chosen[-1:]
        if chars(candidate) + reserve <= limit:
            chosen = candidate
        else:
            omitted.append(name)
    return chosen, omitted
# endregion


def inspect_event(event):
    return f"{event['id']} omitted={event['omitted']} " + json.dumps(event['messages'])


def handle(line, state):
    events = state.setdefault("context_events", [])
    options = state.setdefault("context_options", {"pin": "", "removed": set(), "compact": False})
    if line == "/context inspect":
        return "\n".join(map(inspect_event, events[-2:])) or "No requests."
    if line == "/context diff":
        if len(events) < 2:
            return "Make two requests."
        a, b = [set(e["included"]) for e in events[-2:]]
        return f"removed={sorted(a-b)} added={sorted(b-a)}"
    if line == "/context compact":
        options["compact"] = True
        return "Compact on."
    parts = line.split()
    if parts[:1] == ["/context"]:
        if len(parts) != 3 or parts[1] not in {"pin", "remove"} or parts[2] not in {"log", "convention"}:
            return "Use pin/remove with log or convention."
        action, name = parts[1:]
        if action == "pin":
            options["pin"] = name
            options["removed"].discard(name)
        else:
            options["removed"].add(name)
        return f"{action} {name}"
    if line not in {"Review failure", "Review convention"}:
        return None
    lines = SOURCE.read_text(encoding="utf-8").splitlines()
    version = hashlib.sha256("\n".join(lines).encode()).hexdigest()[:12]
    log = (f"context_log.txt:{len(lines)}@{version} {lines[-1]}"
           if options["compact"] else "\n".join(lines))
    pool = {"log": [msg("user", log)], "convention": [msg("user", "Use case IDs.")]}
    order = ["convention", "log"] if line.endswith("convention") else ["log", "convention"]
    if options["pin"]:
        order.sort(key=lambda name: name != options["pin"])
    groups = [(n, pool[n]) for n in order if n not in options["removed"]]
    try:
        messages, skipped = pack([msg("system", "Report evidence."), msg("user", line)],
                                 groups, state.get("context_limit", 570), 60)
    except ValueError as error:
        return str(error)
    included = [n for n, _ in groups if n not in skipped]
    ledger = state.setdefault("rule_events", [])
    ledger.append({"users": [m["content"][0]["text"] for m in messages if m["role"] == "user"],
                   "format": "context", "source": "context_log.txt"})
    events.append({"id": len(ledger), "messages": snapshot(messages), "included": included,
                   "omitted": sorted(set(pool)-set(included))})
    return next((m["content"][0]["text"].splitlines()[-1] for m in messages
                 if "FAIL " in m["content"][0]["text"]), "No failure evidence.")


def demo():
    state = {}
    return "\n".join(handle(command, state) for command in
                     ("Review convention", "Review failure", "/context inspect", "/context diff"))


if __name__ == "__main__":
    print(demo())
