"""Show the terminal list or open a fresh static board.
Book: Chapter 9, section 9.1
Run: python main.py board Web
"""
import html
from pathlib import Path
import sys
import tempfile
import board_view
import cli_view
from core import groups


def column(name, rows):
    return "<section><h2>" + name + "</h2><ul>" + "".join(
        "<li>" + html.escape(row) + "</li>" for row in rows) + "</ul></section>"


def show(command, project):
    groups(project)
    if command == "ready":
        print("\n".join(cli_view.view(project)) or "EMPTY")
    elif command == "board":
        left, right = board_view.view(project)
        page = Path(tempfile.mkdtemp(prefix="taskflow-")) / "board.html"
        page.write_text('<!doctype html><meta charset="utf-8"><title>TaskFlow</title>'
                        '<style>body{font:1.15rem system-ui;color:#153947;max-width:48rem;margin:auto}'
                        'main{display:flex;gap:1em;flex-wrap:wrap}section{flex:1;background:#eef7f5;'
                        'padding:1em;border-top:5px solid teal}section+section{border-color:#bf8124}'
                        'li{padding:.5em}</style><h1>' + html.escape(project) + '</h1><main>'
                        + column("Ready", left)
                        + column("Waiting", [a + " waits for " + b for a, b in right])
                        + "</main>", encoding="utf-8")
        print(page)
    else:
        raise ValueError("Unknown command")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Use ready or board followed by a project")
    try:
        show(*sys.argv[1:])
    except ValueError as error:
        raise SystemExit(str(error))
