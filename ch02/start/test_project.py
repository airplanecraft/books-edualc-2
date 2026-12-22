"""Exercise chapter 2 configuration (test_project).
Book: Chapter 2, section 2.1
Run: python lab.py test all
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from project import choose_project, resolve

class Config(TestCase):
    def test_projects(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch("builtins.input", return_value="Docs"):
                self.assertEqual(choose_project(root), "Docs")
            for name in ("Web", "API", "Docs"):
                (root / "project.toml").write_text(f'project="{name}"')
                self.assertEqual(choose_project(root), name)
            for bad in ('project="Wbe"', 'name="Web"', 'project=Web'):
                (root / "project.toml").write_text(bad)
                with self.assertRaisesRegex(ValueError, "project"):
                    choose_project(root)

    def test_layers(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "user").mkdir()
            (root / "user/user.toml").write_text('project="Docs"')
            self.assertEqual(resolve(root, None)[:2], ("Docs", "user.toml"))
            (root / "project.toml").write_text('project="Web"\npermission="write"')
            self.assertEqual(resolve(root, None), ("Web", "project.toml", "read", "write"))
            self.assertEqual(resolve(root, "API")[:2], ("API", "--project"))
