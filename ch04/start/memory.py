"""Build request windows and maintain user-confirmed preferences.
Book: Chapter 4, section 4.1
Run: python lab.py test all
"""
import json
from hashlib import sha256
from pathlib import Path


def size(lines):
    return len("\n".join(lines).encode("utf-8"))


# region: compact
def compact(messages, limit):
    raise NotImplementedError("Implement compact")
# endregion


def version(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def cards(store):
    path = Path(store)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def write(store, rows):
    path = Path(store)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    temporary.replace(path)


# region: remember
def remember(store, project, topic, source, confirmed):
    raise NotImplementedError("Implement remember")
# endregion


# region: find
def find(store, project, word):
    raise NotImplementedError("Implement find")
# endregion


# region: forget
def forget(store, project, topic):
    raise NotImplementedError("Implement forget")
# endregion
