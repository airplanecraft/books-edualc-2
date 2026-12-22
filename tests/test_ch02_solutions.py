"""Check both configuration exercises.
Book: Chapter 2, section 2.3
Run: python tests/test_ch02_solutions.py
"""
from pathlib import Path
import subprocess
import sys


def test_solutions():
    root = Path(__file__).resolve().parents[1]
    for path, expected in (("solutions/ch02_ex1.py", "API"), ("solutions/ch02_ex2.py", "effective=read")):
        output = subprocess.check_output([sys.executable, path], cwd=root, text=True)
        assert expected in output


if __name__ == "__main__":
    test_solutions()
