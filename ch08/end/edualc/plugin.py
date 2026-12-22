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
    data = inspect(directory)
    additions = {"skill:review": (directory / data["skill"]).read_text(),
                 "hook:require-title": lambda title: bool(title.strip())}
    if set(registry) & (set(additions) | {"tool:rules"}):
        raise ValueError("name already registered")
    async with AsyncExitStack() as undo:
        for key, value in additions.items():
            registry[key] = value
            undo.callback(registry.pop, key)
        connection = connect(directory / data["service"])
        service = await undo.enter_async_context(connection)
        tools = (await service.list_tools()).tools
        if "rules" not in [tool.name for tool in tools]:
            raise ValueError("rules unavailable")
        registry["tool:rules"] = service
        undo.callback(registry.pop, "tool:rules")
        return undo.pop_all()
# endregion
