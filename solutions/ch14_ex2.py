"""Validate a hand-calculated unlock against the delivered views.
Book: Chapter 14, section 14.4
Run: python solutions/ch14_ex2.py HANDOFF
"""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp) / "project"
        shutil.copytree(root / "delivered", project)
        data = json.loads((root / "release/profiles/blind.json").read_text())
        for row in data["Mobile"]:
            if row[0] == "M2":
                row[1] = "done"
        (project / "tasks.json").write_text(json.dumps(data))
        for name, expected in [("Mobile", "M3"), ("Archive", "EMPTY")]:
            result = subprocess.check_output([sys.executable, "-B", "main.py", "ready", name],
                                             cwd=project, text=True).strip()
            assert result == expected, (name, expected, result)
            page = subprocess.check_output([sys.executable, "-B", "main.py", "board", name],
                                           cwd=project, text=True).strip()
            markup = Path(page).read_text(encoding="utf-8")
            columns = re.findall(r"<ul>(.*?)</ul>", markup, re.S)
            rows = [re.findall(r"<li>(.*?)</li>", column, re.S) for column in columns]
            expected_rows = [["M3"], []] if name == "Mobile" else [[], []]
            assert rows == expected_rows, (name, rows, expected_rows)
            print(name, result, rows)
