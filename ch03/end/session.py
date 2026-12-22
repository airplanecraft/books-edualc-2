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
    with path.open("ab") as stream:
        stream.write(json.dumps(event, ensure_ascii=False).encode() + b"\n")
        stream.flush()
        os.fsync(stream.fileno())
# endregion


# region: replay
def replay(path, offset=0):
    events = []
    with path.open("rb") as stream:
        stream.seek(offset)
        while line := stream.readline():
            if not line.endswith(b"\n"):
                break
            try:
                events.append(json.loads(line))
            except (ValueError, UnicodeError) as error:
                raise ValueError(f"invalid record at byte {offset}") from error
            offset = stream.tell()
    return offset, events
# endregion


# region: resume
def resume(events, current):
    proposal = next(e for e in reversed(events) if e["kind"] == "proposed")
    action = [e["kind"] for e in events if e["action"] == proposal["action"]]
    if "rejected" in action:
        return "no pending request"
    if current == proposal["after"]:
        return "complete" if "passed" in action else "request a new test"
    if current == proposal["before"]:
        return "submit a new proposal"
    return "stop: inspect changed file"
# endregion


def fork(parent, plan):
    return {"parent": parent, "plan": list(plan)}
