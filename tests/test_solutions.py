"""Test the exercise solutions without API access.
Book: Chapter 1, section 1.5
Run: python tests/test_solutions.py
"""
from pathlib import Path
import subprocess
import sys


def output(script: str) -> str:
    root = Path(__file__).resolve().parents[1]
    return subprocess.check_output([sys.executable, script], cwd=root, text=True)


def test_ch01_solutions() -> None:
    first = output("solutions/ch01_ex1.py")
    assert "/reject" in first and "PASS R4" in first
    second = output("solutions/ch01_ex2.py")
    assert "Expired write request" in second and "Local edit preserved" in second
    print("PASS: both chapter exercises")


if __name__ == "__main__":
    test_ch01_solutions()
