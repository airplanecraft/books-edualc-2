"""Offline skill probes and section checks.
Book: Chapter 5, section 5.1
Run: python lab.py test all
"""
import shutil
import tempfile
from pathlib import Path

import skills

HERE = Path(__file__).resolve().parent
ROOTS = {"project": HERE / "skills", "user": HERE / "user-skills"}


def probe(finish=None):
    tickets = [("Web:T8", "login form"), ("API:T8", "login token"), ("API:T9", "logout")]
    rows = {key: "waiting" for key, title in tickets if "login" in title}
    print("before login", rows)
    if finish:
        rows[finish] = "done"
        print("after  login", rows)
    return rows


def exercise(section):
    if section == "5.1":
        assert probe("API:T8") == {"Web:T8": "waiting", "API:T8": "done"}
        return
    with tempfile.TemporaryDirectory() as tmp:
        roots = {key: Path(tmp) / key for key in ROOTS}
        shutil.copytree(ROOTS["project"], roots["project"])
        path = roots["project"] / "isolation/SKILL.md"
        if section == "5.2":
            assert all(word in path.read_text() for word in ("Input:", "approval", "Stop"))
            print("Input, approval and stop condition present")
            return
        index = skills.discover(roots)
        key = "project:isolation"
        assert key in index
        if section == "5.3":
            assert "Stop" not in index[key][0]
            with path.open("a") as stream:
                stream.write("\nNew check.")
            assert skills.load(index, key)[1].endswith("New check.")
            print("latest body loaded on request")
        else:
            shutil.copytree(roots["project"], roots["user"])
            both = skills.discover(roots)
            try:
                skills.select(both, "isolation")
            except ValueError as error:
                print(error)
            else:
                raise AssertionError("Ambiguous short name accepted")
            assert skills.select(both, key) == key
            assert skills.select(index, "isolation") == key
