"""Inspect the two commits in an independent completed example.
Book: Chapter 9, section 9.4
Run: python solutions/ch09_ex1.py
"""
from pathlib import Path
import sys
import tempfile
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from factory import init

with tempfile.TemporaryDirectory() as temp:
    main = init(Path(temp), "completed")
    for branch in ("main", "cli", "board"):
        subprocess.run(["git", "show", "--oneline", "--stat", branch], cwd=main, check=True)
