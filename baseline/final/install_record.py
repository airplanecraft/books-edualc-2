"""Verify the local wheel and the distribution installed from it.
Book: Chapter 13, section 13.2
Run: python lab.py export-install
"""
import hashlib
import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

PROBE = """
import edualc, importlib.metadata as md, json, pathlib, sys, sysconfig
dist = md.distribution("edualc")
print(json.dumps([dist.version, edualc.__file__, sysconfig.get_path("scripts"),
                  sys.prefix, json.loads(dist.read_text("direct_url.json"))]))
"""


def inspect(python, wheel):
    python = Path(python).expanduser().absolute()
    wheel = Path(wheel).expanduser().resolve(strict=True)
    digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
    with TemporaryDirectory() as external:
        result = subprocess.run([str(python), "-I", "-c", PROBE], cwd=external,
                                capture_output=True, text=True, check=True, timeout=10)
        version, module, scripts, prefix, origin = json.loads(result.stdout)
        command = Path(scripts) / ("edualc.exe" if os.name == "nt" else "edualc")
        if not Path(module).resolve().is_relative_to(Path(prefix).resolve()):
            raise ValueError("Imported module is outside the install environment.")
        hashes = origin.get("archive_info", {}).get("hashes", {})
        if hashes.get("sha256") != digest or version != "1.0.0":
            raise ValueError("Wheel digest or installed version differs.")
        output = subprocess.check_output([str(command), "--version"], cwd=external,
                                         timeout=10, text=True)
        if output.strip() != "edualc " + version:
            raise ValueError("Entry point reports a different version.")
    return dict(python=str(python), wheel=str(wheel), sha256=digest, version=version,
                module=module, command=str(command))


def validate(path):
    try:
        record = json.loads(Path(path).expanduser().read_text(encoding="utf-8"))
        current = inspect(record["python"], record["wheel"])
        if current != record:
            raise ValueError("Installation changed since export.")
        return current["command"]
    except (OSError, KeyError, TypeError, ValueError, subprocess.SubprocessError) as exc:
        raise ValueError(f"Invalid install record: {exc}") from exc
