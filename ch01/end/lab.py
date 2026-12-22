"""Open the chapter exercises.
Book: Chapter 1, section 1.2
Run: python lab.py check-start
"""
import sys
import tempfile
import unittest
from pathlib import Path

from views import preview
from workshop import Session, prepare

ROOT = Path(__file__).resolve().parent
BINDING = ROOT / ".binding"


def main(args: list[str]) -> None:
    from training import dispatch
    if dispatch(ROOT, args):
        return
    if args == ["check-start"]:
        print(f"Python {sys.version.split()[0]} | {ROOT}")
        print("Target:", BINDING.read_text() if BINDING.exists() else "not prepared")
    elif args in (["prepare", "search"], ["prepare", "independent"]):
        print(prepare(BINDING, args[1]))
    elif args == ["try", "--finish", "Web:T5"]:
        preview(True)
    elif args and args[0] == "demo":
        section = args[1] if len(args) > 1 else input("Section [1.2/1.3/1.4/1.5]: ").strip() or "1.2"
        if section not in {"1.2", "1.3", "1.4", "1.5"}:
            raise SystemExit("Unknown section")
        if section in {"1.2", "1.3"}:
            preview(section == "1.3")
            return
        with tempfile.TemporaryDirectory() as folder:
            target = prepare(Path(folder) / "binding", "search", Path(folder))
            session = Session(target)
            for command in ("/status", "/diff", "/approve", "/verify", "/approve-tests"):
                print(command, session.run(command), sep="\n")
    elif args and args[0] == "test":
        section = args[1] if len(args) > 1 else input("Section [1.4/1.5/all]: ").strip() or "all"
        names = {"1.4": "test_lab.EntryTests", "1.5": "test_lab.ApprovalTests", "all": "test_lab"}
        if section not in names:
            raise SystemExit("Unknown section")
        suite = unittest.defaultTestLoader.loadTestsFromName(names[section])
        raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
    else:
        raise SystemExit("Choose check-start, demo, try, prepare or test")


if __name__ == "__main__":
    main(sys.argv[1:])
