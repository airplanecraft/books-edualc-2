"""Exercise chapter 2 configuration (console).
Book: Chapter 2, section 2.1
Run: python lab.py test all
"""
from pathlib import Path
from project import resolve
from views import groups, labels, TASKS

ROOT = Path(__file__).resolve().parent


def session(override=None):
    name, source, ceiling, request = resolve(ROOT, override)
    writable = ceiling == request == "write"
    policy = f"user={ceiling} project={request} effective={'write' if writable else 'read'}"
    pending = False
    print(name, "ready:", labels(groups(TASKS, name)[1]))
    while True:
        try:
            cmd = input("> ").strip()
        except EOFError:
            return
        if cmd == "/exit":
            return
        if cmd == "/config show":
            print(f"project={name} source={source}", policy, sep="\n")
        elif cmd == "/permissions":
            print(policy)
        elif cmd == "/status":
            print("source=script network=off model_calls=0")
        elif cmd == "/propose":
            pending = writable
            print("Create practice-note.txt: " + name if pending else "Read only")
        elif cmd == "/approve":
            if pending:
                try:
                    with (ROOT / "practice-note.txt").open("x", encoding="utf8") as f:
                        f.write(name + "\n")
                    print("Created practice-note.txt")
                except FileExistsError:
                    print("Target already exists")
            else:
                print("No pending action")
            pending = False
        else:
            print("/config show | /permissions | /status | /propose | /approve | /exit")
