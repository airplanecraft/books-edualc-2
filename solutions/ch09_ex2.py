"""Compare a clean and dirty practice worktree.
Book: Chapter 9, section 9.5
Run: python solutions/ch09_ex2.py
"""
from pathlib import Path
import sys
import tempfile
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from factory import init

with tempfile.TemporaryDirectory() as temp:
    main = init(Path(temp), "pair")
    (main.parent / "board" / "notes.txt").write_text("Keep this draft.")
    for branch in ("cli", "board"):
        status = subprocess.check_output(["git", "status", "--short"], cwd=main.parent / branch)
        print(branch, status.decode().strip() or "clean")
