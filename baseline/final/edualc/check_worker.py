"""Run reviewed checks and atomically publish this run's observations.
Book: Chapter 9, section 9.3
Run: python lab.py test
"""
import json
import os
from pathlib import Path
import sys
import unittest


class Observations(unittest.TextTestResult):
    def __init__(self, *args):
        super().__init__(*args)
        self.passed = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.append(test.id())


def main():
    destination, run_id, version = sys.argv[1:]
    sys.path.insert(0, os.getcwd())
    suite = unittest.defaultTestLoader.discover("checks")
    result = unittest.TextTestRunner(resultclass=Observations).run(suite)
    failed = [test.id() for test, _ in result.failures + result.errors]
    data = dict(run_id=run_id, version=version, count=result.testsRun,
                passed=result.passed, failed=failed, clean=result.wasSuccessful())
    partial = Path(destination).with_suffix(".partial")
    partial.write_text(json.dumps(data), encoding="utf-8")
    partial.replace(destination)
    return int(not result.wasSuccessful())


if __name__ == "__main__":
    sys.exit(main())
