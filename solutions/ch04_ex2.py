"""Run the project memory exercise.
Book: Chapter 4, section 4.1
Run: python solutions/ch04_ex2.py
"""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

lab = Path(__file__).resolve().parents[1] / "ch04/end/lab.py"
commands = """/project API
/memory add
yes
/project Web
/memory add
yes
/new
/trace W7/A2
Why W7/A2: missing title?
/memory find login
/context
/memory list
/exit
"""
with TemporaryDirectory() as root:
    output = subprocess.check_output([sys.executable, str(lab), "session"],
                                     input=commands, text=True, cwd=root)
    print(output)
