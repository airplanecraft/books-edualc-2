"""Choose a verified build and export the committed TaskFlow sources.
Book: Chapter 13, section 13.4
Run: python lab.py select-build --mine
"""
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from assembly import BASE, HOME, assemble, build_wheel, current, load, store
from install import install, installed, inspect, sha
from factory import git, bound
from accept import accept
from receiver import check


def select(here, mode):
    if mode == "reference":
        work = assemble(mode)
        build_wheel(mode)
        install(work)
        accept(mode)
    selected = HOME / "accepted" / current(mode).name
    if not (selected / "receipt.json").exists():
        raise SystemExit("Run acceptance first")
    for name, expected in load(selected / "receipt.json").items():
        if sha(selected / name) != expected:
            raise SystemExit("Accepted file changed: " + name)
    info, wheel = inspect(selected)
    report = load(selected / "report.json")
    if info["mode"] != mode or report["id"] != info["id"] or report["sha256"] != sha(wheel):
        raise SystemExit("Acceptance mismatch")
    dest = Path(tempfile.mkdtemp(prefix="handoff-")).resolve()
    release = dest / "release"
    shutil.copytree(selected, release)
    shutil.copyfile(BASE / "kit/receiver.py", dest / "lab.py")
    shutil.copyfile(BASE / "kit/install.py", release / "install.py")
    profiles = release / "profiles"
    profiles.mkdir()
    store(profiles / "alternate.json", {"Web": [["T5","done",1,None],["T8","open",2,"T5"]],
                                        "API": [["T8","open",1,None]], "Docs":[]})
    store(profiles / "blind.json", {"Mobile":[["M3","open",2,"M2"],["M2","open",1,None]],
          "Ops":[["O2","open",1,None],["O1","open",1,None],["O3","open",2,"O2"]],"Archive":[]})
    (here / ".handoff").write_text(str(dest))
    print("Handoff", mode, dest)


def dispatch(here, args):
    if args == ["acceptance", "--mine"]:
        return accept("mine")
    if args in (["select-build", "--mine"], ["select-build", "--reference"]):
        return select(here, args[1][2:])
    main = bound(here)
    dest = Path((here / ".handoff").read_text())
    release = dest / "release"
    info, wheel = inspect(release)
    folder = current(info["mode"])
    if folder.name != info["id"] or inspect(folder)[0] != info:
        raise SystemExit("Wrong selected build")
    python = installed(folder)
    if args == ["work"]:
        return subprocess.run([python, "-I", "-m", "edualc", "/work", main], check=True)
    if args != ["export"]:
        raise SystemExit("Use work or export")
    if git(main, "status", "--porcelain"):
        raise SystemExit("Commit changes first")
    check(main, python)
    if here.parent.name == "ch14":
        tasks = load(main.parent / "workers.json")["tasks"]
        if any(tasks[role]["phase"] != "done" for role in ("cli", "board")):
            raise SystemExit("Finish both task checks")
    out = dest / "delivered"
    out.mkdir()
    for name in ("tasks.json", "core.py", "main.py", "cli_view.py", "board_view.py", "check.py"):
        source = main / name
        if source.is_symlink():
            raise SystemExit("Unexpected link")
        shutil.copyfile(source, out / name)
    files = {str(p.relative_to(dest)): sha(p) for p in dest.rglob("*") if p.is_file()}
    store(dest / "delivery.json", dict(id=info["id"], mode=info["mode"], wheel=sha(wheel),
                                      commit=git(main, "rev-parse", "HEAD"), files=files))
    print(info["mode"], dest)
