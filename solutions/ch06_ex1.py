"""Repair an empty project and a failing expectation.
Book: Chapter 6, section 6.3
Run: python solutions/ch06_ex1.py
"""
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch06/end"))
import hooks
from lab import initialize

with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    initialize(root)
    for project in ("", "desk"):
        try:
            proposal = hooks.preview(root, project, "card.txt", "ready", "ready")
        except ValueError as error:
            print(error, (root / "card.txt").read_text())
            continue
        print(hooks.write(root, proposal, True))
    for expected in ("wrong", "ready"):
        print(expected, hooks.after_tool(root, expected, True)["status"])
