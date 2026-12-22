"""Select a project skill when the user copy lacks an empty-project check.
Book: Chapter 5, section 5.4
Run: python ch05_ex2.py
"""
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch05/end"))
from skills import discover, load

with tempfile.TemporaryDirectory() as temp:
    roots = {key: Path(temp) / key for key in ("user", "project")}
    for key, root in roots.items():
        folder = root / "isolation"
        folder.mkdir(parents=True)
        body = "Check both projects." if key == "user" else "Stop for an empty project."
        (folder / "SKILL.md").write_text("Purpose: Check isolation.\n" + body)
    index = discover(roots)
    for name in ("user:isolation", "project:isolation"):
        print(*load(index, name))
