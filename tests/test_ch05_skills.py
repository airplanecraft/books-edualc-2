"""Exercise the offline skill workshop from its companion repository.
Book: Chapter 5, section 5.4
Run: python -m unittest discover -s tests
"""
from pathlib import Path
import subprocess
import sys
import unittest


class SkillWorkshop(unittest.TestCase):
    def test_all(self):
        lab = Path(__file__).resolve().parents[1] / "ch05/end/lab.py"
        subprocess.run([sys.executable, lab, "test", "all"], check=True)

    def test_sort(self):
        code = Path(__file__).resolve().parents[1]
        output = subprocess.check_output([sys.executable, "solutions/ch05_ex1.py"], cwd=code, text=True)
        self.assertEqual(output.splitlines(), ["1 T2", "1 T9", "2 T1"])

    def test_sources(self):
        code = Path(__file__).resolve().parents[1]
        output = subprocess.check_output([sys.executable, "solutions/ch05_ex2.py"], cwd=code, text=True)
        self.assertIn("project:isolation Stop for an empty project.", output)
