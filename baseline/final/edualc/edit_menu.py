"""Use the chapter's local edit menu.
Book: Chapter 8, section 8.3
Run: python -m edualc --learn
"""
from pathlib import Path
from .edit import Editor

GOAL = "Keep only open matches in input order"
OLD = 'if query.lower() in task["title"].lower():'
NEW = OLD[:-1] + ' and task["status"] == "open":'


def handle_line(line, state):
    try:
        return dispatch(line.strip(), state)
    except (OSError, ValueError) as error:
        return f"Stopped: {error}"


def dispatch(line, state):
    if line in {"/search", "/report"}:
        name = line[1:]
        if name == "report":
            Path("work").mkdir(exist_ok=True)
        if "editor" in state:
            state["editor"].pending = None
        if name not in state:
            state[name] = (Editor("work", "report.py", create_only=True) if name == "report"
                           else Editor("taskflow", "search.py"))
        state["editor"] = state[name]
        return f"Registered: {state['editor'].path}"
    if "editor" not in state:
        if line == GOAL or line in {"/undo", "/diff"}:
            dispatch("/search", state)
        else:
            return None
    editor = state["editor"]
    if line in {GOAL, "Create report.py printing T2", "/update"}:
        editor.pending = None
    if line == GOAL and editor.path.name == "search.py":
        return editor.preview("update", OLD, NEW)
    if line == "Create report.py printing T2" and editor.path.name == "report.py":
        return editor.preview("create", "", 'print("T2")\n')
    if line == "/update" and editor.path.name == "report.py":
        return editor.preview("update", "T2", "T3")
    if line == "/permissions":
        if editor.path.name == "report.py" and editor.create_only:
            return "Create only. Type /permissions update to allow update proposals."
        return f"Ask before updating {editor.path.name}."
    if line == "/permissions update" and editor.path.name == "report.py":
        editor.enable_updates()
        return "Update proposals enabled for report.py."
    if line == "/undo":
        return editor.preview_undo() + "Type /approve to undo."
    if line == "/diff":
        if not editor.pending:
            return "No pending change"
        return editor.stage(*editor.pending)
    if line == "/approve":
        editor.apply()
        return "Applied"
    if line == "/reject":
        editor.pending = None
        return "Discarded"
    return None


def run_fix(goal):
    if goal != GOAL:
        print("No registered fix")
        return
    state = {}
    print(handle_line(goal, state))
    if not state.get("editor") or state["editor"].pending is None:
        return
    try:
        answer = input("Apply to search.py? [yes/no] ")
    except EOFError:
        answer = ""
    print(handle_line("/approve" if answer == "yes" else "/reject", state))
