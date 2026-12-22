"""Check plugin registration.
Book: Chapter 8, section 8.3
Run: python lab.py test all
"""
from pathlib import Path
import subprocess
import sys
import unittest


class PluginTest(unittest.TestCase):
    def test_collision(self):
        path = Path(__file__).resolve().parents[1] / "solutions/ch08_ex2.py"
        subprocess.run([sys.executable, str(path)], check=True)

    def test_docs(self):
        path = Path(__file__).resolve().parents[1] / "solutions/ch08_ex1.py"
        subprocess.run([sys.executable, str(path)], check=True)

    def test_handshake_rollback(self):
        import tempfile

        end = Path(__file__).resolve().parents[1] / "ch08/end"
        code = """
import asyncio
import shutil
import sys
from pathlib import Path
from lab import connect, plugin

async def check(directory):
    registry = {"skill:base": "original"}
    plugin.install(Path("team-kit"), directory)
    shutil.copyfile("broken_service.py", directory / "server.py")
    try:
        await plugin.enable(directory, registry, connect)
    except Exception:
        assert registry == {"skill:base": "original"}
    else:
        raise AssertionError("broken handshake accepted")
    shutil.copyfile("team-kit/server.py", directory / "server.py")
    handle = await plugin.enable(directory, registry, connect)
    assert "tool:rules" in registry
    await handle.aclose()
    assert registry == {"skill:base": "original"}

asyncio.run(check(Path(sys.argv[1])))
"""
        with tempfile.TemporaryDirectory() as root:
            subprocess.run([sys.executable, "-c", code, str(Path(root) / "kit")],
                           cwd=end, check=True, timeout=30)
