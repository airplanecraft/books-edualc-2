"""Inspect sidebar behavior offline.
Book: Chapter 10, section 10.2
Run: python solutions/ch10_ex2.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch10/end"))
from sidebar import State

state = State()
state.accept(1, {"cli": ("cli", "a", False)}, "14:00")
state.accept(2, None, "14:01")
print(state.stale, state.success, state.history)
