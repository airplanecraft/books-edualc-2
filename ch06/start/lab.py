"""Inspect and test a fixed local card checker.
Book: Chapter 6, section 6.1
Run: python lab.py demo all
"""

from pathlib import Path
import subprocess
import sys
import tempfile

import hooks as h

HERE = Path(__file__).resolve().parent
CONFIG = 'project = "desk"\nchecker = "card"\nrule = 1\n'


def initialize(root):
    (root / "project.toml").write_text(CONFIG)
    (root / "card.txt").write_text("waiting")


def exercise(root, section):
    initialize(root)
    card = root / "card.txt"
    def propose(project="desk"):
        return h.preview(root, project, "card.txt", "ready", "ready")

    if section in ("6.1", "6.2"):
        for project in ([""] if section == "6.1" else ["other"]):
            try:
                propose(project)
            except ValueError as err:
                print("before_tool:", err, "| card:", card.read_text())
            else:
                raise AssertionError("invalid project accepted")
        assert card.read_text() == "waiting"
    p = propose()
    if section == "6.2":
        other = root / "second"
        other.mkdir()
        initialize(other)
        try:
            h.write(other, p, True)
        except ValueError:
            print("wrong root rejected:", (other / "card.txt").read_text())
        else:
            raise AssertionError("second root accepted")
        card.write_text("edited")
        try:
            h.write(root, p, True)
        except ValueError as err:
            print("approval:", err)
        else:
            raise AssertionError("stale preview accepted")
        p = propose()
    print("preview: card.txt -> ready | test:", sys.executable, "-c", h.CHECK, "ready")
    assert h.write(root, p, False) == "declined"
    assert card.read_text() != "ready"
    assert h.write(root, p, True) == "written"
    assert card.read_text() == "ready"
    print("/trace: written")
    if section in ("6.3", "6.4"):
        for expected, permission, limit, wanted in [
            ("ready", False, 3, "untested"), ("wrong", True, 3, "failed"),
            ("ready", True, 3, "passed")]:
            print("test request:", sys.executable, "-c", h.CHECK, expected)
            report = h.after_tool(root, expected, permission, limit)
            assert h.verify(root, expected, report) == wanted
            print("/trace:", wanted)
    if section == "6.4":
        assert h.after_tool(root, "ready", True, 0)["status"] == "timeout"
        print("/trace: timeout")
        (root / "project.toml").write_text(CONFIG.replace("1", "2"))
        assert h.verify(root, "ready", report) == "expired"
        print("/verify: expired")


def main(args):
    if args == ["check-start"]:
        print(HERE, sys.version.split()[0], "edit hooks.py")
        return
    if args and args[0] in ("save-part", "import-part", "clone-lab"):
        sys.path.insert(0, str(HERE.parents[1]))
        from parts import dispatch
        dispatch(HERE, args)
    if args[:1] == ["demo"] and HERE.name == "start":
        subprocess.run([sys.executable, HERE.parent / "end/lab.py", *args], check=True)
        return
    if args[:1] == ["probe"]:
        args = ["test", {"wrong-root": "6.2", "timeout": "6.4"}[args[1]]]
    if len(args) != 2 or args[0] not in ("demo", "test"):
        raise SystemExit("Use demo/test SECTION, probe wrong-root/timeout, or check-start")
    sections = ["6.1", "6.2", "6.3", "6.4"]
    if args[1] != "all" and args[1] not in sections:
        raise SystemExit("Unknown section")
    for section in sections if args[1] == "all" else [args[1]]:
        with tempfile.TemporaryDirectory() as temp:
            exercise(Path(temp), section)


if __name__ == "__main__":
    main(sys.argv[1:])
