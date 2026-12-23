"""Reserve a single shared credit before dispatch.
Book: Chapter 11, section 11.5
Run: python lab.py test all
"""


def show_usage(state, role, args):
    tasks = state["tasks"]
    task = tasks.get(role, {})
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
