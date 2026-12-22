"""Inspect sidebar behavior offline.
Book: Chapter 10, section 10.1
Run: python solutions/ch10_ex1.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch10/end"))
from sidebar import layout

for width in (72, 96):
    print(width, layout(width, True))
