"""Verify the completed chapter and the unfinished reader entry.
Book: Chapter 12, section 12.3
Run: python tests/test_ch12_evaluate.py
"""
from pathlib import Path
import subprocess
import sys


def test_chapter():
    root = Path(__file__).resolve().parents[1] / "ch12"
    for solution in ("solutions/ch12_ex1.py", "solutions/ch12_ex2.py"):
        subprocess.run([sys.executable, solution], cwd=root.parent, check=True)
    for side in ("start", "end"):
        result = subprocess.run([sys.executable, "lab.py", "test", "all"], cwd=root / side)
        assert (result.returncode == 0) == (side == "end")
    subprocess.run([sys.executable, "lab.py", "demo"], cwd=root / "end", check=True)


if __name__ == "__main__":
    test_chapter()
