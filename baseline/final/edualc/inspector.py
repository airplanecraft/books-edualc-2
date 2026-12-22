"""Inspect one bounded tool conversation.
Book: Chapter 5, section 5.3
Run: python -m edualc --learn
"""
from .session import Conversation, PROFILES


class Session(Conversation):
    def handle(self, line, commands=None):
        commands = commands or {}
        name, _, arg = line.strip().partition(" ")
        if not name:
            return ""
        if name == "/help":
            return "Ask a question or use /step /next /stop /trace /inspect 3 /status /model /exit " + " ".join(commands)
        if name == "/trace":
            return "\n".join(" ".join(map(str, row)).strip() for row in self.events) or "No events."
        if name == "/inspect":
            if arg.isascii() and arg.isdigit() and len(arg)<10 and 1 <= int(arg) <= len(self.events):
                return str(self.events[int(arg)-1])
            return f"Available events: 1..{len(self.events)}" if self.events else "No events."
        if name == "/status":
            return f"{self.state} | reads={self.reads} requests={self.requests} history={len(self.history)}"
        # region: select
        if name == "/model":
            allowed = ("deepseek",) if self.live else ("script", "replay")
            if not arg:
                return (f"{self.profile} | {PROFILES[self.profile]} | "
                        "available: " + " ".join(allowed))
            if self.active or arg not in allowed:
                return "Unavailable or busy. Current profile: " + self.profile
            if arg != self.profile:
                self.history.clear()
                self.profile = arg
            return self.profile
        # endregion

        if name == "/next":
            return self.advance()
        if name == "/step":
            self.stepping = True
            return "Step mode."
        if name == "/stop":
            if self.active:
                self.active.close()
                self.active = None
                self.state = "cancelled"
                return self.event("stop", self.events[-1][2] if self.events and self.events[-1][1]==self.turn else 0,
                                  detail=f"cancelled; total reads={self.reads}")
            return "Idle."
        if name in commands:
            return commands[name](self, arg)
        if name.startswith("/"):
            return "Unknown command. Try /help."
        if self.active:
            return "Finish with /next or /stop."
        self.turn += 1
        self.active = self.walk(line)
        self.state = "running"
        if self.stepping:
            return "Paused before model request."
        rows = []
        while self.active:
            rows.append(self.advance())
        return "\n".join(rows)


# region: terminal
def learn(live=False, commands=None, session=None):
    session = session or Session(live)
    print("Learning terminal. Type /help.")
    while True:
        try:
            line = input("learn> ").strip()
        except EOFError:
            break
        if line == "/exit":
            break
        output = session.handle(line, commands)
        if output:
            print(output)
# endregion
