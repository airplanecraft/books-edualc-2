"""Locate the source used by the fixed TaskFlow example.
Book: Chapter 6, section 6.3
Run: python lab.py demo
"""
import ast
from pathlib import Path

FILES = ("legacy/search.py", "main.py", "notes.txt", "search.py")


def read(root, name):
    if name not in FILES or root.is_symlink():
        raise ValueError("outside the exercise")
    path = root
    for component in Path(name).parts:
        path = path / component
        if path.is_symlink():
            raise ValueError("linked path")
    if not path.is_file():
        raise ValueError("expected an ordinary file")
    return path.read_text(encoding="utf8")


def hits(root, term):
    return [(name, number) for name in FILES
            for number, line in enumerate(read(root, name).splitlines(), 1)
            if term in line]


def locate(root, limit=8):
    found = hits(root, "lower")
    print("search | lower")
    for name, number in found[:limit]:
        print(f"hit | {name}:{number}")
    print("hidden |", len(found[limit:]))
    tree = ast.parse(read(root, "main.py"))
    imports = [node for node in tree.body if isinstance(node, ast.ImportFrom)
               and node.level == 1 and node.module is None]
    for node in imports:
        for alias in node.names:
            target = alias.name + ".py"
            if any(name == target for name, _ in found):
                print(f"select | main.py:{node.lineno} -> {target}")
                lines = read(root, target).splitlines()
                for name, number in found:
                    if name == target:
                        print(f"read | {name}:{number} | {lines[number-1].strip()}")
                print("answer |", target)
                return
    print("answer | no supported import matches")
