"""Save only trusted, tested chapter modules.
Book: Chapter 2, section 2.4
Run: python lab.py save-part in the chapter start directory
"""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def metadata(chapter, files):
    if chapter == "ch01":
        return dict(chapter=chapter, interface="entry-v1", source="start",
                    test="python lab.py test all", result="passed",
                    file="entry.py", sha256=files["entry.py"])
    return dict(chapter=chapter, interface=chapter + "-v1", source="start",
                test="python lab.py test all", result="passed", files=files)


def read_part(folder, chapter, names):
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    wanted = {name: digest(folder / name) for name in names}
    if manifest != metadata(chapter, wanted) or any((folder / f).is_symlink() for f in names):
        raise SystemExit("Wrong version, origin or digest: " + chapter)
    return wanted


def copy_files(root, dest, files):
    for name in files:
        source = root / name
        if not source.resolve().is_relative_to(root.resolve()) or source.is_symlink():
            raise SystemExit("Unexpected source: " + name)
        path = dest / name
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, path)


def dispatch(root, args):
    if not args or args[0] not in ("save-part", "import-part", "clone-lab"):
        return
    base = root.parents[1]
    chapter = root.parent.name
    layout = json.loads((base / "modules.json").read_text(encoding="utf-8"))[chapter]
    if root.name != "start":
        raise SystemExit("Use your own start directory.")
    names = layout["modules"]
    if args == ["clone-lab"]:
        dest = Path(tempfile.mkdtemp(prefix="edualc-"))
        copy_files(base, dest, layout["clone"])
        print(dest / chapter / "start")
        raise SystemExit(0)
    source = root
    if len(args) == 2 and args[0] == "import-part":
        source = Path(args[1]).expanduser().resolve()
        read_part(source, chapter, names)
    elif args != ["save-part"]:
        raise SystemExit("Use save-part, import-part PATH or clone-lab")
    with tempfile.TemporaryDirectory() as temp:
        dest = Path(temp).resolve()
        copy_files(base, dest, layout["clone"])
        lab = dest / chapter / "start"
        copy_files(source, lab, names)
        files = {name: digest(lab / name) for name in names}
        subprocess.run([sys.executable, "lab.py", "test", "all"], cwd=lab, check=True)
        if files != {name: digest(lab / name) for name in names}:
            raise SystemExit("Module changed during test.")
        parts = base / "my-build" / chapter
        index = 1
        while (parts / str(index)).exists():
            index += 1
        folder = parts / str(index)
        folder.mkdir(parents=True)
        copy_files(lab, folder, names)
        data = metadata(chapter, files)
        (folder / "manifest.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
        print(folder)
    raise SystemExit(0)
