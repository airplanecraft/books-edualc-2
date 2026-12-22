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
    raise NotImplementedError("Complete this section")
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
        raise NotImplementedError("Complete this section")
# endregion


# region: layout
def layout(width, enabled):
    raise NotImplementedError("Complete this section")


def labels(state):
    raise NotImplementedError("Complete this section")
# endregion
