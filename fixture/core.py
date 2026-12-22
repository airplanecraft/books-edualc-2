"""Compute ordered views for a single project.
Book: Chapter 9, section 9.1
Run: python main.py ready Web
"""
import json
from pathlib import Path


def groups(project):
    data = json.loads(Path(__file__).with_name("tasks.json").read_text(encoding="utf-8"))
    if project not in data:
        raise ValueError("Unknown project")
    rows = sorted(data[project], key=lambda task: task[2])
    done = {task for task, status, _, _ in rows if status == "done"}
    active, blocked = [], []
    for task, status, priority, parent in rows:
        if status == "open":
            if parent and parent not in done:
                blocked.append((task, parent))
            else:
                active.append(task)
    return active, blocked


def ready(project):
    return groups(project)[0]


def waiting(project):
    return groups(project)[1]
