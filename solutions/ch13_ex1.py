"""Compare a chapter snapshot with the bytes recorded at assembly.
Book: Chapter 13, section 13.1
Run: python ch13_ex1.py BUILD_DIRECTORY
"""
from hashlib import sha256
import json
from pathlib import Path
import sys


def differences(build):
    manifest = json.loads((build / "manifest.json").read_text(encoding="utf-8"))
    changed = []
    for name, expected in manifest["installed"].items():
        file = build / "edualc" / name
        if not file.is_file() or sha256(file.read_bytes()).hexdigest() != expected:
            changed.append(name)
    return changed


if __name__ == "__main__":
    result = differences(Path(sys.argv[1]))
    print(result if result else "All listed files match.")
    raise SystemExit(bool(result))
