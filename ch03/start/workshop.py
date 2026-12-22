"""Run the journal fixtures and exercises.
Book: Chapter 3, section 3.1
Run: python lab.py test all
"""
import json
import session as s

BEFORE, AFTER = b"task: waiting\n", b"task: ready\n"


def emit(root, kind, **fields):
    s.append(root / "events.jsonl", {"action": "W1", "kind": kind, **fields})


def prepare(root):
    root.mkdir(exist_ok=True)
    (root / "card.txt").write_bytes(BEFORE)
    emit(root, "proposed", before=s.digest(BEFORE), after=s.digest(AFTER))


def write(root):
    target = root / "card.txt"
    if target.read_bytes() != BEFORE:
        raise ValueError("file changed")
    emit(root, "approved")
    target.write_bytes(AFTER)
    emit(root, "written")


def record_failure(root):
    try:
        with (root / "missing-card.txt").open("rb"):
            pass
    except FileNotFoundError as error:
        emit(root, "failed", error=f"{type(error).__name__}: {error.strerror}")


def status(root):
    return s.resume(s.replay(root / "events.jsonl")[1], s.digest((root / "card.txt").read_bytes()))


def exercise(root, section):
    prepare(root)
    log = root / "events.jsonl"
    if section == "3.1":
        write(root)
        kinds = [json.loads(row)["kind"] for row in log.read_bytes().splitlines()]
        assert kinds == ["proposed", "approved", "written"]
        print("W1", " -> ".join(kinds))
    elif section == "3.2":
        pos, records = s.replay(log)
        emit(root, "approved")
        record_failure(root)
        with log.open("ab") as stream:
            stream.write(b'{"action"')
        end, delta = s.replay(log, pos)
        assert len(delta) == 2 and end < log.stat().st_size
        assert records + delta == s.replay(log)[1]
        print(delta[-1]["error"])
        log.write_bytes(b'{}\nnot-json\n{}\n')
        try:
            s.replay(log)
        except ValueError as error:
            assert "byte 3" in str(error)
        else:
            raise AssertionError("Corruption in the middle must stop replay")
    elif section == "3.3":
        assert status(root) == "submit a new proposal"
        write(root)
        assert status(root) == "request a new test"
        print(status(root))
        (root / "card.txt").write_bytes(b"edited")
        assert status(root) == "stop: inspect changed file"
    elif section == "3.4":
        parent = ["filter project", "check status"]
        child = s.fork("S1", parent)
        child["plan"].append("inspect labels")
        assert len(parent) == 2 and child["parent"] == "S1"
        print("parent:", parent, "child:", child["plan"])
    elif section == "3.5":
        pos, events = s.replay(log)
        emit(root, "reviewed")
        emit(root, "rejected")
        assert s.resume(events + s.replay(log, pos)[1], s.digest(BEFORE)) == "no pending request"
        print(status(root))
    else:
        raise ValueError("Choose 3.1 through 3.5")
