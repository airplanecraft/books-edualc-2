"""Run the offline project memory lab.
Book: Chapter 4, section 4.1
Run: python lab.py demo 4.1
"""

if __name__ == "__main__":
    import sys as _sys
    from pathlib import Path as _Path
    if _sys.argv[1:2] in (["save-part"], ["import-part"], ["clone-lab"]):
        _here = _Path(__file__).resolve().parent
        _sys.path.insert(0, str(_here.parents[1]))
        from parts import dispatch as _parts
        _parts(_here, _sys.argv[1:])
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import memory as m

from session import MESSAGES, setup, session

def demo(section, root):
    store = setup(root)
    if section == "4.1":
        for message in MESSAGES:
            print(message["kind"], len(message["text"].encode()), message["text"][:24])
    elif section == "4.2":
        print("Recent only:", MESSAGES[-1]["text"])
        print(*m.compact(MESSAGES, 90), sep="\n")
    else:
        for project in ("API", "Web"):
            m.remember(store, project, "login", root / (project + ".txt"), True)
        if section == "4.3":
            c = m.cards(store)[1]
            print(c["project"], c["text"], Path(c["source"]).name, c["version"][:8])
        elif section == "4.4":
            print("Stored:", [c["project"] for c in m.cards(store)])
            print("Request:", [c["text"] for c in m.find(store, "Web", "login")])
        elif section == "4.5":
            (root / "Web.txt").write_text("Use full login labels", encoding="utf-8")
            print("Current matches:", len(m.find(store, "Web", "login")))
            print("Stored cards:", len(m.cards(store)))
        else:
            raise ValueError("Choose 4.1 through 4.5")


def test(root):
    assert m.size(["\u20ac", "x"]) == 5
    lines = m.compact(MESSAGES, 90)
    assert "Keep Web labels short" in lines and MESSAGES[-1]["text"] in lines
    assert "Completed [W7/A1]" in lines and m.size(lines) <= 90
    try:
        m.compact(MESSAGES, 8)
    except ValueError:
        pass
    else:
        raise AssertionError("Required text exceeded budget")
    store = setup(root)
    for confirmed in (False, True):
        m.remember(store, "Web", "login", root/"Web.txt", confirmed)
        assert bool(m.cards(store)) == confirmed
    m.remember(store, "API", "login", root/"API.txt", True)
    assert [c["project"] for c in m.find(store, "Web", "LOGIN")] == ["Web"]
    (root/"Web.txt").write_text("New preference", encoding="utf-8")
    assert not m.find(store, "Web", "login")
    m.remember(store, "Web", "login", root/"Web.txt", True)
    assert m.find(store, "Web", "login")[0]["text"] == "New preference"
    m.forget(store, "Web", "login")
    assert [c["project"] for c in m.cards(store)] == ["API"]
    print("PASS memory")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["session"]:
        session(Path(".practice"))
    elif args == ["check-start"]:
        print("Memory lab ready", Path.cwd())
    elif args == ["preflight"]:
        print("Offline sample 4: inspect the long session with python lab.py demo 4.1")
    else:
        with TemporaryDirectory() as temp:
            if args == ["test", "all"]:
                test(Path(temp))
            elif args[:1] == ["demo"]:
                demo(args[1] if len(args) > 1 else input("Section 4.1-4.5: "), Path(temp))
            else:
                sys.exit("Use check-start, session, demo 4.1-4.5, or test all")
