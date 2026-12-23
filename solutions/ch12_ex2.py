"""Demonstrate an independent acceptance case.
Book: Chapter 12, section 12.5
Run: python ch12_ex2.py
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch12/end"))
from evaluate import check_outputs, record_decision

for request, approved in [("A", False), ("B", True)]:
    print(record_decision("local", request, approved))
