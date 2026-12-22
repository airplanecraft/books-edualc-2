"""Sample and reconcile local worktree observations.
Book: Chapter 10, section 10.1
Run: python lab.py test all
"""
import os
import subprocess
from pathlib import Path


def git(root, *args):
    result = subprocess.run(["git", "-C", root, *args], capture_output=True, check=True)
    return os.fsdecode(result.stdout)


# region: sample
def sample(root):
    records = git(root, "worktree", "list", "--porcelain", "-z")
    rows = {}
    for record in records.rstrip("\0").split("\0\0"):
        fields = dict(item.partition(" ")[::2] for item in record.split("\0"))
        path = Path(fields["worktree"])
        dirty = bool(git(path, "status", "--porcelain", "-z"))
        branch = fields.get("branch", "detached").removeprefix("refs/heads/")
        rows[str(path)] = branch, fields["HEAD"], dirty
    return rows
# endregion


# region: reconcile
class State:
    def __init__(self):
        self.seq = 0
        self.rows = {}
        self.instances = {}
        self.history = ["earlier history unknown"]
        self.stale = True
        self.success = None

    def accept(self, seq, rows, now):
        if seq <= self.seq:
            return
        self.seq = seq
        self.stale = rows is None
        if self.stale:
            return
        for path in self.rows.keys() - rows.keys():
            self.history.append(("removed", path, self.rows[path][1]))
            del self.instances[path]
        for path, (_, head, _) in rows.items():
            if path not in self.rows:
                self.instances[path] = seq
                self.history.append(("observed", path, head))
            elif self.rows[path][1] != head:
                self.history.append(("head", path, head))
        self.rows, self.success = rows, now
# endregion


# region: layout
def layout(width, enabled):
    return width - 34 if enabled and width >= 80 else width


def labels(state):
    for path, (branch, head, dirty) in state.rows.items():
        status = "dirty" if dirty else "clean"
        identity = state.instances[path]
        yield f"{Path(path).name} {branch} {head[:7]} {status} #{identity}"
# endregion
