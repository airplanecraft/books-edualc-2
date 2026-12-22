"""Resolve the exercise settings in an isolated directory.
Book: Chapter 2, section 2.3
Run: python solutions/ch02_ex2.py
"""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ch02/end"))
from project import resolve

with TemporaryDirectory() as folder:
    root = Path(folder)
    (root / "user").mkdir()
    (root / "user/user.toml").write_text('permission = "read"')
    (root / "project.toml").write_text('project = "API"\npermission = "write"')
    name, source, user, project = resolve(root, None)
    effective = "write" if user == project == "write" else "read"
    print(name, source, f"user={user} project={project} effective={effective}")
