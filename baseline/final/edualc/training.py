"""Extend the learning terminal with local exercises.
Book: Chapter 6, section 6.3
Run: python -m edualc --learn
"""
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from .inspector import Session, learn
from .search import locate


def lookup():
    out = StringIO()
    with redirect_stdout(out):
        locate(Path("taskflow"))
    return out.getvalue().strip()


class Workshop(Session):
    def __init__(self, live=False):
        super().__init__(live)
        self.local = {}
        # setup

    def handle(self, line, commands=None):
        if self.active:
            return super().handle(line, commands)
        if line == "/permissions" and not self.local.get("editor"):
            return "Read local files; preview edits before /approve."
        if line.startswith("/model "):
            editor = self.local.get("editor")
            if getattr(editor, "pending", None):
                return "Resolve the pending change first."
            old = self.profile
            result = super().handle(line, commands)
            if old != self.profile:
                self.local.clear()
            return result
        if line == "/help":
            return super().handle(line, commands) + " /search /report /diff /approve /reject /undo"
        if line == "Locate lower" and self.profile == "script":
            self.turn += 1
            for row in lookup().splitlines():
                self.event("script", 0, detail=row)
            return "\n".join(event[-1] for event in self.events if event[1] == self.turn)
        from .edit import handle
        if not self.live and self.profile == "script":
            result = handle(line, self.local)
            if result is not None:
                return result
        if self.live and (line.startswith("/suggest ") or line in ("/approve", "/reject", "/diff", "/undo")):
            if line.startswith("/suggest "):
                from .suggest import preview
                handle("/search", self.local)
                try:
                    return preview(self.local["editor"], line[9:])
                except (OSError, ValueError) as error:
                    return "Stopped: " + str(error)
            return handle(line, self.local)
        if line in ("/verify", "/approve-tests", "/evidence"):
            from .runner import handle as tests
            required = ["test_search.SearchTests.test_" + name for name in
                        ("open_export", "no_match", "hide_done_login", "keep_input_order")]
            check = self.local.setdefault("checks", {"root": Path.cwd(), "required": required})
            return tests(line, check)
        if self.profile == "script":
            from .context import handle as memory
            result = memory(line, self.local.setdefault("notes", {}))
            if result is not None:
                return result
        if self.profile == "script" and not self.stepping:
            from .rules import handle as project
            notes = self.local.setdefault("notes", {})
            notes["pending"] = (getattr(self.local.get("editor"), "pending", None) or
                                self.local.get("checks", {}).get("pending_tests"))
            if line in ("/trace",) or line.startswith("/inspect "):
                if self.events and self.events[-1][3] == "script":
                    return super().handle(line, commands)
            result = project(line, notes)
            if result is not None:
                return result
        if line == "/model other":
            return "Offline protocol example only. Current profile: " + self.profile
        return super().handle(line, commands)


def start(live=False):
    learn(session=Workshop(live))
