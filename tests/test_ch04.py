"""Check both worked memory exercises.
Book: Chapter 4, section 4.5
Run: python tests/test_ch04.py
"""
from pathlib import Path
import subprocess
import sys


def test_memory_exercises():
    root = Path(__file__).resolve().parents[1]
    for script, marker in [("solutions/ch04_ex1.py", "57 Pause"),
                           ("solutions/ch04_ex2.py", "bytes: 58")]:
        result = subprocess.check_output([sys.executable, script], cwd=root, text=True)
        assert marker in result


if __name__ == "__main__":
    test_memory_exercises()
