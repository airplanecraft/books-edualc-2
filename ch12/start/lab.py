"""Merge independent views and test the real application entry points.
Book: Chapter 12, section 12.2
Run: python lab.py demo
"""

if __name__ == "__main__":
    import sys as _sys
    from pathlib import Path as _Path
    if _sys.argv[1:2] in (["save-part"], ["import-part"], ["clone-lab"]):
        _here = _Path(__file__).resolve().parent
        _sys.path.insert(0, str(_here.parents[1]))
        from parts import dispatch as _parts
        _parts(_here, _sys.argv[1:])
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from time import monotonic
from evaluate import check_outputs, record_decision

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from factory import init, bound, git


class Columns(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.item = None

    def handle_starttag(self, tag, attrs):
        if tag == "section":
            self.rows.append([])
        if tag == "li":
            self.item = ""

    def handle_data(self, data):
        if self.item is not None:
            self.item += data

    def handle_endtag(self, tag):
        if tag == "li":
            self.rows[-1].append(self.item)
            self.item = None


def run(tree, *args):
    return subprocess.check_output([sys.executable, *args], cwd=tree, text=True).strip()


def assess(main):
    failures = []
    for project, ready, waiting in [
        ("API", ["T8", "T9"], ["T10 waits for T9"]), ("Web", ["T5"], ["T8 waits for T5"]),
        ("Docs", [], []),
    ]:
        cli = run(main, "main.py", "ready", project).splitlines()
        page = Columns()
        page.feed(Path(run(main, "main.py", "board", project)).read_text())
        failed = check_outputs(ready, waiting, [] if cli == ["EMPTY"] else cli, *page.rows)
        print(project, failed or "PASS")
        failures.extend(failed)
    return failures


def branch_check(tree):
    return run(tree, "check.py", tree.name)


def compare(main):
    trees = [main.parent / role for role in ("cli", "board")]
    for parallel in (False, True):
        start = monotonic()
        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(branch_check, trees)) if parallel else list(map(branch_check, trees))
        print("parallel" if parallel else "serial", *results, round(monotonic()-start, 4), "s")


def tests():
    assert check_outputs(["x"], [], [], [], ["y"]) == ["cli", "board-ready", "board-waiting"]
    assert check_outputs(["y","x"], [], ["y","x"], ["x","y"], []) == ["board-ready"]
    assert record_decision("local", "B", False) == dict(source="local", request_id="B", approved=False)
    for args in [("other", "A", True), ("live", "", False), ("local", "A", "yes")]:
        try:
            record_decision(*args)
        except ValueError:
            continue
        raise AssertionError(args)
    print("PASS evaluator")


def demo():
    with tempfile.TemporaryDirectory() as binding:
        main = init(binding, "completed", "dispatch")
        compare(main)
        for role in ("cli", "board"):
            git(main, "merge", "--no-edit", role)
            git(main, "merge-base", "--is-ancestor", role, "HEAD")
        assert assess(main)
        app = main / "main.py"
        app.write_text(app.read_text().replace('board_view.view("Web")', 'board_view.view(project)'))
        assert not assess(main)
        git(main, "commit", "-am", "Route the requested project")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["test", "all"]: tests()
    elif args in (["demo"], ["demo", "all"]): demo()
    elif args == ["check-start"]: print("PASS Python", sys.version.split()[0])
    elif args == ["init-repo", "--completed"]: init(HERE, "completed", "dispatch")
    elif args == ["assess"]: sys.exit(bool(assess(bound(HERE))))
    elif args == ["compare"]: compare(bound(HERE))
    else: sys.exit("Use check-start, init-repo --completed, assess, compare, test all or demo")
