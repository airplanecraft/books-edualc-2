"""Resolve declared tools and validate rule data.
Book: Chapter 7, section 7.3
Run: python lab.py test all
"""


# region: resolve
def resolve(names, query):
    matches = [name for name in names if name == query or
               (":" not in query and name.partition(":")[2] == query)]
    if len(matches) != 1:
        raise ValueError("ambiguous tool" if matches else "unknown tool")
    return matches[0]
# endregion


# region: validate
def validate(reply, project, version="v1"):
    if not isinstance(reply, dict) or reply.get("project") != project:
        raise ValueError("project mismatch")
    if reply.get("version") != version:
        raise ValueError("version mismatch")
    if reply.get("found") is not True:
        raise ValueError("unknown project")
    items = reply.get("conditions")
    if not isinstance(items, list) or not all(isinstance(s, str) for s in items):
        raise ValueError("invalid conditions")
    return tuple(items)
# endregion
