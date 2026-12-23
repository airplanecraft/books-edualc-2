"""Check chapter packaging exercises against disposable files.
Book: Chapter 13, section 13.2
Run: python -m unittest discover -s tests -p test_ch13_package.py
"""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CODE = Path(__file__).resolve().parents[1]


class PackagingChecks(unittest.TestCase):
    def test_changed_and_missing_files(self):
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            package = root / "edualc"
            package.mkdir()
            module = package / "entry.py"
            module.write_bytes(b"pass")
            manifest = {"installed": {"entry.py": sha256(b"pass").hexdigest()}}
            (root / "manifest.json").write_text(json.dumps(manifest))
            command = [sys.executable, CODE / "solutions/ch13_ex1.py", root]
            self.assertEqual(subprocess.run(command).returncode, 0)
            module.write_bytes(b"pass\n")
            self.assertEqual(subprocess.run(command).returncode, 1)
            module.unlink()
            self.assertEqual(subprocess.run(command).returncode, 1)

    def test_recipient_import(self):
        import venv
        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            venv.create(root)
            python = root / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
            script = "import sysconfig; print(sysconfig.get_path('purelib'))"
            library = Path(subprocess.check_output([python, "-c", script], text=True).strip())
            (library / "edualc.py").write_text("VALUE = 13\n")
            out = subprocess.check_output([sys.executable, CODE / "solutions/ch13_ex2.py", python],
                                          text=True)
            self.assertIn(str(library / "edualc.py"), out)
