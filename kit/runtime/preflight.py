"""Run a small task through the student's installed modules.
Book: Chapter 13, section 13.3
Run: python -I -m edualc /check
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from . import entry, project, session, memory, skills, hooks, client


def check():
    with TemporaryDirectory() as temp:
        root = Path(temp).resolve()
        binding = root / "binding"
        binding.write_text(str(root), encoding="utf-8")
        (root / "search.py").touch()
        base = entry.select_target(binding)
        (base / "project.toml").write_text('project="Web"\nchecker="card"\n')
        name = project.choose_project(base)
        src = base / "skills/ready/SKILL.md"
        src.parent.mkdir(parents=True)
        src.write_text("Purpose: Ready list\nCheck prerequisites.")
        index = skills.discover({"team": base / "skills"})
        key, rule = skills.load(index, "team:ready")
        store = base / "cards.json"
        memory.remember(store, name, key, src, True)
        match, = memory.find(store, name, "ready")
        if rule not in match["text"] or name != "Web":
            raise SystemExit("Rule mismatch")
        reply = dict(project=name, version="v1", found=True, conditions=[rule])
        if tuple(client.validate(reply, name)) != (rule,):
            raise SystemExit("Response mismatch")
        try:
            hooks.before_tool(base, "API", "card.txt")
        except ValueError:
            pass
        else:
            raise SystemExit("Wrong project accepted")
        card = hooks.before_tool(base, name, "card.txt")
        log = base / "events.jsonl"
        event = dict(kind="proposed", action="A", before=session.digest(b""),
                     after=session.digest(b"ready"))
        session.append(log, event)
        card.write_bytes(b"ready")
        _, events = session.replay(log)
        state = session.resume(events, session.digest(card.read_bytes()))
        if state != "request a new test":
            raise SystemExit("Recovery failed")
        print(name, key, rule, state)
