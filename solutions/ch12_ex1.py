"""Demonstrate an independent acceptance case.
Book: Chapter 12, section 12.3
Run: python ch12_ex1.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch12/end"))
from evaluate import check_outputs, record_decision

print(check_outputs(["T8", "T9"], [], ["T8"], ["T8"], []))
