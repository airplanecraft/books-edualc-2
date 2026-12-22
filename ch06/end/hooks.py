"""Offline hooks for a single-writer project.
Book: Chapter 6, section 6.2
Run: python lab.py test all
"""
import hashlib
from pathlib import Path
import subprocess
import sys
import tomllib


def digest(data):
    return hashlib.sha256(data).hexdigest()


# region: before
def before_tool(root, project, target):
    root = Path(root).resolve()
    config = tomllib.loads((root / "project.toml").read_text())
    path = root / target
    if not project or project != config["project"] or target != "card.txt":
        raise ValueError("wrong project or target")
    if path.resolve() != path or config["checker"] != "card":
        raise ValueError("unexpected path or checker")
    return path
# endregion


# region: stamp
def stamp(root, expected):
    return {"files": {name: digest((root / name).read_bytes())
                      for name in ("card.txt", "project.toml")},
            "input": expected, "checker": "card-v1"}
# endregion


def preview(root, project, target, content, expected):
    path = before_tool(root, project, target)
    return dict(project=project, target=target, content=content, expected=expected,
                root=str(path.parent), version=stamp(root, expected))


# region: write
def write(root, proposal, approved):
    path = before_tool(root, proposal["project"], proposal["target"])
    if not approved:
        return "declined"
    same_root = str(path.parent) == proposal["root"]
    current = stamp(root, proposal["expected"])
    if not same_root or current != proposal["version"]:
        raise ValueError("preview expired")
    path.write_text(proposal["content"], encoding="utf-8")
    return "written"
# endregion


CHECK = "import pathlib,sys; sys.exit(pathlib.Path('card.txt').read_text() != sys.argv[1])"


# region: after
def after_tool(root, expected, approved, timeout=3):
    version = stamp(root, expected)
    if not approved:
        return dict(status="untested", version=version)
    try:
        run = subprocess.run([sys.executable, "-c", CHECK, expected],
                             cwd=root, timeout=timeout)
        status = "passed" if run.returncode == 0 else "failed"
    except subprocess.TimeoutExpired:
        status = "timeout"
    return dict(status=status, version=version)
# endregion


def verify(root, expected, report):
    return report["status"] if report["version"] == stamp(root, expected) else "expired"
