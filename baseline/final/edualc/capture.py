"""Limit the time and output of one reviewed Python process.
Book: Chapter 9, section 9.2
Run: python -m unittest test_runner
"""
import queue
import subprocess
import threading
import time


def capture(command, root, env, timeout, limit):
    proc = subprocess.Popen(command, cwd=root, env=env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    chunks = queue.Queue(maxsize=2)
    stop = threading.Event()

    def read():
        with proc.stdout as pipe:
            while not stop.is_set():
                chunk = pipe.read1(4096)
                while not stop.is_set():
                    try:
                        chunks.put(chunk, timeout=.05)
                        break
                    except queue.Full:
                        continue
                if not chunk:
                    return

    threading.Thread(target=read, daemon=True).start()
    output = bytearray()
    deadline = time.monotonic() + timeout
    status = "finished"
    try:
        while True:
            chunk = chunks.get(timeout=max(0, deadline - time.monotonic()))
            if time.monotonic() >= deadline:
                raise queue.Empty
            if not chunk:
                proc.wait(timeout=max(0, deadline - time.monotonic()))
                break
            available = limit - len(output)
            output.extend(chunk[:available])
            if len(chunk) > available:
                status = "output limit"
                break
    except (queue.Empty, subprocess.TimeoutExpired):
        status = "timeout"
    finally:
        stop.set()
        if proc.poll() is None:
            proc.kill()
        proc.wait()
    return status, proc.returncode, output.decode(errors="replace")
