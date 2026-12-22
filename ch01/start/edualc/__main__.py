"""Start the interactive script session.
Book: Chapter 1, section 1.4
Run: python -m edualc --learn
"""
import sys
from pathlib import Path

from entry import select_target
from workshop import Session

if sys.argv[1:] != ["--learn"]:
    raise SystemExit("Use python -m edualc --learn")
try:
    target = select_target(Path(__file__).resolve().parents[1] / ".binding")
except (OSError, ValueError, NotImplementedError) as error:
    raise SystemExit(f"{error}. Complete entry.py and run python lab.py prepare search.")
session = Session(target)
print(session.run("/status"))
while True:
    try:
        command = input("edualc> ").strip()
    except EOFError:
        break
    if command == "/exit":
        break
    print(session.run(command))
