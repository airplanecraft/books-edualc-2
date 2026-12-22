"""Validate a view edit inside its assigned worktree.
Book: Chapter 9, section 9.4
Run: python lab.py test all
"""
from pathlib import Path


# region: target
def target(main, branch, filename):
    allowed = {"cli": "cli_view.py", "board": "board_view.py"}
    if branch not in allowed or filename != allowed[branch]:
        raise ValueError("Wrong branch or file")
    root = Path(main).resolve().parent / branch
    path = root / filename
    if root.resolve() != root or path.resolve() != path or not path.is_file():
        raise ValueError("Expected a regular view file in its assigned tree")
    return path
# endregion
