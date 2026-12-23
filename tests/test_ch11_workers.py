"""Exercise real child processes.
Book: Chapter 11, section 11.4
Run: python -m unittest discover -s tests
"""
from pathlib import Path
import subprocess
import sys
import unittest


class WorkerTests(unittest.TestCase):
    def test_children(self):
        lab = Path(__file__).resolve().parents[1] / "ch11/end/lab.py"
        output = subprocess.check_output([sys.executable, str(lab), "test", "all"], text=True)
        self.assertIn("PASS queue", output)

    def test_solutions(self):
        code = Path(__file__).resolve().parents[1]
        for script in ("solutions/ch11_ex1.py", "solutions/ch11_ex2.py"):
            output = subprocess.check_output([sys.executable, script], cwd=code, text=True)
            self.assertIn("test W3", output)

    def test_revise_resume_and_reservations(self):
        import json
        import tempfile
        code = Path(__file__).resolve().parents[1]
        sys.path.insert(0, str(code))
        from factory import init
        with tempfile.TemporaryDirectory() as temp:
            main = init(Path(temp), "pair")
            def session(commands):
                source = "from pathlib import Path; from engine import run; run(Path(%r),%r)" % (str(main), commands)
                subprocess.run([sys.executable, "-c", source], cwd=code/"ch11/end", check=True)
                return json.loads((main.parent/"workers.json").read_text())["tasks"]
            session(["/tasks"])
            draft = main.parent/"drafts/cli_view.py"
            good = draft.read_text()
            draft.write_text(good.replace("return ready(project)", "return []"))
            tasks = session(["/tasks add cli","/tasks add board","/tasks run parallel","/resume"])
            def approve(role):
                return session(["/tasks select "+role,"/approve "+tasks[role]["request"]])
            tasks = approve("cli")
            tasks = approve("cli")
            self.assertEqual(tasks["cli"]["phase"],"failed")
            board = tasks["board"].copy()
            draft.write_text(good)
            tasks = session(["/tasks revise"])
            tasks = approve("cli")
            tasks = approve("cli")
            self.assertEqual(tasks["cli"]["phase"],"done")
            self.assertEqual(tasks["board"],board)
            tasks = session(["/usage reserve board","/usage reserve cli","/usage unknown board"])
            self.assertEqual((tasks["cli"]["budget"],tasks["board"]["budget"]),("queued","unknown"))
