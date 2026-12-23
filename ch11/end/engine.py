"""Coordinate worker proposals and approvals.
Book: Chapter 11, section 11.6
Run: python lab.py demo
"""
import difflib, hashlib, json, os, subprocess, sys
from pathlib import Path
if __package__:
    from . import workers
else:
    import workers
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run(main: Path, commands=None):
    root = main.parent
    store = root / "workers.json"
    drafts = root / "drafts"
    drafts.mkdir(exist_ok=True)
    for role, expr in [('cli', 'ready(project)'), ('board', 'ready(project), waiting(project)')]:
        file = drafts / (role + "_view.py")
        if not file.exists():
            file.write_text(f'from core import ready, waiting\n\nTITLE = "{role.title() if role == "board" else "Ready"}"\n\ndef view(project):\n    return {expr}\n')
    state = json.loads(store.read_text()) if store.exists() else dict(tasks={}, selected="", seq=0, credit=1)
    tasks = state["tasks"]
    def persist():
        tmp = store.with_suffix(".tmp")
        tmp.write_text(json.dumps(state))
        os.replace(tmp, store)
    def queue(task, phase):
        state["seq"] += 1
        task.update(phase=phase, request="W" + str(state["seq"]))
        print(task["role"], phase, task["request"])
    for line in commands if commands is not None else iter(lambda: input("workers> "), "/exit"):
        args = line.strip().split()
        if not args or args[0] == "/exit":
            break
        stop = False
        gate = root/"worker-interrupt"
        try:
            op = args[0]
            role = next((x for x in args[1:] if x in ("board","cli")), state["selected"])
            path = root / role / (role + "_view.py")
            task = tasks.get(role, {})
            if args[:2] == ["/tasks", "add"] and role in ("cli", "board") and not task:
                tasks[role] = dict(role=role, budget="available", phase="new", base=digest(path), inode=path.parent.stat().st_ino,
                                   head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=path.parent,text=True).strip())
                state["selected"] = role
            elif args[:2] == ["/tasks", "run"]:
                cards = [dict(role=r,candidate=(drafts / (r+"_view.py")).read_text()) for r,t in tasks.items() if t["phase"]=="new"]
                for r,pid,source in workers.collect(cards,args[-1]=="parallel"):
                    tasks[r].update(pid=pid, candidate=source)
                    queue(tasks[r],"write")
            elif args[:2] == ["/tasks","select"] and task:
                state["selected"] = role
            elif args[:2] == ["/tasks","cancel"] and task:
                task.update(phase="cancelled", request=None)
            elif op == "/diff":
                print("".join(difflib.unified_diff(path.read_text().splitlines(True),task["candidate"].splitlines(True))),task["phase"],task["request"])
            elif op in ("/approve","/tasks") and (op=="/approve" or args[1:]==["revise"]):
                head=subprocess.check_output(["git","rev-parse","HEAD"],cwd=path.parent,text=True).strip()
                if (path.parent.is_symlink() or path.is_symlink() or path.parent.stat().st_ino!=task["inode"]
                    or digest(path)!=task["base"] or head!=task["head"]):
                    raise ValueError("Baseline changed")
                if gate.exists() and op=="/approve" and (gate.read_text().strip()!=role or len(tasks)!=2):
                    raise ValueError("Wait for both roles; select "+gate.read_text().strip())
                if op=="/tasks" and task["phase"]=="failed":
                    task["candidate"]=(drafts/path.name).read_text()
                    queue(task,"write")
                elif op=="/approve" and args[-1]==task.get("request") and task["phase"]=="write":
                    task["phase"] = "writing"
                    persist()
                    path.write_text(task["candidate"])
                    task["base"]=digest(path)
                    queue(task,"test")
                    stop = gate.exists()
                elif op=="/approve" and args[-1]==task.get("request") and task["phase"]=="test":
                    ok=subprocess.run([sys.executable,"-B","check.py",role],cwd=path.parent).returncode==0
                    task.update(phase="done" if ok else "failed",request=None)
                else:
                    raise ValueError("Stale approval or wrong phase")
            elif op=="/resume":
                for r,t in tasks.items():
                    target = root/r/(r+"_view.py")
                    if t["phase"]=="writing" and target.parent.stat().st_ino==t["inode"]:
                        if target.read_text()==t["candidate"]:
                            t.update(phase="test",base=digest(target))
                        elif digest(target)==t["base"]:
                            t["phase"]="write"
                        else:
                            print(r,"File changed during write")
                    if t["phase"] in ("test","write"):
                        queue(t,t["phase"])
            elif op=="/usage":
                if len(args)==3 and args[1]=="reserve" and role in tasks and state["credit"]:
                    state.update(credit=0,holder=role)
                    task["budget"]="reserved"
                elif args[1:2]==["reserve"] and task and state.get("holder")!=role:
                    task["budget"]="queued"
                elif args[1:2]==["unknown"] and state.get("holder")==role:
                    state["frozen"]=True
                    task["budget"]="unknown"
                print({r:t.get("budget") for r,t in tasks.items()})
                print({k:v for k,v in state.items() if k in ("credit","holder","frozen")})
            elif op=="/context":
                print(role, path.name, "python check.py",role)
            elif op in ("/tasks","/agents"):
                for r,t in tasks.items():
                    print(r,t["phase"],t.get("pid"),t.get("request"))
            else:
                raise ValueError("Unknown command")
        except (KeyError, ValueError, OSError, subprocess.SubprocessError) as error:
            print("Rejected",error)
        persist()
        with (root/"worker-events.jsonl").open("a") as log:
            log.write(json.dumps(dict(command=line, phases={r:t["phase"] for r,t in tasks.items()}))+"\n")
        if stop:
            gate.unlink()
            print("Interrupted after write; restart and /resume")
            break
    return state
