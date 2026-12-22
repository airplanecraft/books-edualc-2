"""Run the project memory exercise.
Book: Chapter 4, section 4.1
Run: python solutions/ch04_ex1.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch04/end"))
from lab import MESSAGES
from memory import compact, size

budget = size([MESSAGES[i]["text"] for i in (0, 1, 4)])
print(budget, compact(MESSAGES, budget))
try:
    compact(MESSAGES, budget - 1)
except ValueError as exc:
    print(budget - 1, exc)
