"""Verify routing and distinguish incomplete and completed implementations.
Book: Chapter 9, section 9.4
Run: python -m unittest discover -s tests -p test_ch09_trees.py
"""
from pathlib import Path
import subprocess
import sys
import unittest


class WorktreeRouting(unittest.TestCase):
    def test_chapter_entry_points(self):
        chapter = Path(__file__).resolve().parents[1] / "ch09"
        for edition, succeeds in [("start", False), ("end", True)]:
            result = subprocess.run([sys.executable, "lab.py", "test", "all"],
                                    cwd=chapter / edition, capture_output=True)
            self.assertEqual(result.returncode == 0, succeeds, result.stderr)

    def test_solutions(self):
        code = Path(__file__).resolve().parents[1]
        for path, marker in [("solutions/ch09_ex1.py", "Implement board"),
                             ("solutions/ch09_ex2.py", "notes.txt")]:
            text = subprocess.check_output([sys.executable, path], cwd=code, text=True)
            self.assertIn(marker, text)
