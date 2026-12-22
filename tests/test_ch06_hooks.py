"""Check both independent hook exercises.
Book: Chapter 6, section 6.4
Run: python -m unittest discover -s tests
"""
from pathlib import Path
import subprocess
import sys
import unittest


class HookSolutions(unittest.TestCase):
    def test_exercises(self):
        code = Path(__file__).resolve().parents[1]
        for script, evidence in [("solutions/ch06_ex1.py", "wrong failed\nready passed"), ("solutions/ch06_ex2.py", "passed expired")]:
            result = subprocess.check_output([sys.executable, script],
                                             cwd=code, text=True)
            self.assertIn(evidence, result)
