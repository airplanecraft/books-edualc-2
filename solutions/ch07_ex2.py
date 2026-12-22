"""Reject a well-formed reply for the wrong project.
Book: Chapter 7, section 7.5
Run: python ../../solutions/ch07_ex2.py (from ch07/start)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from client import validate

try:
    validate(dict(project="Web", version="v1", found=True, conditions=[]), "API")
except ValueError as error:
    print(error)
else:
    raise AssertionError("Wrong project accepted")
