"""Run the worktree sidebar lab offline.
Book: Chapter 10, section 10.3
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
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from factory import bound, init
from sidebar import State, labels, layout, sample


def delayed():
    state = State()
    state.accept(2, {"cli": ("cli", "b", True)}, 2)
    state.accept(1, {"cli": ("cli", "a", False)}, 1)
    assert state.rows["cli"] == ("cli", "b", True)
    print("accepted frame", state.seq, "dirty", state.rows["cli"][2])


def checks():
    import tempfile
    import subprocess
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(["git", "init", "-q", "-b", "main", folder], check=True)
        path = str(Path(folder).resolve())
        assert sample(path)[path][2] is False
        (Path(path) / "note").touch()
        assert sample(path)[path][2] is True
    delayed()
    state = State()
    rows = {"cli": ("cli", "abcd", False)}
    state.accept(1, rows, 1)
    old = state.instances["cli"]
    state.accept(2, None, 2)
    assert state.rows == rows and state.stale and state.success == 1
    state.accept(3, {}, 3)
    state.accept(4, rows, 4)
    assert old != state.instances["cli"]
    assert layout(79, True) == 79 and layout(90, True) == 56
    assert "clean" in next(labels(state))
    print("old instance", old, "new instance", state.instances["cli"])


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["check-start"]:
        print(HERE, sys.version.split()[0])
    elif args == ["init-repo", "--pair"]:
        init(HERE, mode="pair")
    elif args == ["chat"]:
        import curses
        from screen import chat
        curses.wrapper(chat, bound(HERE))
    elif args == ["probe", "delayed"]:
        delayed()
    elif args in (["test", "all"], ["demo", "all"], ["demo"]):
        checks()
    else:
        raise SystemExit("check-start | init-repo --pair | chat | probe delayed | test all | demo")
