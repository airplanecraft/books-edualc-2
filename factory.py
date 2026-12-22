"""Create separate local Git exercises without touching the companion repository.
Book: Chapter 9, section 9.2
Run: python lab.py init-repo
"""
import json
from pathlib import Path
import shutil
import subprocess
import tempfile


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, text=True, stderr=subprocess.PIPE).strip()


def tasks(profile):
    data = {"Web": [["T5", "open", 1, None], ["T8", "open", 2, "T5"], ["T1", "done", 1, None]],
            "API": [["T8", "open", 1, None]], "Docs": []}
    if profile in ("integration", "dispatch"):
        data["API"].append(["T9", "open", 2, None])
    if profile == "dispatch":
        data["API"].append(["T10", "open", 2, "T9"])
    if profile == "graduate":
        return {"Mobile": [["M2", "open", 2, "M1"], ["M1", "open", 1, None]],
                "Ops": [["O3", "open", 1, None], ["O1", "open", 1, None]], "Archive": []}
    return data


def view_source(role, complete=False):
    title, empty, result = {"cli": ("Ready", "[]", "ready(project)"),
                            "board": ("Board", "[], []", "ready(project), waiting(project)")}[role]
    return ('from core import ready, waiting\n\nTITLE = "' + (title if complete else "Draft")
            + '"\n\n\ndef view(project):\n    return ' + (result if complete else empty) + '\n')


def init(here, mode="main", profile="basic"):
    if mode not in ("main", "pair", "completed", "integrated"):
        raise ValueError("Unknown mode")
    top = Path(tempfile.mkdtemp(prefix="taskflow-")).resolve()
    main = top / "main"
    shutil.copytree(Path(__file__).with_name("fixture"), main, ignore=shutil.ignore_patterns("__pycache__"))
    (main / "tasks.json").write_text(json.dumps(tasks(profile), indent=2) + "\n")
    (main / ".gitignore").write_text("__pycache__/\n")
    (main / "README.md").write_text("# TaskFlow\n")
    roles = ("cli", "board")
    for role in roles:
        (main / (role + "_view.py")).write_text(view_source(role))
    if profile != "basic" and mode != "integrated":
        app = main / "main.py"
        first = next(iter(tasks(profile)))
        app.write_text(app.read_text().replace("board_view.view(project)", f'board_view.view("{first}")'))
    git(main, "init", "-b", "main")
    for field, value in [("user.name", "Student"), ("user.email", "reader@example.invalid"),
                         ("commit.gpgsign", "false"), ("core.autocrlf", "false")]:
        git(main, "config", "--local", field, value)
    git(main, "add", ".")
    git(main, "commit", "-m", "Start TaskFlow")
    if mode != "main":
        for role in roles:
            branch = top / role
            git(main, "worktree", "add", "-b", role, str(branch))
            if mode in ("completed", "integrated"):
                path = branch / (role + "_view.py")
                path.write_text(view_source(role, True))
                git(branch, "add", path.name)
                git(branch, "commit", "-m", "Implement " + role)
                if mode == "integrated":
                    git(main, "merge", "--no-edit", role)
            print(role, branch)
    (Path(here) / ".binding").write_text(str(main), encoding="utf-8")
    print("main", main, git(main, "rev-parse", "HEAD"))
    return main


def bound(here):
    path = Path((Path(here) / ".binding").read_text(encoding="utf-8").strip())
    if not path.is_absolute() or not (path / ".git").is_dir():
        raise SystemExit("Missing practice repository")
    return path
