"""Inspect the chapter starting point or export a local installation record.
Book: Chapter 13, section 13.2
Run: python lab.py check-start
"""
import argparse
import json
import unittest
from pathlib import Path

from install_record import inspect


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["check-start", "export-install", "test", "digest"])
    args = parser.parse_args()
    if args.action == "digest":
        import hashlib
        wheel = Path("../../releases/edualc-1.0.0-py3-none-any.whl")
        print(hashlib.sha256(wheel.read_bytes()).hexdigest())
        return
    if args.action == "export-install":
        record = inspect(input("Install interpreter path: ").strip(),
                         input("Installed wheel path: ").strip())
        target = Path("install-record.json").absolute()
        target.write_text(json.dumps(record, indent=2), encoding="utf-8")
        print(target)
        print(record["command"])
    elif args.action == "test":
        suite = unittest.defaultTestLoader.loadTestsFromName("test_install")
        if not unittest.TextTestRunner().run(suite).wasSuccessful():
            raise SystemExit(1)
    else:
        required = ["pyproject.toml", "demo/exercise.txt", "demo/checks/test_report.py",
                    "edualc/__main__.py", "build-requirements.txt"]
        for name in required:
            if not Path(name).is_file():
                parser.error(f"Missing {name}. Run from the chapter root.")
        Path("demo/work").mkdir(exist_ok=True)
        print("Report exercise ready.")


if __name__ == "__main__":
    main()
