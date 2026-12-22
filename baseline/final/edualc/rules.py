"""Inspect project preferences and outgoing text.
Book: Chapter 10, section 10.1
Run: python -m edualc.rules
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "rule_project"
FILES = ("EDUALC.md", "reports/EDUALC.md", "archive/EDUALC.md")
IDS = ("TASK-104", "TASK-217")


# region: resolve
def preferences(root, target, allowed):
    root = Path(root).resolve()
    directory = (root / target).resolve()
    relative = directory.relative_to(root)
    result = {"format": "ids", "source": "default"}
    current = root
    for part in ("", *relative.parts):
        current = current / part
        candidate = current / "EDUALC.md"
        name = candidate.relative_to(root).as_posix()
        if name not in allowed or candidate.resolve() != candidate:
            continue
        if candidate.is_file():
            for line in candidate.read_text(encoding="utf-8").splitlines():
                key, _, value = line.partition(":")
                if (key.strip() == "format" and
                        value.strip() in {"ids", "count", "lines"}):
                    result = {"format": value.strip(), "source": name}
    return result
# endregion


def render(mode):
    if mode == "count":
        return str(len(IDS))
    return ("\n" if mode == "lines" else ", ").join(IDS)


# region: snapshot
def snapshot(messages):
    return [item["content"] for item in messages if item["role"] == "user"]
# endregion


def handle(line, state):
    history = state.setdefault("history", [])
    events = state.setdefault("rule_events", [])
    if line == "/clear":
        if state.get("pending"):
            return "Finish the pending action first."
        history.clear()
        return "Conversation cleared."
    if line == "/trace":
        return "\n".join(f"{i}: request" for i in range(1, len(events) + 1)) or "No requests."
    if line.startswith("/inspect"):
        parts = line.split()
        if len(parts) != 2 or not parts[1].isascii() or not parts[1].isdecimal():
            return "Use /inspect NUMBER."
        number = int(parts[1])
        if not 1 <= number <= len(events):
            return "Unknown event."
        event = events[number - 1]
        return f"users={event['users']!r}; format={event['format']}; source={event['source']}"
    if line.startswith("/") or not line.strip():
        return None
    pref = preferences(state.get("root", ROOT), state.get("target", "."), state.get("allowed", FILES if "target" in state else ()))
    history.append({"role": "user", "content": line})
    messages = [{"role": "system", "content": "Output format: " + pref["format"]}, *history]
    events.append({"users": snapshot(messages), **pref})
    answer = render(pref["format"])
    history.append({"role": "assistant", "content": answer})
    return answer


def main():
    for clear in (False, True):
        state = {}
        for line in ["List tasks with full identifiers.", *(["/clear"] if clear else []),
                     "List tasks.", "/trace", "/inspect 1", "/inspect 2"]:
            print("> " + line)
            print(handle(line, state))


if __name__ == "__main__":
    main()
