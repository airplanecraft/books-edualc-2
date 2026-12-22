"""Offline session recovery workshop.
Book: Chapter 3, section 3.1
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
import shutil
import sys
import tempfile
from pathlib import Path
from uuid import uuid4

import session as s

HERE = Path(__file__).resolve().parent
from workshop import emit, exercise, prepare, record_failure, status, write


def main(args):
    cmd = args[0] if args else "shell"
    if cmd == "check-start":
        print(sys.version.split()[0], HERE, "edit session.py; target: recover W1")
    elif cmd in ("demo", "test"):
        section = args[1] if len(args) > 1 else input("Section (3.1-3.5 or all): ")
        if cmd == "demo" and HERE.name == "start":
            import subprocess
            subprocess.run([sys.executable, HERE.parent / "end/lab.py", "demo", section], check=True)
            return
        for item in ([f"3.{i}" for i in range(1, 6)] if section == "all" else [section]):
            with tempfile.TemporaryDirectory() as tmp:
                exercise(Path(tmp), item)
    elif cmd in ("prepare", "preflight"):
        root = HERE / ("session-" + uuid4().hex[:10])
        prepare(root)
        if args[1:] == ["failed"]:
            record_failure(root)
        elif cmd == "preflight":
            emit(root, "rejected")
        (HERE / ".current").write_text(root.name)
        print(root.name, root / "card.txt")
    else:
        root = HERE / (HERE / ".current").read_text()
        if cmd == "interrupt":
            if input("Approve W1 write? [yes/no] ") == "yes":
                if status(root) != "submit a new proposal":
                    raise ValueError("fresh proposal required")
                write(root)
                print(root.name, "stopped before testing")
            else:
                emit(root, "rejected")
        elif cmd == "damage":
            copy = root / "damaged.jsonl"
            shutil.copyfile(root / "events.jsonl", copy)
            with copy.open("rb+") as stream:
                stream.truncate(copy.stat().st_size - 2)
            print("complete rows:", len(s.replay(copy)[1]))
        elif cmd == "shell":
            plans = {root.name: []}
            active = root.name
            while True:
                words = input("session> ").split()
                if not words:
                    continue
                command, *rest = words
                if command == "/exit":
                    return
                if command == "/sessions":
                    print(*(p.name for p in HERE.glob("session-*")))
                elif command in ("/resume", "/trace"):
                    name = rest[0] if rest else root.name
                    if name not in {p.name for p in HERE.glob("session-*")}:
                        print("unknown session")
                        continue
                    selected = HERE / name
                    if command == "/resume":
                        root = selected
                        active = name
                        plans.setdefault(name, [])
                        print(status(root))
                    else:
                        for event in s.replay(selected / "events.jsonl")[1]:
                            if len(rest) < 2 or event["action"] == rest[1]:
                                print(event)
                elif command == "/plan":
                    if rest:
                        plans[active] = [" ".join(rest)]
                    print(active, plans[active])
                elif command == "/fork":
                    child = s.fork(active, plans[active])
                    active += "-fork"
                    plans[active] = child["plan"]
                    print(active, "shares", root / "card.txt")
                else:
                    print("/sessions /resume ID /trace ID W1 /plan TEXT /fork /exit")


if __name__ == "__main__":
    main(sys.argv[1:])
