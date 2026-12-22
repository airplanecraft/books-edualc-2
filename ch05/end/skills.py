"""Discover, select and load project or user instructions.
Book: Chapter 5, section 5.3
Run: python lab.py test all
"""
# region: discover
def discover(roots):
    index = {}
    for source, root in roots.items():
        for path in sorted(root.glob("*/SKILL.md")):
            with path.open(encoding="utf-8") as stream:
                header = stream.readline().strip()
            if not header.startswith("Purpose: ") or not header[9:].strip():
                continue
            key = f"{source}:{path.parent.name}"
            index[key] = (header[9:], path)
    return index
# endregion


# region: select
def select(index, name):
    if ":" in name:
        if name in index:
            return name
        raise ValueError(f"Unknown skill: {name}")
    matches = [key for key in index if key.split(":", 1)[1] == name]
    if len(matches) != 1:
        raise ValueError("Choose a source: " + ", ".join(matches)
                         if matches else f"Unknown skill: {name}")
    return matches[0]
# endregion


# region: load
def load(index, name):
    key = select(index, name)
    with index[key][1].open(encoding="utf-8") as stream:
        stream.readline()
        return key, stream.read().strip()
# endregion
