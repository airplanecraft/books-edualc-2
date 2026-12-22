"""Offline skill workshop.
Book: Chapter 5, section 5.1
Run: python lab.py demo all
"""

if __name__ == "__main__":
    import sys as _sys
    from pathlib import Path as _Path
    if _sys.argv[1:2] in (["save-part"], ["import-part"], ["clone-lab"]):
        _here = _Path(__file__).resolve().parent
        _sys.path.insert(0, str(_here.parents[1]))
        from parts import dispatch as _parts
        _parts(_here, _sys.argv[1:])
import argparse
import subprocess
import sys

import skills
from workshop import HERE, ROOTS, exercise, probe


def shell():
    index = skills.discover(ROOTS)
    context = []
    while True:
        command = input("skills> ").strip()
        if command == "/exit":
            return
        if command == "/skills list":
            for key, (purpose, _) in index.items():
                print(key, purpose)
        elif command.startswith("/skills run "):
            try:
                key, body = skills.load(index, command.split(maxsplit=2)[2])
                context.append(body)
                print("Loaded", key)
            except (OSError, ValueError) as error:
                print(error)
        elif command == "/context":
            print("\n".join(context) or "(empty)")
        else:
            print("/skills list | /skills run NAME | /context | /exit")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["check-start"]:
        print(sys.version.split()[0], HERE, "edit skills.py")
    elif args[:2] == ["probe", "search"]:
        parser = argparse.ArgumentParser()
        parser.add_argument("--finish", choices=["API:T8", "Web:T8"])
        probe(parser.parse_args(args[2:]).finish)
    elif len(args) == 2 and args[0] in ("test", "demo"):
        sections = ["5.1", "5.2", "5.3", "5.4"]
        if args[1] not in sections + ["all"]:
            raise SystemExit("Choose 5.1 through 5.4 or all")
        if args[0] == "demo" and HERE.name == "start":
            subprocess.run([sys.executable, HERE.parent / "end/lab.py", *args], check=True)
        else:
            for section in sections if args[1] == "all" else [args[1]]:
                exercise(section)
    elif not args:
        shell()
    else:
        raise SystemExit("Unknown command")
