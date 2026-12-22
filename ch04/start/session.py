"""Inspect a request and save confirmed preferences.
Book: Chapter 4, section 4.1
Run: python lab.py session
"""
from pathlib import Path
import memory as m

MESSAGES = [
    dict(kind="task", text="Fix login display"),
    dict(kind="constraint", text="Keep Web labels short"),
    dict(kind="done", ref="W7/A1", text="read board " * 40),
    dict(kind="error", text="W7/A2: missing title"),
    dict(kind="error", text="W7/A3: empty label"),
]


def setup(root):
    root.mkdir(exist_ok=True)
    for name, text in [("Web", "Use short login labels"), ("API", "Return login codes")]:
        path = root / (name + ".txt")
        if not path.exists():
            path.write_text(text, encoding="utf-8")
    return root / "cards.json"


def session(root):
    store = setup(root)
    project, query, note = "Web", "", ""
    marker = root / "opened"
    messages = [] if marker.exists() else list(MESSAGES)
    marker.touch()
    while True:
        command = input(project + "> ").strip()
        if command == "/exit":
            return
        if command == "/load W7" and project == "Web":
            messages, query, note = list(MESSAGES), "", ""
        elif command == "/new":
            messages, query, note = [], "", ""
        elif command in ("/project Web", "/project API"):
            project = command.split()[1]
            messages, query, note = [], "", ""
        elif command == "/memory add":
            source = root / (project + ".txt")
            print(source, source.read_text(encoding="utf-8"), m.version(source))
            m.remember(store, project, "login", source, input("Save? yes/no: ") == "yes")
        elif command == "/memory list":
            for c in m.cards(store):
                if c["project"] == project:
                    print(c["topic"], c["text"], c["source"], c["version"])
        elif command.startswith("/memory find "):
            query = command.removeprefix("/memory find ")
            for c in m.find(store, project, query):
                print(c["text"], c["source"])
        elif command == "/memory forget login":
            m.forget(store, project, "login")
        elif command.startswith("/trace "):
            ref = command.removeprefix("/trace ")
            print(next((x["text"] for x in MESSAGES if project == "Web"
                        and x["text"].startswith(ref + ":")), "No matching action"))
        elif command.startswith("/compact "):
            try:
                lines = m.compact(messages, int(command.split()[1]))
                messages = [dict(kind="constraint", text=line) for line in lines]
                print(*lines, sep="\n")
            except ValueError as exc:
                print(exc)
        elif command == "/context":
            lines = [x["text"] for x in messages]
            if note:
                lines.append(note)
            if query:
                lines += [f'{c["text"]} [{Path(c["source"]).name}]' for c in m.find(store, project, query)]
            print(*lines, sep="\n")
            print("bytes:", m.size(lines))
        else:
            note = command
