"""Exercise chapter 2 configuration (project).
Book: Chapter 2, section 2.1
Run: python lab.py test all
"""
from pathlib import Path
import tomllib


def read(path):
    if not path.exists():
        return {}
    try:
        return tomllib.loads(path.read_text(encoding="utf8"))
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f"Check project and permission in {path.name}") from error


def validate(name):
    if name not in ("Web", "API", "Docs"):
        raise ValueError("Unknown project: choose Web, API or Docs")
    return name


# region: choose_project
def choose_project(root: Path) -> str:
    path = root / "project.toml"
    if path.exists():
        config = read(path)
        if "project" not in config:
            raise ValueError("Missing project in project.toml")
        return validate(config["project"])
    return validate(input("Project [Web/API/Docs]: ").strip())
# endregion


def resolve(root, override):
    user = read(root / "user/user.toml")
    local = read(root / "project.toml")
    if override is not None:
        name, source = validate(override), "--project"
    elif (root / "project.toml").exists():
        name, source = choose_project(root), "project.toml"
    elif "project" in user:
        name, source = validate(user["project"]), "user.toml"
    else:
        name, source = choose_project(root), "prompt"
    ceiling = user.get("permission", "read")
    requested = local.get("permission", ceiling)
    if any(x not in ("read","write") for x in (ceiling, requested)):
        raise ValueError("permission must be read or write")
    return name, source, ceiling, requested
