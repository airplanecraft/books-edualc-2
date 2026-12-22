"""Run one registered assignment from an installed environment.
Book: Chapter 13, section 13.3
Run: python -m edualc
"""
from pathlib import Path
from . import gateway, runner
from .edit import Editor
from .drafts import draft
from .suggest import preview

PLANS = {
    "report": ("work", "report.py", "test_report.ReportTests.",
               ("named_argument", "missing_argument")),
    "today": ("today", "main.py", "test_today.TodayTests.",
              ("mixed", "swapped", "empty", "all_done", "cli")),
}
HELP = ("Describe a change, then /diff /approve or /reject. "
        "/permissions [update] /undo /verify /approve-tests "
        "/evidence /model /trace /exit")


class Assignment:
    def __init__(self, name, live):
        self.name, self.live = name, live
        folder, target, prefix, tests = PLANS[name]
        if Path(folder).is_symlink() or Path("checks").is_symlink():
            raise ValueError("Linked exercise directories are not supported")
        Path(folder).mkdir(exist_ok=True)
        self.editor = Editor(folder, target, create_only=True)
        self.state = dict(root=Path.cwd(), required=[prefix + "test_" + t for t in tests])
        self.events = []
        self.profile = "live" if live else "script"

    def handle(self, line):
        e = self.editor
        if line == "/trace":
            return "\n".join(self.events) or "No actions."
        if line == "/model":
            return gateway.MODEL if self.live else "script"
        if line == "/permissions":
            return ("Create only" if e.create_only else "Updates allowed for review") + ": " + e.path.name
        if line == "/permissions update":
            e.enable_updates()
            return "Update proposals enabled. Approval still required."
        if line == "/reject":
            e.pending = None
            self.state.pop("pending_tests", None)
            return "Discarded"
        if line == "/diff":
            return e.stage(*e.pending) if e.pending else "No pending change"
        if line == "/approve":
            if not e.pending:
                return "No pending change"
            operation = e.pending[0]
            e.apply()
            self.events.append(operation + " approved " + runner.version(Path.cwd()))
            return "Applied"
        if line == "/undo":
            return e.preview_undo()
        if line in ("/verify", "/approve-tests", "/evidence"):
            if e.pending and line != "/evidence":
                return "Resolve the pending change first."
            result = runner.handle(line, self.state)
            if line == "/approve-tests" and result.startswith(("PASS", "HOLD")):
                self.events.append("tests approved " + result)
                if result.startswith("HOLD"):
                    print(self.state["report"]["output"][:2500])
            return result
        if not line or line.startswith("/"):
            return HELP
        self.state.pop("pending_tests", None)
        e.pending = None
        if self.live:
            diff = preview(e, line)
        else:
            old = e.read()
            source = draft(self.name, old is not None)
            diff = e.preview("create" if old is None else "update", old or "", source)
        self.events.append(self.profile + " proposal " + e.path.name)
        return diff


def start(live=False):
    config = Path("exercise.txt")
    if live and not gateway.check():
        raise SystemExit("Check your exercise configuration.")
    if config.is_symlink():
        raise SystemExit("Refusing linked configuration.")
    if not config.exists():
        from .inspector import learn
        return learn(live=live)
    name = config.read_text(encoding="utf-8").strip()
    if name not in PLANS:
        raise SystemExit("Unknown exercise")
    session = Assignment(name, live)
    print(f"Exercise: {name} | {session.profile}")
    print(HELP)
    while True:
        try:
            line = input("edualc> ").strip()
            if line == "/exit":
                return
            if line:
                print(session.handle(line))
        except EOFError:
            return
        except (OSError, ValueError) as error:
            print("Stopped:", error)
