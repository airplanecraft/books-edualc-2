"""Check the chapter entry, repairs, and task lists.
Book: Chapter 1, section 1.5
Run: python lab.py test all
"""
import tempfile
import unittest
from pathlib import Path

from entry import select_target
from workshop import Session, prepare


class EntryTests(unittest.TestCase):
    def test_uses_bound_target(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            binding = Path(folder) / "binding"
            target = prepare(binding, "search", Path(folder))
            self.assertEqual(select_target(binding), target)
            binding.write_text(folder)
            with self.assertRaises(ValueError):
                select_target(binding)


class ApprovalTests(unittest.TestCase):
    def test_practice_bytes_are_identical_across_platforms(self) -> None:
        from workshop import BROKEN
        with tempfile.TemporaryDirectory() as folder:
            root = prepare(Path(folder) / "binding", "search", Path(folder))
            self.assertEqual((root / "search.py").read_bytes(), BROKEN.encode())

    def test_separate_permissions(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            binding = Path(folder) / "binding"
            root = prepare(binding, "independent", Path(folder))
            session = Session(root)
            before = (root / "search.py").read_text()
            session.run("/reject")
            self.assertIn("No request", session.run("/approve"))
            self.assertEqual(before, (root / "search.py").read_text())
            session.run("/propose")
            self.assertIn("untested", session.run("/approve"))
            self.assertIn("No test", session.run("/approve-tests"))
            session.run("/verify")
            self.assertIn("PASS", session.run("/approve-tests"))

    def test_changed_source_expires(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = prepare(Path(folder) / "binding", "search", Path(folder))
            session = Session(root)
            path = root / "search.py"
            changed = path.read_text() + "# edited\n"
            path.write_text(changed)
            self.assertIn("Expired", session.run("/approve"))
            self.assertEqual(path.read_text(), changed)

    def test_changed_test_expires_and_unfamiliar_checker_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            root = prepare(Path(folder) / "binding", "search", Path(folder))
            session = Session(root)
            session.run("/verify")
            (root / "check.py").write_text("raise RuntimeError('unexpected')\n")
            self.assertIn("Expired", session.run("/approve-tests"))
            session.run("/verify")
            self.assertIn("Refused", session.run("/approve-tests"))

    def test_unmarked_directory_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                Session(Path(folder))


class ViewTests(unittest.TestCase):
    def test_finish_affects_only_web(self) -> None:
        from views import TASKS, groups
        tasks = [row.copy() for row in TASKS]
        self.assertEqual([r[1] for r in groups(tasks, "Web")[1]], ["T5"])
        original = groups(tasks, "API")
        tasks[0][3] = "done"
        self.assertEqual([r[1] for r in groups(tasks, "Web")[1]], ["T8"])
        self.assertEqual(groups(tasks, "API"), original)
        self.assertEqual(groups(tasks, "Docs"), ([], [], []))
        with self.assertRaises(ValueError):
            groups(tasks, "Unknown")
