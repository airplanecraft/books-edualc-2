"""Run permission checks in memory.
Book: Chapter 7, section 7.2
Run: python -m edualc.policy
"""
from dataclasses import dataclass


# region: proposal
@dataclass(frozen=True)
class Proposal:
    operation: str
    target: str
    old: str
    new: str
# endregion


class Policy:
    def __init__(self, targets=("search.py",), mode="review"):
        self.targets = frozenset(targets)
        self.mode = mode

    # region: decide
    def decide(self, proposal):
        if proposal.target not in self.targets:
            return "deny"
        if proposal.operation == "read":
            return "allow"
        if self.mode == "review" and proposal.operation == "update":
            return "ask"
        return "deny"
    # endregion

    # region: run
    def run(self, proposal, action, *, approve=None):
        decision = self.decide(proposal)
        if decision == "ask":
            if approve is None:
                return "ask"
            if approve(proposal) is not True:
                return "deny"
        elif decision != "allow":
            return "deny"
        action(proposal)
        return "allow"
    # endregion


def plan_text(goal):
    return f"Plan only: {goal}\nProposed target: search.py\nWrites: 0"


def learn_command(line, state):
    if line == "/permissions":
        return "Read search.py; ask for each update to search.py; deny other targets."
    if line == "/step":
        state["policy_step"] = True
        return "Requested: update tasks.json. Type /next to inspect the decision."
    if line == "/next" and state.pop("policy_step", False):
        calls = []
        result = Policy().run(Proposal("update", "tasks.json", "done", "open"), calls.append)
        return f"{result}: tasks.json; writes={len(calls)}"
    return None


def main():
    files = {"search.py": "title", "tasks.json": "done"}
    writes = []

    def update(p):
        if files[p.target] != p.old:
            raise ValueError("Old text changed")
        files[p.target] = p.new
        writes.append(p.target)

    policy = Policy()
    proposal = Proposal("update", "search.py", "title", "title and open")
    for p, approve in [(Proposal("update", "tasks.json", "done", "open"), None),
                       (proposal, None), (proposal, lambda p: False),
                       (proposal, lambda p: True)]:
        result = policy.run(p, update, approve=approve)
        print(f"{p.target}: {result}; writes={len(writes)}; value={files[p.target]}")


if __name__ == "__main__":
    main()
