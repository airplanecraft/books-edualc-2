"""Expire a report after a rules-only revision.
Book: Chapter 6, section 6.4
Run: python solutions/ch06_ex2.py
"""
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch06/end"))
import hooks
from lab import CONFIG, initialize

with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    initialize(root)
    report = hooks.after_tool(root, "waiting", True)
    (root / "project.toml").write_text(CONFIG.replace("1", "2"))
    current = hooks.stamp(root, "waiting")
    for name, old in report["version"]["files"].items():
        print(name, "unchanged" if old == current["files"][name] else "changed")
    print(report["status"], hooks.verify(root, "waiting", report))
