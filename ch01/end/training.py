"""Keep tested chapter work separate from the supplied examples.
Book: Chapter 1, section 1.5
Run: python lab.py save-part
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

FILES = ("entry.py", "messages.py", "lab.py", "training.py", "workshop.py", "views.py",
         "test_lab.py", "edualc/__main__.py", "edualc/__init__.py")


def copy_lab(root: Path, destination: Path) -> None:
    for name in FILES:
        source = root / name
        if not source.resolve().is_relative_to(root) or source.is_symlink():
            raise SystemExit(f"Unexpected source: {name}")
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)


def manifest(code: bytes) -> dict[str, str]:
    return {"chapter": "ch01", "interface": "entry-v1", "source": "start",
            "test": "python lab.py test all", "result": "passed",
            "file": "entry.py", "sha256": hashlib.sha256(code).hexdigest()}


def verify(root: Path, code: bytes) -> None:
    # Run only the current chapter's tests, never a test runner from the import.
    with tempfile.TemporaryDirectory() as temporary:
        practice = Path(temporary) / "ch01" / "start"
        copy_lab(root, practice)
        (practice / "entry.py").write_bytes(code)
        result = subprocess.run([sys.executable, "lab.py", "test", "all"],
                                cwd=practice, capture_output=True, text=True)
        if result.returncode:
            raise SystemExit("Not saved. Run python lab.py test all in start first.")


def save(root: Path, code: bytes) -> None:
    verify(root, code)
    parts = root.parent.parent / "my-build" / "ch01"
    revision = 1
    while (parts / str(revision)).exists():
        revision += 1
    folder = parts / str(revision)
    folder.mkdir(parents=True)
    (folder / "entry.py").write_bytes(code)
    data = json.dumps(manifest(code), indent=2)
    (folder / "manifest.json").write_text(data + "\n", encoding="utf-8")
    print(f"Saved ch01 revision {revision}")
    print(folder)


def dispatch(root: Path, args: list[str]) -> bool:
    if not args or args[0] not in ("clone-lab", "save-part", "import-part"):
        return False
    root = root.resolve()
    if len(args) == 1 and args[0] == "clone-lab":
        destination = Path(tempfile.mkdtemp(prefix="edualc-")) / "ch01" / root.name
        copy_lab(root, destination)
        print(destination)
        return True
    if root.name != "start" or root.parent.name != "ch01":
        raise SystemExit("Save your own work from ch01/start.")
    if args == ["save-part"]:
        save(root, (root / "entry.py").read_bytes())
    elif args[0] == "import-part" and len(args) == 2:
        folder = Path(args[1]).expanduser()
        code = (folder / "entry.py").read_bytes()
        metadata = (folder / "manifest.json").read_text(encoding="utf-8")
        if json.loads(metadata) != manifest(code):
            raise SystemExit("Source or chapter mismatch. Check the saved revision.")
        save(root, code)
    else:
        raise SystemExit("Use save-part, clone-lab or import-part PATH.")
    return True
