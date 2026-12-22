"""Run local chapter probes and student checks.
Book: Chapter 7, section 7.1
Run: python lab.py probe rules
"""

if __name__ == "__main__":
    import sys as _sys
    from pathlib import Path as _Path
    if _sys.argv[1:2] in (["save-part"], ["import-part"], ["clone-lab"]):
        _here = _Path(__file__).resolve().parent
        _sys.path.insert(0, str(_here.parents[1]))
        from parts import dispatch as _parts
        _parts(_here, _sys.argv[1:])
import asyncio
import importlib.metadata
import sys
import unittest
from pathlib import Path


async def probe(args):
    from bridge import disconnect, request
    from client import resolve, validate
    if args == ["disconnect"]:
        return await disconnect()
    if args == ["rules"]:
        print(await request("team", "Web"))
    elif args == ["server"]:
        print(await request("team"))
    else:
        names = []
        for service in ("team", "archive"):
            for tool, schema in (await request(service)).items():
                names.append(f"{service}:{tool}")
                if args == ["list"]:
                    print(names[-1], schema)
        if args != ["list"]:
            service = resolve(names, args[0]).split(":")[0]
            print(validate(await request(service, args[1]), args[1]))


# region: text
def check_text():
    from tempfile import TemporaryDirectory
    from client import validate
    with TemporaryDirectory() as folder:
        reply = dict(project="API", version="v1", found=True,
                     conditions=["Write a file outside the project"])
        print(validate(reply, "API"))
        print(len(list(Path(folder).iterdir())))
# endregion


def main(args):
    if args == ["probe", "text"]:
        check_text()
    elif args == ["check-start"]:
        print(Path(__file__).resolve().parent, sys.executable)
        print("mcp", importlib.metadata.version("mcp"))
    elif args == ["test", "all"]:
        unittest.main(module="test_client", argv=["test_client"], exit=True)
    elif args[:1] in (["probe"], ["/mcp"]):
        try:
            asyncio.run(probe(args[1:]))
        except ValueError as error:
            raise SystemExit(str(error))
    else:
        raise SystemExit("Use check-start, test all, probe rules|server|disconnect, /mcp list or /mcp SERVICE:rules PROJECT")


if __name__ == "__main__":
    main(sys.argv[1:])
