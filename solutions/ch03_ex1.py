"""Inspect one anonymous recovery site, then compare decisions.
Book: Chapter 3, section 3.5
Run: python ch03_ex1.py
"""
import random
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch03/end"))
from lab import prepare, write, status

with tempfile.TemporaryDirectory() as tmp:
    variants = ["original", "written", "diverged"]
    random.shuffle(variants)
    for n, variant in enumerate(variants, 1):
        root = Path(tmp) / str(n)
        prepare(root)
        if variant == "written":
            write(root)
        elif variant == "diverged":
            (root / "card.txt").write_bytes(b"local change")
        print(root)
    number = input("Inspect one directory. Choose 1, 2 or 3: ")
    if number in {"1", "2", "3"}:
        root = Path(tmp) / number
        print(status(root), "recorded writes:", (root / "events.jsonl").read_text().count('"written"'))
