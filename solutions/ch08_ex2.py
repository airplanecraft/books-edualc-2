"""Check that a name collision preserves the original callable.
Book: Chapter 8, section 8.3
Run: python lab.py test all
"""
import asyncio
from pathlib import Path
import sys

end = Path(__file__).resolve().parents[1] / "ch08/end"
sys.path.insert(0, str(end))
from edualc.plugin import enable

registry = {"tool:rules": lambda: "old"}
try:
    asyncio.run(enable(end / "team-kit", registry, None))
except ValueError as error:
    assert str(error) == "name already registered"
else:
    raise AssertionError("collision accepted")
assert registry["tool:rules"]() == "old"
