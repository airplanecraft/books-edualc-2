"""Show today's unfinished tasks.
Book: Chapter 14, section 14.4
Run: python main.py T7:open:2
"""
import sys


def today(items):
    groups = {"1": [], "2": []}
    for item in items:
        identifier, state, priority = item.split(":")
        if state == "open":
            groups[priority].append(identifier)
    return groups["1"] + groups["2"]


if __name__ == "__main__":
    print(" ".join(today(sys.argv[1:])) or "EMPTY")
