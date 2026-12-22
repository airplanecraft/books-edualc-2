"""Exercise chapter 2 configuration (lab).
Book: Chapter 2, section 2.1
Run: python lab.py test all
"""

if __name__ == "__main__":
    import sys as _sys
    from pathlib import Path as _Path
    if _sys.argv[1:2] in (["save-part"], ["import-part"], ["clone-lab"]):
        _here = _Path(__file__).resolve().parent
        _sys.path.insert(0, str(_here.parents[1]))
        from parts import dispatch as _parts
        _parts(_here, _sys.argv[1:])
import argparse
import json
import subprocess
import sys
from console import ROOT, session
from project import choose_project
from views import groups, labels, TASKS

parser = argparse.ArgumentParser()
parser.add_argument("action", choices=["check-start", "demo", "replay", "test"])
parser.add_argument("item", nargs="?")
parser.add_argument("--project")
args = parser.parse_args()
try:
    if args.action == "check-start":
        print("Python", sys.version.split()[0], "|", ROOT)
    elif args.action == "test":
        sys.exit(subprocess.call([sys.executable, "-m", "unittest", "-v"], cwd=ROOT))
    elif args.action == "replay" and args.item == "history":
        record = json.loads((ROOT / "historical.json").read_text())
        print("source=historical-replay network=off new_model_calls=0")
        print(record["steps"][0]["text"])
    elif args.action == "replay" or args.item == "2.4":
        sample = json.loads((ROOT / "sample.json").read_text())
        if args.action == "replay" and args.item not in (None, sample["input"]):
            raise ValueError("Replay mismatch: no matching input")
        print("source=offline-teaching-sample network=off historical_model_usage=unknown")
        print(sample["output"])
    elif args.item == "2.1":
        name = choose_project(ROOT)
        print(name, "ready:", labels(groups(TASKS, name)[1]))
    elif args.item in ("2.2", "2.3"):
        session(args.project)
    else:
        parser.error("Choose demo 2.1 through 2.4")
except (ValueError, NotImplementedError) as error:
    parser.exit(1, str(error) + "\n")
