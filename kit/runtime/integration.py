"""Check the real application entry points with independently specified expected rows.
Book: Chapter 13, section 13.3
Run: python -I -m edualc /evaluate PATH
"""
import re
from pathlib import Path
import subprocess
import sys
from .evaluate import check_outputs


def assess(root):
    expected = {"Web": (["T5"], ["T8 waits for T5"]), "API": (["T8", "T9"], []), "Docs": ([], [])}
    failures = {}
    for project, (left, right) in expected.items():
        def execute(mode):
            return subprocess.check_output([sys.executable, "-B", "main.py", mode, project],
                                           text=True, cwd=root).strip()
        cli = execute("ready").splitlines()
        page = Path(execute("board")).read_text(encoding="utf-8")
        board = [re.findall(r"<li>(.*?)</li>", part) for part in re.findall(r"<ul>(.*?)</ul>", page)]
        wrong = check_outputs(left, right, [] if cli == ["EMPTY"] else cli, *board)
        if wrong:
            failures[project] = wrong
    return failures
