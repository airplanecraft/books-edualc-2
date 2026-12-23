"""Reinstall an accepted wheel and compare the two views on fresh data.
Book: Chapter 13, section 13.6
Run: python lab.py verify-release
"""
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
RELEASE = ROOT / "release"
sys.path.insert(0, str(RELEASE))
from install import inspect, install, installed, sha


def rows(data):
    ordered = sorted(data, key=lambda row: row[2])
    done = {row[0] for row in ordered if row[1] == "done"}
    ready, waiting = [], []
    for name, status, _, parent in ordered:
        if status == "open":
            if parent is None or parent in done:
                ready.append(name)
            else:
                waiting.append(name + " waits for " + parent)
    return ready, waiting


def check(project, python):
    for name, tasks in json.loads((project / "tasks.json").read_text()).items():
        left, right = rows(tasks)
        def output(mode):
            cmd = [python, "-B", "main.py", mode, name]
            return subprocess.check_output(cmd, cwd=project, text=True).strip()
        actual = output("ready").splitlines()
        page = Path(output("board"))
        columns = re.findall(r"<ul>(.*?)</ul>", page.read_text(encoding="utf-8"), re.S)
        visible = [[html.unescape(t) for t in re.findall(r"<li>(.*?)</li>", c)] for c in columns]
        if actual != (left or ["EMPTY"]) or visible != [left, right]:
            raise SystemExit(f"Mismatch: {name} {actual} {visible}, expected {left} {right}")
        print("PASS", name, left, right, page)


def verify():
    info, wheel = inspect(RELEASE)
    receipt = json.loads((ROOT / "delivery.json").read_text())
    if receipt["id"] != info["id"] or receipt["wheel"] != sha(wheel):
        raise SystemExit("Build mismatch")
    for name, value in receipt["files"].items():
        if sha(ROOT / name) != value:
            raise SystemExit("Changed file: " + name)
    print(info["mode"], info["id"], sha(wheel))


def main(args):
    verify()
    if args == ["verify-release"]:
        return
    if args == ["install"]:
        install(RELEASE)
        return
    if args[:3] != ["handoff-check", "--target", "delivered"]:
        raise SystemExit("Use handoff-check --target delivered")
    python = installed(RELEASE)
    subprocess.run([python, "-I", "-m", "edualc", "/check"], check=True)
    with tempfile.TemporaryDirectory() as scratch:
        dest = Path(scratch) / "copy"
        shutil.copytree(ROOT / "delivered", dest)
        if args[3:]:
            if args[3:] not in (["--profile", "alternate"], ["--profile", "blind"]):
                raise SystemExit("Invalid profile")
            shutil.copyfile(RELEASE / "profiles" / (args[-1] + ".json"), dest / "tasks.json")
        check(dest, python)


if __name__ == "__main__":
    main(sys.argv[1:])
