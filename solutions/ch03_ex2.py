"""Replay the two records after the checkpoint.
Book: Chapter 3, section 3.5
Run: python ch03_ex2.py
"""
from pathlib import Path
import subprocess
import sys
subprocess.run([sys.executable, Path(__file__).resolve().parents[1] / "ch03/end/lab.py", "demo", "3.5"], check=True)
