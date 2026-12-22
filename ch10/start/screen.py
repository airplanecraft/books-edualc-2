"""Edit input while the sidebar samples Git on a worker thread.
Book: Chapter 10, section 10.2
Run: python lab.py chat
"""
import curses
import hashlib
import queue
import subprocess
import threading
import time
from pathlib import Path

from sidebar import State, git, labels, layout, sample


def fingerprint(state, path):
    data = (Path(path) / "cli_view.py").read_bytes()
    return (path, state.instances[path], state.rows[path][1], hashlib.sha256(data).hexdigest())


def chat(window, root):
    state, replies, stop = State(), queue.Queue(), threading.Event()

    def observe():
        seq = 0
        while not stop.is_set():
            seq += 1
            try:
                rows = sample(root)
            except (OSError, RuntimeError, subprocess.SubprocessError):
                rows = None
            replies.put((seq, rows, time.strftime("%H:%M:%S")))
            stop.wait(.5)

    worker = threading.Thread(target=observe, daemon=True)
    worker.start()
    window.timeout(100)
    draft, cursor, enabled, log = "", 0, True, ["Type /worktrees or /quit"]
    pending, trace = {}, []
    try:
        while True:
            while not replies.empty():
                state.accept(*replies.get_nowait())
            height, width = window.getmaxyx()
            left = layout(width, enabled)
            window.erase()

            def draw(y, x, line, limit):
                if 0 <= y < height and limit > 0:
                    window.addnstr(y, x, str(line), limit)

            for y, line in enumerate(log[-max(1, height-2):]):
                draw(y, 0, line, left-1)
            if left < width:
                status = "STALE" if state.stale else "Worktrees"
                for y, line in enumerate([f"{status} {state.success}", *labels(state)]):
                    draw(y, left, line, width-left-1)
            offset = max(0, cursor - max(0, left-4))
            draw(height-1, 0, "> " + draft[offset:], left-1)
            window.move(height-1, min(width-1, 2+cursor-offset))
            try:
                k = window.get_wch()
            except curses.error:
                continue
            if k in ("\n", "\r", curses.KEY_ENTER):
                cmd, draft, cursor = draft, "", 0
                if cmd == "/quit":
                    break
                if cmd.startswith("/sidebar "):
                    enabled = cmd.endswith(" on")
                elif cmd == "/worktrees":
                    log.extend(labels(state))
                elif cmd == "/worktrees history":
                    log.extend(map(str, state.history))
                elif cmd == "/propose cli":
                    path = str(root.parent / "cli")
                    if path in state.rows and not state.stale:
                        number = str(len(pending)+1)
                        pending[number] = fingerprint(state, path)
                        log.append(f"pending {number}")
                elif cmd == "/diff":
                    for key, value in pending.items():
                        log.extend([key, *map(str, value), "TITLE -> Reviewed"])
                elif cmd.startswith("/approve "):
                    key = cmd.split()[-1]
                    old = pending.get(key)
                    reason = "unknown request"
                    if old:
                        path = old[0]
                        reason = "stale or changed instance"
                        if not state.stale and path in state.rows and fingerprint(state, path) == old:
                            target = Path(path) / "cli_view.py"
                            if git(path, "rev-parse", "HEAD").strip() == old[2]:
                                lines = target.read_text().splitlines(keepends=True)
                                for i, line in enumerate(lines):
                                    if line.startswith("TITLE = "):
                                        lines[i] = 'TITLE = "Reviewed"\n'
                                        target.write_text("".join(lines))
                                        reason = "written"
                                        break
                        del pending[key]
                    trace.append((key, reason))
                    log.append(reason)
                elif cmd == "/trace":
                    log.extend(map(str, trace))
                else:
                    log.append(cmd)
            elif k == curses.KEY_LEFT:
                cursor = max(0, cursor-1)
            elif k == curses.KEY_RIGHT:
                cursor = min(len(draft), cursor+1)
            elif k in (curses.KEY_BACKSPACE, "\x7f", "\b") and cursor:
                draft, cursor = draft[:cursor-1]+draft[cursor:], cursor-1
            elif isinstance(k, str) and k.isprintable():
                draft, cursor = draft[:cursor]+k+draft[cursor:], cursor+1
    finally:
        stop.set()
        worker.join()
