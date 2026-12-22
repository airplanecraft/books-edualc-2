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
    raise NotImplementedError("Implement this section")
# endregion


# region: stamp
def stamp(root, expected):
    raise NotImplementedError("Implement this section")
# endregion


def preview(root, project, target, content, expected):
    path = before_tool(root, project, target)
    return dict(project=project, target=target, content=content, expected=expected,
                root=str(path.parent), version=stamp(root, expected))


# region: write
def write(root, proposal, approved):
    raise NotImplementedError("Implement this section")
# endregion


CHECK = "import pathlib,sys; sys.exit(pathlib.Path('card.txt').read_text() != sys.argv[1])"


# region: after
def after_tool(root, expected, approved, timeout=3):
    raise NotImplementedError("Implement this section")
# endregion


def verify(root, expected, report):
    return report["status"] if report["version"] == stamp(root, expected) else "expired"
