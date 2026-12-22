"""Install and activate the bundled team extension.
Book: Chapter 8, section 8.3
Run: python lab.py test all
"""
import shutil
import tomllib
from contextlib import AsyncExitStack
from pathlib import Path


# region: inspect
def inspect(directory):
    directory = Path(directory).resolve()
    data = tomllib.loads((directory / "plugin.toml").read_text())
    if data["name"] != "team-kit" or data["hook"] != "require-title":
        raise ValueError("unsupported extension")
    for key in ("service", "skill"):
        path = directory / data[key]
        outside = path.resolve().parent != directory
        if outside or path.is_symlink() or not path.is_file():
            raise ValueError("invalid member")
    return data
# endregion


def install(source, target):
    data = inspect(source)
    target.mkdir(parents=True, exist_ok=False)
    try:
        for name in ("plugin.toml", data["skill"], data["service"]):
            shutil.copyfile(source / name, target / name)
    except BaseException:
        shutil.rmtree(target)
        raise


# region: enable
async def enable(directory, registry, connect):
    raise NotImplementedError("Implement activation and rollback")
# endregion
