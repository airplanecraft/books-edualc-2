"""Locate an import using the recipient's interpreter.
Book: Chapter 13, section 13.6
Run: python ch13_ex2.py /absolute/path/to/environment/python
"""
from pathlib import Path
import subprocess
import sys


def inspect(python):
    program = "import sys, edualc; print(sys.prefix); print(edualc.__file__)"
    output = subprocess.check_output([str(python), "-I", "-c", program], text=True)
    prefix, module = map(Path, output.splitlines())
    return prefix, module, module.resolve().is_relative_to(prefix.resolve())


if __name__ == "__main__":
    prefix, module, inside = inspect(Path(sys.argv[1]))
    print("Environment:", prefix, "\nImported:", module)
    raise SystemExit(0 if inside else 1)
