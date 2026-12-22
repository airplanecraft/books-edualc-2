"""Check the recovery exercise answers.
Book: Chapter 3, section 3.5
Run: python -m unittest discover -s tests
"""
import subprocess
import sys
import unittest
from pathlib import Path


class RecoverySolutions(unittest.TestCase):
    def test_sites(self):
        code = Path(__file__).resolve().parents[1]
        result = subprocess.run([sys.executable, "solutions/ch03_ex1.py"], cwd=code,
                                input="1\n", text=True, capture_output=True, check=True)
        self.assertIn("recorded writes:", result.stdout)

    def test_checkpoint(self):
        code = Path(__file__).resolve().parents[1]
        result = subprocess.check_output([sys.executable, "solutions/ch03_ex2.py"], cwd=code, text=True)
        self.assertEqual(result.strip(), "no pending request")
