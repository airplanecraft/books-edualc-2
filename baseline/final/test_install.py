"""Check the chapter entry point and record rejection.
Book: Chapter 13, section 13.2
Run: python -m unittest test_install
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from install_record import validate


class InstallTests(unittest.TestCase):
    def test_version(self):
        result = subprocess.run([sys.executable, "-m", "edualc", "--version"],
                                capture_output=True, text=True, check=True)
        self.assertEqual(result.stdout.strip(), "edualc 1.0.0")

    def test_incomplete_record(self):
        with tempfile.TemporaryDirectory() as root:
            record = Path(root) / "record.json"
            record.write_text("{}")
            with self.assertRaises(ValueError):
                validate(record)
