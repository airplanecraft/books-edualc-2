"""Preview and apply one edit to a registered workspace file.
Book: Chapter 8, section 8.3
Run: python -m unittest test_edit
"""
from difflib import unified_diff
from pathlib import Path
from tempfile import NamedTemporaryFile


class Editor:
    def __init__(self, root, target, *, create_only=False):
        if not target or Path(target).name != target or target in {".", ".."}:
            raise ValueError("Register one file name")
        registered = Path(root).absolute()
        if registered.is_symlink():
            raise ValueError("Workspace must be a directory, not a link")
        self.root = registered.resolve(strict=True)
        self.path = self.root / target
        self.create_only = create_only
        self.pending = self.history = None

    def enable_updates(self):
        self.create_only = False

    def read(self):
        if self.path.is_symlink() or self.root.resolve() != self.root:
            raise ValueError("Workspace path changed")
        try:
            return self.path.read_bytes().decode("utf8")
        except FileNotFoundError:
            return None

    # region: preview
    def preview(self, operation, old, new):
        self.pending = None
        before = self.read()
        if operation == "create" and before is None and old == "":
            after = new
        elif (operation == "update" and not self.create_only
              and before is not None):
            first = before.find(old)
            if not old or first < 0 or before.find(old, first + 1) >= 0:
                raise ValueError("Expected one old fragment")
            after = before.replace(old, new, 1)
        else:
            raise ValueError("Operation denied or file already exists")
        if before == after:
            raise ValueError("No change")
        return self.stage(operation, before, after)
    # endregion

    def stage(self, operation, before, after):
        self.pending = operation, before, after
        lines = unified_diff((before or "").splitlines(True), (after or "").splitlines(True),
                             fromfile="before/" + self.path.name, tofile="after/" + self.path.name)
        return "".join(line if line.endswith("\n") else line+"\n" for line in lines)

    # region: undo
    def preview_undo(self):
        self.pending = None
        if self.history is None:
            raise ValueError("No update in this session")
        before, after = self.history
        if self.read() != after:
            raise ValueError("File changed; undo stopped")
        return self.stage("undo", after, before)
    # endregion

    # region: apply
    def apply(self):
        if self.pending is None:
            raise ValueError("No pending change")
        operation, before, after = self.pending
        self.pending = None
        if self.read() != before:
            raise ValueError("File changed; edit stopped")
        if operation == "create":
            with self.path.open("xb") as stream:
                stream.write(after.encode("utf8"))
        else:
            temp = None
            try:
                with NamedTemporaryFile(dir=self.root, delete=False) as stream:
                    temp = Path(stream.name)
                    stream.write(after.encode("utf8"))
                temp.chmod(self.path.stat().st_mode)
                temp.replace(self.path)
            finally:
                if temp:
                    temp.unlink(missing_ok=True)
        self.history = (before, after) if operation == "update" else None
    # endregion


def handle(line, state):
    from .edit_menu import handle_line
    return handle_line(line, state)


def fix(goal):
    from .edit_menu import run_fix
    return run_fix(goal)
