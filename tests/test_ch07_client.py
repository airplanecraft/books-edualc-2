"""Run the packaged offline checks from the completed chapter.
Book: Chapter 7, section 7.4
Run: python -m unittest discover -s tests -p test_ch07_client.py
"""
import subprocess
import sys
import unittest
from pathlib import Path


class ChapterSeven(unittest.TestCase):
    def test_offline(self):
        folder = Path(__file__).resolve().parents[1] / "ch07/end"
        subprocess.run([sys.executable, "lab.py", "test", "all"], cwd=folder, check=True)

    def test_wrong_project(self):
        code = Path(__file__).resolve().parents[1]
        result = subprocess.check_output(
            [sys.executable, code / "solutions/ch07_ex2.py"], cwd=code / "ch07/end",
            text=True)
        self.assertEqual(result.strip(), "project mismatch")

    def test_new_project(self):
        import importlib.util
        import shutil
        import tempfile
        if not importlib.util.find_spec("mcp"):
            self.skipTest("Requires chapter MCP environment")
        code = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root) / "end"
            shutil.copytree(code / "ch07/end", folder)
            server = folder / "server.py"
            server.write_text(server.read_text().replace(
                '"Docs": []', '"Docs": [], "Mobile": ["Review mockups"]'))
            result = subprocess.check_output(
                [sys.executable, code / "solutions/ch07_ex1.py"], cwd=folder, text=True)
            self.assertIn("Review mockups", result)
