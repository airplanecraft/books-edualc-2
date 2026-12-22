"""Read the one file registered for the TaskFlow exercise.
Book: Chapter 4, section 4.2
Run: python lab.py test
"""
import json
from pathlib import Path

TOOLS = [{
    "type": "function",
    "function": {
        "name": "read_line",
        "description": "Read the local TaskFlow search function.",
        "parameters": {
            "type": "object",
            "properties": {"key": {"type": "string", "enum": ["line"]}},
            "required": ["key"],
            "additionalProperties": False,
        },
    },
}]


def read_line(key, on_read=None):
    if key != "line":
        return "Error: unknown file key."
    try:
        path = Path("taskflow/search.py")
        if path.parent.is_symlink() or path.is_symlink():
            return "Error: linked practice file."
        content = path.read_text(encoding="utf-8")
        if on_read:
            on_read()
        return content
    except FileNotFoundError:
        return "Error: taskflow/search.py is missing."


def execute(call, on_read=None):
    function = call.get("function")
    registry = {"read_line": read_line}
    if not isinstance(function, dict) or function.get("name") != "read_line":
        return "Error: unknown tool."
    try:
        arguments = json.loads(function["arguments"])
    except (KeyError, ValueError, TypeError):
        return "Error: invalid JSON arguments."
    if not isinstance(arguments, dict) or set(arguments) != {"key"}:
        return "Error: expected exactly one argument named key."
    handler = registry[function["name"]]
    return handler(arguments["key"], on_read)


def dispatch(calls, on_read=None):
    seen = set()
    for call in calls:
        identifier = call.get("id") if isinstance(call, dict) else None
        if not isinstance(identifier, str) or not identifier.strip() or identifier in seen:
            raise ValueError("Each call needs a distinct, nonempty id.")
        seen.add(identifier)

    return [
        {"role": "tool", "tool_call_id": call["id"], "content": execute(call, on_read)}
        for call in calls
    ]
