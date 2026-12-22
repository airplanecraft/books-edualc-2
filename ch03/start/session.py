"""Single-writer session journal. Paths belong to the caller's project.
Book: Chapter 3, section 3.1
Run: python lab.py test all
"""
import json
import os
from hashlib import sha256


def digest(data):
    return sha256(data).hexdigest()


# region: append
def append(path, event):
    raise NotImplementedError("Implement append in session.py")
# endregion


# region: replay
def replay(path, offset=0):
    raise NotImplementedError("Implement replay in session.py")
# endregion


# region: resume
def resume(events, current):
    raise NotImplementedError("Implement resume in session.py")
# endregion


def fork(parent, plan):
    raise NotImplementedError("Implement fork in session.py")
