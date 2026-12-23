"""Verify the wheel, create an isolated environment and check the installed files.
Book: Chapter 13, section 13.2
Run: python lab.py install-check --mine
"""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import venv


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect(work):
    info = json.loads((work / "manifest.json").read_text(encoding="utf-8"))
    wheel = work / info["wheel"]
    if wheel.parent != work or wheel.is_symlink() or sha(wheel) != info["sha256"]:
        raise SystemExit("Wheel mismatch")
    return info, wheel


def python_at(env):
    return env / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


# region: verify
def verify(work, env):
    info, _ = inspect(work)
    python = python_at(env)
    cmd = [str(python), "-I", "-c", "import edualc; print(edualc.__file__)"]
    location = subprocess.check_output(cmd, text=True, cwd=env).strip()
    package = Path(location).resolve().parent
    if not package.is_relative_to(env.resolve()):
        raise SystemExit("Unexpected import path")
    actual = {p.name: sha(p) for p in package.iterdir() if p.is_file()}
    if actual != info["installed"]:
        raise SystemExit("Installed files do not match the assembled source")
    print("Python:", python, "\nPackage:", package)
    return python
# endregion


def install(work):
    info, wheel = inspect(work)
    env = Path(tempfile.mkdtemp(prefix="edualc-installed-"))
    venv.create(env, with_pip=True)
    python = python_at(env)
    subprocess.run([str(python), "-I", "-m", "pip", "--isolated", "install",
                    "--no-index", "--no-deps", str(wheel)], check=True, cwd=env)
    verify(work, env)
    print("Build:", info["id"], info["sha256"])
    (work / "environment.txt").write_text(str(env), encoding="utf-8")
    return env


def installed(work):
    env = Path((work / "environment.txt").read_text(encoding="utf-8"))
    return verify(work, env)
