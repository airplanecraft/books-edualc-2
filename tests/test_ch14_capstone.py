"""Check that a warm-up registry cannot start graduation work.
Book: Chapter 14, section 14.1
Run: python -m unittest discover -s tests -p test_ch14_capstone.py
"""
import subprocess
from pathlib import Path
import sys
import unittest


class GraduationTests(unittest.TestCase):
    def test_probe(self):
        lab = Path(__file__).resolve().parents[1] / "ch14/start/lab.py"
        result = subprocess.check_output([sys.executable, lab, "probe", "stale-binding"], text=True)
        self.assertIn("Wrong project registry; no proposal issued", result)

    def test_interruption_snapshot(self):
        import json
        import tempfile
        code = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "workers.json"
            tasks = {role: dict(phase=phase, request=req) for role, phase, req in
                     [("cli", "test", "W3"), ("board", "write", "W2")]}
            path.write_text(json.dumps(dict(tasks=tasks)))
            subprocess.run([sys.executable, code / "solutions/ch14_ex1.py", path], check=True)

    def test_unlock(self):
        import json
        import shutil
        import tempfile
        code = Path(__file__).resolve().parents[1]
        sys.path.insert(0, str(code))
        from factory import view_source
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            project = root / "delivered"
            shutil.copytree(code / "fixture", project)
            for role in ("board", "cli"):
                (project / (role + "_view.py")).write_text(view_source(role, True))
            profile = root / "release/profiles"
            profile.mkdir(parents=True)
            data = {"Archive": [], "Mobile": [["M3", "open", 2, "M2"], ["M2", "open", 1, None]]}
            (profile / "blind.json").write_text(json.dumps(data))
            subprocess.run([sys.executable, code / "solutions/ch14_ex2.py", root], check=True)
