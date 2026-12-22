"""Check the report command from outside its work directory.
Book: Chapter 13, section 13.3
Run: python -m unittest discover -s checks
"""
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "work" / "report.py"


class ReportTests(unittest.TestCase):
    def check_output(self, arguments, expected):
        result = subprocess.run([sys.executable, str(SCRIPT), *arguments],
                                capture_output=True, text=True, timeout=4)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, expected + "\n")

    def test_named_argument(self):
        self.check_output(["T8", "T3"], "T8")

    def test_missing_argument(self):
        self.check_output([], "EMPTY")
