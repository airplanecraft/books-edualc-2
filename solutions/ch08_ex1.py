"""Run the installation, Docs query and memory checks.
Book: Chapter 8, section 8.3
Run: python lab.py test all
"""
from pathlib import Path
import subprocess
import sys

end = Path(__file__).resolve().parents[1] / "ch08/end"
subprocess.run([sys.executable, "lab.py", "test", "all"], cwd=end, check=True)
