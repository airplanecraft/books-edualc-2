"""Bind the graduation project before proposing changes.
Book: Chapter 14, section 14.1
Run: python lab.py check-start
"""
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CODE = HERE.parents[1]
sys.path[:0] = [str(CODE), str(CODE / "kit")]
from factory import bound, init, tasks


def graduate(project):
    names = set(json.loads((project / "tasks.json").read_text()))
    if names != {"Mobile", "Ops", "Archive"}:
        raise SystemExit("Wrong project registry; no proposal issued")


def main(args):
    if args == ["check-start"]:
        print("Directory:", HERE)
        print("Interpreter:", sys.executable)
    elif args == ["init-repo", "--pair"]:
        graduate(init(HERE, "pair", "graduate"))
    elif args == ["probe", "stale-binding"]:
        with tempfile.TemporaryDirectory() as tmp:
            sample = Path(tmp)
            (sample / "tasks.json").write_text(json.dumps(tasks("basic")))
            try:
                graduate(sample)
            except SystemExit as error:
                print(error)
                return
            raise AssertionError("Warm-up registry accepted")
    else:
        if args in (["work"], ["export"]):
            graduate(bound(HERE))
        from handoff import dispatch
        dispatch(HERE, args)


if __name__ == "__main__":
    main(sys.argv[1:])
