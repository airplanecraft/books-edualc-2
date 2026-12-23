"""Use separate installed processes before and after the interruption.
Book: Chapter 13, section 13.3
Run: python lab.py acceptance --mine
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from assembly import BASE, HOME, current, load, store
from factory import init, git
from compare import rejected, replay
from install import inspect, installed, sha


def accept(mode):
    import mcp
    folder = current(mode)
    python = installed(folder)
    info, wheel = inspect(folder)
    with tempfile.TemporaryDirectory() as tmp:
        def call(*args):
            return subprocess.check_output([python, "-I", "-m", "edualc", *args], cwd=tmp, text=True)

        if call("/status").strip() != mode + " " + info["id"]:
            raise SystemExit("Unexpected installed build")
        print(call("/check"))
        print(call("/team", BASE / "ch08/end/team-kit", Path(mcp.__file__).parents[1], sys.executable))
        main = init(Path(tmp), "pair", "integration")
        root = main.parent
        (root / "drafts").mkdir()
        replay(BASE / "first-attempt.json", True)
        proposals = replay()
        for role in ("cli", "board"):
            if proposals["serial", role] != proposals["parallel", role]:
                raise SystemExit("This exercise requires identical final edits")
        (root / "drafts/cli_view.py").write_text(proposals["parallel", "cli"])
        draft = root / "drafts/board_view.py"
        draft.write_text(rejected())

        def step(*commands):
            print(call("/work", main, json.dumps(commands)))
            return load(root / "workers.json")["tasks"]

        def approve(role, tasks):
            request = tasks[role]["request"]
            return step("/tasks select " + role, "/diff", "/approve " + request)

        board = root / "board/board_view.py"
        baseline = sha(board)
        tasks = step("/tasks add cli", "/tasks add board", "/tasks run parallel")
        old = tasks["board"]["request"]
        tasks = step("/tasks select board", "/diff", "/reject " + old)
        if tasks["board"]["phase"] != "rejected" or sha(board) != baseline:
            raise SystemExit("Refusal failed")
        draft.write_text(proposals["parallel", "board"])
        tasks = step("/tasks resubmit", "/diff")
        fresh = tasks["board"]["request"]
        tasks = step("/approve " + old)
        if (fresh == old or tasks["board"]["request"] != fresh or
                tasks["board"]["phase"] != "write" or sha(board) != baseline):
            raise SystemExit("Stale request wrote the board")
        print("Rejected", old, "unchanged; resubmitted", fresh, "old request blocked")
        before = approve("cli", tasks)
        if (before["cli"]["phase"], before["board"]["phase"]) != ("test", "write"):
            raise SystemExit("Unexpected stop point")
        path = root / "cli/cli_view.py"
        marker = path.stat().st_mtime_ns
        tasks = step("/resume")
        if any(tasks[r]["request"] == before[r]["request"] for r in before):
            raise SystemExit("Stale approval retained")
        tasks = approve("cli", tasks)
        write_id = tasks["board"]["request"]
        tasks = approve("board", tasks)
        test_id = tasks["board"]["request"]
        if (tasks["board"]["phase"] != "test" or
                board.read_text() != proposals["parallel", "board"] or
                len({old, fresh, write_id, test_id}) != 4):
            raise SystemExit("Missing separate board test request")
        tasks = approve("board", tasks)
        review = dict(rejected=old, resubmitted=fresh, approved_write=write_id,
                      approved_test=test_id, unchanged_on_refusal=True, stale_blocked=True,
                      before=baseline, after=sha(board), recording=sha(BASE / "view-runs.json"),
                      first_recording=sha(BASE / "first-attempt.json"))
        print("Board review:", json.dumps(review))
        if marker != path.stat().st_mtime_ns or any(t["phase"] != "done" for t in tasks.values()):
            raise SystemExit("Unexpected write or failed test")
        decision = call("/reject", BASE / "tool-call.json")
        print(decision)
        if json.loads(decision.splitlines()[-1])["approved"] is not False:
            raise SystemExit("Expected refusal")
        for role in ("cli", "board"):
            branch = root / role
            git(branch, "add", role + "_view.py")
            git(branch, "commit", "-m", "Deliver " + role)
            git(main, "merge", "--no-edit", role)
        failures = json.loads(call("/evaluate", main))
        if set(failures) != {"API", "Docs"}:
            raise SystemExit("Expected routing fault not detected")
        app = main / "main.py"
        app.write_text(app.read_text().replace('board_view.view("Web")', "board_view.view(project)"))
        if json.loads(call("/evaluate", main)):
            raise SystemExit("Routed views disagree")
        git(main, "commit", "-am", "Pass the requested project")
        print("Caught routing error and verified correction:", failures)
        report = dict(routing=failures, corrected=True, id=info["id"], mode=mode, sha256=sha(wheel), recovery=True,
                      model_review=review, rule_lookup=True, historical_refusal=True, views="both passed")
        store(folder / "report.json", report)
        target = HOME / "accepted" / info["id"]
        target.mkdir(parents=True, exist_ok=False)
        for name in (wheel.name, "manifest.json", "report.json"):
            shutil.copyfile(folder / name, target / name)
        store(target / "receipt.json", {p.name: sha(p) for p in target.iterdir()})
        print("Accepted", mode, target)
