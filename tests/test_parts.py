"""Exercise the Chapter 1 handoff using disposable copies.
Book: Chapter 1, section 1.5
Run: python tests/test_parts.py
"""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def run(folder: Path, *args: str, ok: bool = True) -> str:
    result = subprocess.run([sys.executable, "lab.py", *args], cwd=folder,
                            capture_output=True, text=True)
    assert (result.returncode == 0) == ok, (args, result.stdout, result.stderr)
    return result.stdout.strip()


def test_ch01_parts() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        base = Path(temporary)
        chapter = Path(__file__).resolve().parents[1] / "ch01"
        start = base / "ch01" / "start"
        shutil.copytree(chapter / "start", start)
        run(start, "save-part", ok=False)
        shutil.copyfile(chapter / "end" / "entry.py", start / "entry.py")
        (start / ".env").write_text("NOT_A_KEY=sample")
        cloned = Path(run(start, "clone-lab").splitlines()[-1])
        try:
            assert not (cloned / ".env").exists()
            run(cloned, "test", "all")
            saved = Path(run(cloned, "save-part").splitlines()[-1])
            assert {file.name for file in saved.iterdir()} == {"entry.py", "manifest.json"}
            assert "Saved ch01 revision 1" in run(start, "import-part", str(saved))
            assert "Saved ch01 revision 2" in run(start, "save-part")
            (saved / "entry.py").write_text("# changed")
            run(start, "import-part", str(saved), ok=False)
        finally:
            if cloned.name == "start" and cloned.parent.parent.name.startswith("edualc-"):
                shutil.rmtree(cloned.parent.parent)
    print("PASS: unfinished, clone, import, versions, modified source")


if __name__ == "__main__":
    test_ch01_parts()
