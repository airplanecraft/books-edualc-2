"""Run the sidebar reference checks in an isolated process.
Book: Chapter 10, section 10.3
Run: python -m unittest discover -s tests
"""
import subprocess
import sys
import unittest
from pathlib import Path


class WorktreeSidebar(unittest.TestCase):
    def test_observations(self):
        lab = Path(__file__).resolve().parents[1] / "ch10/end/lab.py"
        subprocess.run([sys.executable, lab, "test", "all"], check=True)

    def test_solutions(self):
        code = Path(__file__).resolve().parents[1]
        for script, expected in [("solutions/ch10_ex1.py", "96 62"),
                                 ("solutions/ch10_ex2.py", "True 14:00")]:
            output = subprocess.check_output([sys.executable, script], cwd=code, text=True)
            self.assertIn(expected, output)
