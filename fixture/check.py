"""Keep wiring checks distinct from assertions about returned rows.
Book: Chapter 9, section 9.4
Run: python check.py cli
"""
import json
from pathlib import Path
import sys
import cli_view
import board_view
from core import ready, waiting

name = sys.argv[1]
module = {"cli": cli_view, "board": board_view}[name]
if "--wiring" in sys.argv:
    assert module.TITLE != "Draft", "Connect the title"
    print("PASS wiring", name)
else:
    for project in json.loads(Path("tasks.json").read_text(encoding="utf-8")):
        expected = ready(project) if name == "cli" else (ready(project), waiting(project))
        actual = module.view(project)
        assert actual == expected, (project, expected, actual)
    print("PASS content", name)
