"""Use installed modules for local worktree tasks and historical review.
Book: Chapter 13, section 13.3
Run: python -I -m edualc /work PATH
"""
import asyncio
import json
from pathlib import Path
import sys
from . import client, engine, evaluate, plugin, sidebar, trees


def work(main, commands=None):
    rows = sidebar.sample(main)
    for role in ("cli", "board"):
        key = role + "_view.py"
        path = trees.target(main, role, key)
        if rows.get(str(path.parent), (None,))[0] != role:
            raise SystemExit("Wrong worktree")
        if not (main.parent / "drafts" / key).is_file():
            raise SystemExit("Write both drafts first.")
    print("Current worktrees:", sorted(rows))
    engine.run(main, commands)


def reject(trace):
    data = json.loads(trace.read_text(encoding="utf-8"))
    text = data["steps"][0]["text"]
    raw, end = json.JSONDecoder().raw_decode(text)
    call, = raw["tool_calls"]
    if json.loads(text[end:])["tool_call_id"] != call["id"]:
        raise SystemExit("Mismatched tool result")
    print(call["function"])
    decision = evaluate.record_decision("history", call["id"], False)
    if decision["approved"] is not False:
        raise SystemExit("Historical action accepted")
    print(json.dumps(decision))


async def team(folder, sdk):
    sys.path.append(str(sdk))
    from mcp import Client, StdioServerParameters

    registry = {}

    def connect(path):
        return Client(StdioServerParameters(command=str(sys.argv[4]), args=[str(path), "team"]))

    handle = await plugin.enable(folder, registry, connect)
    async with handle:
        response = await registry["tool:rules"].call_tool("rules", {"project": "Web"})
        values = client.validate(json.loads(response.content[0].text), "Web")
        if not values or registry["hook:require-title"](" "):
            raise SystemExit("Invalid rule or hook")
        print("Live local service:", values)
    if registry:
        raise SystemExit("Plugin did not unload")
