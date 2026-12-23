"""Build, install and hand off the chapter project.
Book: Chapter 13, section 13.1
Run: python lab.py check-start
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path[:0] = [str(CODE), str(CODE / "kit")]


def main(args):
    if args == ["check-start"]:
        print("Directory:", HERE)
        print("Interpreter:", sys.executable)
        return
    if args == ["init-repo", "--integrated"]:
        from factory import init
        init(HERE, mode="integrated", profile="integration")
        return
    if args and args[0] in {"assemble", "build", "install-check"}:
        if args[1:] not in (["--mine"], ["--reference"]):
            raise SystemExit("Choose --mine or --reference.")
        import assembly
        import install
        mode = args[1][2:]
        if args[0] == "assemble":
            assembly.assemble(mode)
        elif args[0] == "build":
            assembly.build_wheel(mode)
        else:
            install.install(assembly.current(mode))
        return
    from handoff import dispatch
    dispatch(HERE, args)


if __name__ == "__main__":
    main(sys.argv[1:])
