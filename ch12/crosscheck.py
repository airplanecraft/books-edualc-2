"""Mutate one aspect at a time and predict which checks fail.
Book: Chapter 12, section 12.3
Run: python crosscheck.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "start"))
from evaluate import check_outputs

# region: cases
ready = ["T8", "T9"]
waiting = ["T10 waits for T9"]
cases = [
    ("control", ready, ready, waiting, []),
    ("both omit", ["T8"], ["T8"], waiting, ["cli", "board-ready"]),
    ("swapped", ready, ready[::-1], waiting, ["board-ready"]),
    ("duplicate", ready + ["T9"], ready, waiting, ["cli"]),
    ("wrong link", ready, ready, ["T10 waits for T8"], ["board-waiting"]),
]
for label, cli, left, right, expected in cases:
    failed = check_outputs(ready, waiting, cli, left, right)
    print(label, failed)
    assert failed == expected
# endregion
