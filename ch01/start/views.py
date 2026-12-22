"""Show task lists and write the practice board.
Book: Chapter 1, section 1.3
Run: python lab.py try --finish Web:T5
"""
import html
import json
import sys
import tempfile
from pathlib import Path

TASKS = [
    ["Web", "T5", "Export report", "open", 1, None],
    ["Web", "T8", "Login button", "open", 2, "T5"],
    ["API", "T8", "Login token", "open", 1, None],
    ["Web", "T1", "Login timeout", "done", 1, None],
]


def groups(tasks: list, project: str) -> tuple[list, list, list]:
    if project not in {"Web", "API", "Docs"}:
        raise ValueError(f"Unknown project: {project}")
    rows = sorted((r for r in tasks if r[0] == project), key=lambda r: r[4])
    done = {r[1] for r in rows if r[3] == "done"}
    today = [r for r in rows if r[3] == "open"]
    ready = [r for r in today if r[5] is None or r[5] in done]
    return today, ready, [r for r in today if r not in ready]


def labels(rows: list) -> str:
    return ", ".join(f"{r[1]} {r[2]}" for r in rows) or "EMPTY"


def board(target: Path, project: str, ready: list, waiting: list) -> Path:
    def column(name: str, rows: list) -> str:
        items = []
        for row in rows:
            label = labels([row])
            if name == "Waiting":
                label += f" (waiting for {row[5]})"
            items.append(f"<li>{html.escape(label)}</li>")
        return f"<section><h2>{name}</h2><ul>{''.join(items)}</ul></section>"
    page = target / f"{project}-board.html"
    page.write_text('<!doctype html><meta charset="utf-8"><title>Task board</title>'
                    '<meta name="viewport" content="width=device-width, initial-scale=1">'
                    '<style>body{font:18px system-ui;color:#163d42;background:#f4f1e8;'
                    'margin:6vh auto;max-width:52rem;padding:1rem}main{display:grid;'
                    'grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:1rem}'
                    'section{background:white;padding:1em;border-top:5px solid #147567}'
                    'section+section{border-color:#e6ad39}ul{padding-left:1em;line-height:1.8}'
                    'ul:empty:after{content:"No tasks";color:#576164}</style>'
                    f"<h1>{project}</h1><main>" + column("Ready", ready)
                    + column("Waiting", waiting) + "</main>", encoding="utf-8")
    return page


def preview(finish: bool = False) -> None:
    target = Path(tempfile.mkdtemp(prefix="edualc-board-"))
    tasks = [row.copy() for row in TASKS]
    (target / "main.py").write_bytes(Path(__file__).read_bytes())
    print("mode=script target=" + str(target))
    for stage in (["before", "after"] if finish else ["before"]):
        if stage == "after":
            tasks[0][3] = "done"
        for project in ["Web", "API"]:
            today, ready, waiting = groups(tasks, project)
            print(stage, project, "today:", labels(today))
            print(stage, project, "ready:", labels(ready))
    (target / "tasks.json").write_text(json.dumps(tasks, indent=2))
    print(board(target, "Web", *groups(tasks, "Web")[1:]))


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in {"ready", "board"}:
        raise SystemExit("Usage: python main.py ready|board PROJECT")
    target = Path(__file__).resolve().parent
    project = sys.argv[2]
    try:
        _, ready, waiting = groups(json.loads((target / "tasks.json").read_text()), project)
    except ValueError as error:
        raise SystemExit(str(error))
    print(labels(ready) if sys.argv[1] == "ready" else board(target, project, ready, waiting))
