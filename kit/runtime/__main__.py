"""Inspect the installed build or run its offline checks.
Book: Chapter 13, section 13.3
Run: python -I -m edualc /status
"""
import json
from pathlib import Path
import sys


def main():
    identity = json.loads(Path(__file__).with_name("identity.json").read_text())
    args = sys.argv[1:]
    if args == ["/status"]:
        print(identity["mode"], identity["id"])
    elif args == ["/check"]:
        from .preflight import check
        check()
    elif args[:1] == ["/work"]:
        from .tasks import work
        commands = json.loads(args[2]) if len(args) == 3 else None
        work(Path(args[1]).resolve(), commands)
    elif args[:1] == ["/evaluate"]:
        from .integration import assess
        print(json.dumps(assess(Path(args[1]))))
    elif args[:1] == ["/reject"]:
        from .tasks import reject
        reject(Path(args[1]))
    elif args[:1] == ["/team"]:
        import asyncio
        from .tasks import team
        asyncio.run(team(Path(args[1]), Path(args[2])))
    else:
        raise SystemExit("Use /status, /check, /work, /team or /reject")


if __name__ == "__main__":
    main()
