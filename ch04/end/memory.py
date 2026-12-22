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
    latest = next((m for m in reversed(messages) if m["kind"] == "error"), None)
    keep = [m["text"] for m in messages
            if m["kind"] in ("task", "constraint") or m is latest]
    if size(keep) > limit:
        raise ValueError("Pause: narrow the task")
    for message in messages:
        if message["kind"] == "done":
            line = f'Completed [{message["ref"]}]'
            if size(keep + [line]) <= limit:
                keep.append(line)
    return keep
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
    if not confirmed:
        return
    path = Path(source).resolve()
    data = path.read_bytes()
    card = dict(project=project, topic=topic, source=str(path),
                text=data.decode("utf-8").strip(),
                version=sha256(data).hexdigest())
    others = [c for c in cards(store)
              if (c["project"], c["topic"]) != (project, topic)]
    write(store, others + [card])
# endregion


# region: find
def find(store, project, word):
    matches = []
    for card in cards(store):
        if card["project"] != project:
            continue
        if word.casefold() not in card["topic"].casefold():
            continue
        try:
            current = version(card["source"])
        except FileNotFoundError:
            continue
        if current == card["version"]:
            matches.append(card)
    return matches
# endregion


# region: forget
def forget(store, project, topic):
    write(store, [c for c in cards(store)
                  if (c["project"], c["topic"]) != (project, topic)])
# endregion
