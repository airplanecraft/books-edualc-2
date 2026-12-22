"""Run the offline worktree workshop.
Book: Chapter 9, section 9.1
Run: python lab.py check-start
"""

if __name__ == "__main__":
    import sys as _sys
    from pathlib import Path as _Path
    if _sys.argv[1:2] in (["save-part"], ["import-part"], ["clone-lab"]):
        _here = _Path(__file__).resolve().parent
        _sys.path.insert(0, str(_here.parents[1]))
        from parts import dispatch as _parts
        _parts(_here, _sys.argv[1:])
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from factory import init, bound
from trees import target


def run(root, *args, check=True):
    return subprocess.run(args, cwd=root, check=check).returncode


def verify():
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp).resolve()
        for name in ("cli", "board"):
            path = base / name / f"{name}_view.py"
            path.parent.mkdir()
            path.touch()
            assert target(base / "main", name, path.name) == path
        for name, filename in [("cli", "board_view.py"), ("../board", "board_view.py"),
                               ("cli", "../board/board_view.py")]:
            try:
                target(base / "main", name, filename)
            except ValueError:
                continue
            raise AssertionError("Misrouted edit accepted")
    print("PASS assigned paths and rejected edits")


def workshop(args):
    if args == ["check-start"]:
        run(HERE, "git", "--version")
        print(HERE)
    elif args[:1] == ["preflight"]:
        chapter = args[1] if len(args) > 1 else input("Choose chapter [9]: ").strip() or "9"
        if chapter not in ("9", "09"):
            raise SystemExit("Choose chapter 9 in this lab")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "card.txt"
            path.write_text("waiting")
            if input("W1 proposes writing ready. Type /approve W1: ").strip() != "/approve W1":
                raise SystemExit("Review section 1.5: approve the write separately")
            path.write_text("ready")
            if input("T1 proposes testing the file. Enter its approval: ").strip() != "/approve T1":
                raise SystemExit("Review section 1.5: testing needs its own approval")
            assert path.read_text() == "ready"
            print("PASS separate write and test approvals")
    elif args == ["test", "all"]:
        verify()
    elif args and args[0] == "init-repo":
        init(HERE, "pair" if "--pair" in args else "main")
    elif args == ["where"]:
        print(bound(HERE))
    elif args in (["preview"], ["probe", "coverage"]):
        with tempfile.TemporaryDirectory() as tmp:
            root = init(Path(tmp), "completed")
            if args == ["preview"]:
                run(root.parent / "cli", sys.executable, "main.py", "ready", "Web")
                run(root.parent / "board", sys.executable, "main.py", "board", "Web")
                return
            board = root.parent / "board"
            view = board / "board_view.py"
            view.write_text('from core import ready\nTITLE = "Board"\n'
                            'def view(project):\n    return ready(project), []\n')
            run(board, sys.executable, "check.py", "board", "--wiring")
            assert run(board, sys.executable, "check.py", "board", check=False) != 0
            print("Coverage gap reproduced")
    elif args[:1] == ["demo"]:
        with tempfile.TemporaryDirectory() as tmp:
            root = init(Path(tmp), "pair")
            run(root, "git", "worktree", "list", "--porcelain")
    else:
        raise SystemExit("Use check-start, init-repo [--pair], where, preview, probe coverage, demo or test all")


if __name__ == "__main__":
    workshop(sys.argv[1:])
