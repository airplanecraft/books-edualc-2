"""Verify reviewed exercise files against named unittest cases.
Book: Chapter 9, section 9.2
Run: python -m unittest test_runner
"""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import uuid

from .capture import capture


def version(root):
    digest = hashlib.sha256()
    for path in sorted(Path(root).rglob("*")):
        parts = path.relative_to(root).parts
        if any(name.startswith(".") or name == "__pycache__" for name in parts):
            continue
        if path.is_symlink():
            raise ValueError("Use ordinary files in a dedicated exercise copy.")
        if path.suffix == ".pyc" or not path.is_file():
            continue
        for part in (path.relative_to(root).as_posix().encode(), path.read_bytes()):
            digest.update(len(part).to_bytes(8, "big"))
            digest.update(part)
    return digest.hexdigest()


def verify(root, required, *, timeout=5, limit=65536):
    before = version(root)
    token = uuid.uuid4().hex
    report = dict(run_id=token, version=before, passed=[], failed=[], count=0, clean=False)
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder) / "result.json"
        cache = str(Path(folder) / "cache")
        Path(cache).mkdir()
        env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR") if k in os.environ}
        env.update(PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=cache)
        command = [sys.executable, "-B", "-X", "pycache_prefix=" + cache,
                   str(Path(__file__).with_name("check_worker.py").resolve()),
                   str(target), token, before]
        status, code, output = capture(command, root, env, timeout, limit)
        if target.exists():
            try:
                data = json.loads(target.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                data = {}
            if complete(data) and data.get("run_id") == token and data.get("version") == before:
                report.update(data)
    report.update(status=status, code=code, output=output)
    report["ok"] = allowed(root, required, report, token)
    return report


def complete(r):
    return (isinstance(r, dict) and type(r.get("count")) is int and r["count"] >= 0 and
            type(r.get("clean")) is bool and
            all(isinstance(r.get(name), list) and all(isinstance(i, str) for i in r[name])
                for name in ("passed", "failed")) and len(r["passed"]) <= r["count"])


# region: gate
def allowed(root, required, r, token):
    return bool(complete(r) and required and token and
                r.get("run_id") == token and
                r.get("version") == version(root) and
                r.get("status") == "finished" and
                r.get("code") == 0 and r.get("count", 0) > 0 and
                r.get("clean") and
                not r.get("failed") and set(required) <= set(r.get("passed", [])))


# endregion

def evidence(root, required, report, token=None):
    r = report or {}
    passed = r["passed"] if complete(r) else []
    ok = allowed(root, required, r, token)
    return (f"{'PASS' if ok else 'HOLD'} status={r.get('status')} count={r.get('count', 0)}"
            f" required={list(required)} passed={passed} missing={sorted(set(required)-set(passed))}"
            f" failed={r.get('failed', [])} run={r.get('run_id')} version={r.get('version')}")


def handle(line, state):
    if line == "/verify":
        state["pending_tests"] = version(state["root"])
        return "Review the exercise source and checks. Type /approve-tests to run them."
    if line == "/approve-tests":
        if state.pop("pending_tests", None) != version(state["root"]):
            return "Review the current files with /verify first."
        report = verify(state["root"], state["required"])
        state.update(report=report, expected_run=report["run_id"])
    elif line != "/evidence":
        return None
    return evidence(state["root"], state["required"], state.get("report"), state.get("expected_run"))
