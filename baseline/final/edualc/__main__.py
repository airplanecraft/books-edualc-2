"""Launch the installed assistant.
Book: Chapter 13, section 13.1
Run: python -m edualc --help
"""
import argparse
from pathlib import Path

from . import __version__


# region: entry
def main():
    parser = argparse.ArgumentParser(prog="edualc")
    parser.add_argument("--learn", action="store_true",
                        help="open a learning session")
    parser.add_argument("--live", action="store_true",
                        help="request a live model session")
    parser.add_argument("--version", action="version",
                        version=f"edualc {__version__}")
    parser.add_argument("command", nargs="?", choices=["ask"])
    parser.add_argument("question", nargs="?")
    args = parser.parse_args()
    if args.command == "ask":
        if not args.question or not args.question.strip():
            parser.error("Give one quoted question.")
        from .loop import run, scripted
        if args.live:
            from .chat import reply
            def confirm(results):
                return input("Send these results? [y/N] ").lower() == "y"
            outcome = run(args.question,
                          lambda m, t: reply(m, t, feature="ask"), confirm)
        else:
            outcome = run(args.question, scripted)
        print(*outcome, sep=" | ")
    elif Path("exercise.txt").is_file():
        from .studio import start
        start(live=args.live)
    else:
        from .inspector import learn
        learn(live=args.live)
# endregion


if __name__ == "__main__":
    main()
