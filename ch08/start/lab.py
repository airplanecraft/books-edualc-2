"""Exercise the bundled extension in a local project.
Book: Chapter 8, section 8.3
Run: python lab.py test all
"""

if __name__ == "__main__":
    import sys as _sys
    from pathlib import Path as _Path
    if _sys.argv[1:2] in (["save-part"], ["import-part"], ["clone-lab"]):
        _here = _Path(__file__).resolve().parent
        _sys.path.insert(0, str(_here.parents[1]))
        from parts import dispatch as _parts
        _parts(_here, _sys.argv[1:])
import asyncio
import json
import shutil
import sys
import tempfile
from pathlib import Path

from edualc import plugin
from edualc.client import validate

ROOT = Path(__file__).resolve().parent

def connect(path):
    from mcp import Client, StdioServerParameters
    return Client(StdioServerParameters(command=sys.executable, args=[str(path), "team"]))


async def run(commands=None):
    root = ROOT if commands is None else Path(tempfile.mkdtemp())
    target = root / ".installed" / "team-kit"
    source = ROOT / "team-kit"
    registry = {"skill:base": "original"}
    handle = None
    try:
        while True:
            cmd = input("> ") if commands is None else next(commands, "/quit")
            if cmd == "/quit":
                break
            if cmd == "/status":
                print(plugin.__file__, source)
            elif cmd == "/plugins inspect":
                print(source, plugin.inspect(source))
            elif cmd == "/plugins install team-kit":
                plugin.install(source, target)
                print("installed")
            elif cmd == "/plugins enable team-kit" and handle is None:
                print(plugin.inspect(target))
                if (input("Allow local service and hook? ") if commands is None else next(commands)) == "yes":
                    try:
                        handle = await plugin.enable(target, registry, connect)
                    except Exception as error:
                        if commands is not None:
                            raise
                        print("enable failed:", type(error).__name__)
                    else:
                        assert registry["hook:require-title"]("") is False
                        assert registry["hook:require-title"]("Task") is True
                        assert registry["skill:review"] == (source / "review.md").read_text()
                        print("enabled")
            elif cmd == "/plugins disable team-kit" and handle:
                await handle.aclose()
                handle = None
                assert registry == {"skill:base": "original"}
            elif cmd == "/plugins remove team-kit" and handle is None:
                shutil.rmtree(target)
            elif cmd.startswith("/remember "):
                (root / "memory.txt").write_text(cmd[10:])
            elif cmd == "/memory":
                print((root / "memory.txt").read_text())
            elif cmd in ("/skills", "/mcp list"):
                prefix = "skill:" if cmd == "/skills" else "tool:"
                print(sorted(k for k in registry if k.startswith(prefix)))
            elif cmd == "/probe":
                print("empty title accepted:", registry["hook:require-title"](""))
            elif cmd == "/rules Docs":
                reply = await registry["tool:rules"].call_tool("rules", {"project": "Docs"})
                conditions = validate(json.loads(reply.content[0].text), "Docs")
                assert conditions == ()
                print("Docs conditions:", conditions)
            else:
                print("unavailable")
    finally:
        if handle:
            await handle.aclose()
        if commands is not None:
            shutil.rmtree(root)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["sandbox", "plugin"]:
        dest = Path(tempfile.mkdtemp()) / "project"
        shutil.copytree(ROOT, dest, ignore=shutil.ignore_patterns("env", ".venv", ".installed", "__pycache__", "memory.txt"))
        print(dest)
    elif args == ["test", "all"]:
        asyncio.run(run(iter(["/remember keep", "/plugins install team-kit", "/plugins enable team-kit",
                              "yes", "/skills", "/mcp list", "/probe", "/rules Docs",
                              "/plugins disable team-kit", "/plugins remove team-kit", "/memory"])))
    elif args == ["check-start"]:
        print(plugin.inspect(ROOT / "team-kit"))
    else:
        asyncio.run(run())
