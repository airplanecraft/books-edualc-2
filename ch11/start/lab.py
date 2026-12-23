"""Coordinate two local TaskFlow workers.
Book: Chapter 11, section 11.4
Run: python lab.py demo
"""

if __name__ == "__main__":
    import sys as _sys
    from pathlib import Path as _Path
    if _sys.argv[1:2] in (["save-part"], ["import-part"], ["clone-lab"]):
        _here = _Path(__file__).resolve().parent
        _sys.path.insert(0, str(_here.parents[1]))
        from parts import dispatch as _parts
        _parts(_here, _sys.argv[1:])
import sys
from pathlib import Path
from engine import run
from workers import collect
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[1]))
from factory import init, bound


def main():
    args=sys.argv[1:]
    if args[:1]==["check-start"]:
        print("Python",sys.version.split()[0],here)
    elif args[:1]==["compare-plan"]:
        print("Shared function: serial. Separate view files: parallel.")
    elif args[:1] in (["probe"],["test"]):
        cards=[dict(role=r,candidate=r) for r in ("cli","board")]
        rows=collect(cards,True)
        assert {r for r,p,s in rows if r==s}=={"cli","board"} and len({p for r,p,s in rows})==2
        print("PASS queue",[(r,p) for r,p,s in rows])
    elif args[:1]==["init"]:
        run(init(here,"pair"),[])
    elif args[:1]==["draft"] and args[-1] in ("cli","board"):
        tree=bound(here)
        run(tree,[])
        print(tree.parent/"drafts"/(args[-1]+"_view.py"))
    elif args[:2]==["interrupt","pair"]:
        tree=bound(here)
        first=args[args.index("--first")+1] if "--first" in args else "cli"
        assert first in ("cli","board")
        (tree.parent/"worker-interrupt").write_text(first)
        print("Ready: approve only",first)
    elif args[:1] in (["sample"],["demo"]):
        main_tree=init(here,"pair")
        first=args[args.index("--first")+1] if "--first" in args else "cli"
        other="board" if first=="cli" else "cli"
        state=run(main_tree,["/tasks add "+first,"/tasks add "+other,"/tasks run parallel"])
        def approve(role):
            current=run(main_tree,["/tasks select "+role])
            return run(main_tree,["/approve "+current["tasks"][role]["request"]])
        approve(first)
        if args[0]=="demo":
            approve(first)
            approve(other)
            approve(other)
            run(main_tree,["/tasks"])
    else:
        run(bound(here))


if __name__=="__main__":
    main()
