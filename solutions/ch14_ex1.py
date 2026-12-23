"""Inspect the two interrupted phases before resuming.
Book: Chapter 14, section 14.3
Run: python solutions/ch14_ex1.py PATH_TO_workers.json
"""
import json
from pathlib import Path
import sys

if __name__ == "__main__":
    tasks = json.loads(Path(sys.argv[1]).read_text())["tasks"]
    for role, task in tasks.items():
        print(role, task["phase"], task["request"])
    assert sorted(task["phase"] for task in tasks.values()) == ["test", "write"]
