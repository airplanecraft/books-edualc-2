"""Create an interrupted pair for recovery practice.
Book: Chapter 11, section 11.7
Run: python ch11_ex2.py
"""
from pathlib import Path
import subprocess
import sys
lab = Path(__file__).resolve().parents[1] / "ch11/end/lab.py"
subprocess.run([sys.executable, str(lab), "sample", "pair", "--first", "board"], check=True)
