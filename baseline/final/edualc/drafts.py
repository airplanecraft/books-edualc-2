"""Offline proposals. The first attempt contains a deliberate mistake.
Book: Chapter 13, section 13.3
Run: python -m edualc
"""
REPORT = '''import sys

print(sys.argv[1])
'''
REVISED = '''import sys

args = sys.argv[1:]
print(args[0] if args else "EMPTY")
'''
TODAY = '''import sys


def today(items):
    first, second = [], []
    for item in items:
        key, status, priority = item.split(":")
        if status == "open":
            bucket = first if priority == "1" else second
            bucket.append(key)
    return sorted(first) + sorted(second)


if __name__ == "__main__":
    print(" ".join(today(sys.argv[1:])) or "EMPTY")
'''


def draft(kind, revision):
    if kind == "report":
        return REVISED if revision else REPORT
    if revision:
        return TODAY.replace("sorted(first) + sorted(second)", "first + second")
    return TODAY
