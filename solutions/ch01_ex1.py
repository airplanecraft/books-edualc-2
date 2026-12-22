"""Approve and verify the independent search repair in a fresh practice.
Book: Chapter 1, section 1.5
Run: python solutions/ch01_ex1.py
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
    before = session.path.read_bytes()
    print("R4: open match. R7: done. X2: title does not match.")
    for command in ("/status", "/diff", "/reject", "/propose", "/diff", "/approve", "/verify", "/approve-tests"):
        print(command, session.run(command), sep="\n")
        if command == "/reject":
            assert session.path.read_bytes() == before
