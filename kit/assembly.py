"""Collect tested, versioned modules and build a wheel without a package index.
Book: Chapter 13, section 13.1
Run: python lab.py assemble --mine
"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from parts import copy_files, digest, read_part

BASE = Path(__file__).resolve().parents[1]
HOME = BASE / "my-build"
TOOLS = BASE / "baseline/final/wheelhouse"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def store(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def current(mode):
    return Path((HOME / ("current-" + mode)).read_text(encoding="utf-8"))


# region: collect
def collect(key, names, mode):
    if mode == "reference":
        folder = BASE / key / "end"
    else:
        revisions = HOME / key
        folders = [p for p in revisions.glob("*")
                   if p.name.isdigit() and p.is_dir()]
        if not folders:
            raise SystemExit("Missing saved part: " + key)
        folder = max(folders, key=lambda p: int(p.name))
        read_part(folder, key, names)
    return folder
# endregion


def assemble(mode):
    layout = load(BASE / "modules.json")
    if set(layout) != {f"ch{i:02}" for i in range(1, 13)}:
        raise SystemExit("Need chapters 1 through 12.")
    HOME.mkdir(exist_ok=True)
    build = Path(tempfile.mkdtemp(prefix=mode + "-", dir=HOME))
    package = build / "edualc"
    shutil.copytree(BASE / "kit/runtime", package, ignore=shutil.ignore_patterns("__pycache__"))
    for name in ("engine.py", "budget.py"):
        shutil.copyfile(BASE / "ch11/end" / name, package / name)
    manifest = {"mode": mode, "id": build.name, "parts": {}}
    for key, info in sorted(layout.items()):
        names = info["modules"]
        folder = collect(key, names, mode)
        if any((package / Path(f).name).exists() for f in names):
            raise SystemExit("Duplicate module: " + key)
        for name in names:
            shutil.copyfile(folder / name, package / Path(name).name)
        files = {name: digest(package / Path(name).name) for name in names}
        origin = str(folder.relative_to(BASE))
        manifest["parts"][key] = dict(origin=origin, files=files)
        print(key, origin, files)
    store(package / "identity.json", manifest)
    manifest["installed"] = {p.name: digest(p) for p in package.iterdir() if p.is_file()}
    store(build / "manifest.json", manifest)
    shutil.copyfile(BASE / "kit/pyproject.toml", build / "pyproject.toml")
    (HOME / ("current-" + mode)).write_text(str(build), encoding="utf-8")
    print(build)
    return build


def build_wheel(mode):
    work = current(mode)
    info = load(work / "manifest.json")
    for name, expected in info["installed"].items():
        if digest(work / "edualc" / name) != expected:
            raise SystemExit("Source changed. Reassemble: " + name)
    backend = next(TOOLS.glob("flit_core-*.whl"))
    program = ("import sys; sys.path.insert(0, sys.argv[1]); "
               "from flit_core.buildapi import build_wheel; print(build_wheel('.'))")
    subprocess.run([sys.executable, "-I", "-c", program, str(backend)], cwd=work, check=True)
    wheel, = work.glob("*.whl")
    info.update(wheel=wheel.name, sha256=digest(wheel))
    store(work / "manifest.json", info)
    print(wheel, info["sha256"])
