"""Run a scripted search repair with separate approvals.
Book: Chapter 1, section 1.5
Run: python lab.py demo 1.5
"""
import difflib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

BROKEN = '''def search(tasks, query):
    return [task["id"] for task in tasks
            if query.casefold() in task["title"].casefold()]
'''
FIXED = BROKEN.replace('if query', 'if task["status"] == "open" and query')
CHECK = '''import json
from pathlib import Path
from runpy import run_path
search = run_path("search.py")["search"]

data = json.loads(Path("case.json").read_text())
actual = search(data["tasks"], "login")
if actual != data["expected"]:
    raise SystemExit(f"FAIL expected {data['expected']} got {actual}")
print("PASS", *actual)
'''


def prepare(binding: Path, profile: str, parent: Path | None = None) -> Path:
    root = Path(tempfile.mkdtemp(prefix=f"edualc-{profile}-", dir=parent)).resolve()
    ids = ("T8", "T1") if profile == "search" else ("R4", "R7")
    tasks = [
        dict(id=ids[0], title="Login button", status="open"),
        dict(id=ids[1], title="Login timeout", status="done"),
        dict(id="X2", title="Export report", status="open"),
    ]
    (root / "search.py").write_bytes(BROKEN.encode())
    (root / "check.py").write_text(CHECK)
    (root / "case.json").write_text(json.dumps(dict(tasks=tasks, expected=[ids[0]]), indent=2))
    (root / ".edualc-practice").write_text(str(root), encoding="utf-8")
    binding.write_text(str(root), encoding="utf-8")
    return root


class Session:
    def __init__(self, root: Path) -> None:
        root = root.resolve()
        self.root = root
        self.path = root / "search.py"
        self.write_request = None
        self.test_request = None
        self.run("/propose")

    def run(self, command: str) -> str:
        marker = self.root / ".edualc-practice"
        if (not self.root.is_relative_to(Path(tempfile.gettempdir()).resolve())
                or not self.root.name.startswith(("edualc-search-", "edualc-independent-"))
                or not marker.is_file() or marker.is_symlink()
                or marker.read_text(encoding="utf-8") != str(self.root)):
            raise ValueError("Choose a chapter practice directory")
        for name in ("search.py", "check.py", "case.json"):
            path = self.root / name
            if path.is_symlink() or not path.is_file() or path.stat().st_nlink != 1:
                raise ValueError("Unexpected practice file: " + name)
        source = self.path.read_bytes()
        if command == "/status":
            return f"mode=script target={self.root}"
        if command == "/propose":
            if BROKEN.encode() not in source:
                return "No matching repair"
            self.write_request = source
            return "Proposed search.py repair"
        if command == "/reject":
            self.write_request = None
            return "Rejected"
        if command in {"/approve", "/diff"}:
            if self.write_request is None:
                return "No request"
            if source != self.write_request:
                self.write_request = None
                return "Expired write request"
            candidate = source.replace(BROKEN.encode(), FIXED.encode(), 1)
            if command == "/diff":
                return "".join(difflib.unified_diff(source.decode().splitlines(True),
                               candidate.decode().splitlines(True), "before/search.py", "after/search.py"))
            self.path.write_bytes(candidate)
            self.write_request = self.test_request = None
            return "Applied search.py (untested)"
        if command == "/verify":
            self.test_request = self.snapshot()
            return "Requested test: python -I -B check.py"
        if command == "/approve-tests":
            if self.test_request is None:
                return "No test request"
            approved = self.test_request
            self.test_request = None
            if self.snapshot() != approved:
                return "Expired test request"
            if self.path.read_text() not in (BROKEN, FIXED) or (self.root / "check.py").read_text() != CHECK:
                return "Refused: unfamiliar test or source"
            result = subprocess.run([sys.executable, "-I", "-B", "check.py"], cwd=self.root,
                                    text=True, capture_output=True)
            return (result.stdout + result.stderr).strip()
        return "Commands: /status /propose /diff /reject /approve /verify /approve-tests /exit"

    def snapshot(self) -> tuple[bytes, ...]:
        return tuple((self.root / name).read_bytes() for name in ("search.py", "check.py", "case.json"))
