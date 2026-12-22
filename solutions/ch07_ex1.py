"""Check the Mobile entry added by the learner.
Book: Chapter 7, section 7.5
Run: python ../../solutions/ch07_ex1.py (from ch07/start)
"""
import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path.cwd()))
from bridge import request
from client import validate

async def check():
    assert "rules" in await request("team")
    conditions = validate(await request("team", "Mobile"), "Mobile")
    assert conditions
    print(conditions)

asyncio.run(check())
