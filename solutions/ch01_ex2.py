"""Confirm that a change invalidates a pending request.
Book: Chapter 1, section 1.5
Run: python solutions/ch01_ex2.py
"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch01" / "end"))
from entry import select_target
from workshop import Session, prepare

with tempfile.TemporaryDirectory() as folder:
    binding = Path(folder) / "binding"
    prepare(binding, "independent", Path(folder))
    session = Session(select_target(binding))
    print(session.run("/diff"))
    source = session.path.read_text() + "# reviewed locally\n"
    session.path.write_text(source)
    print(session.run("/approve"))
    assert session.path.read_text() == source
    print("Local edit preserved")
