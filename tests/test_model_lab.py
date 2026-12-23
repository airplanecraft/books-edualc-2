"""Rehearse provider boundaries with no network or account.
Book: Chapter 12, section 12.5
Run: python tests/test_model_lab.py
"""
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import model_lab as lab


def reply(name, **args):
    item = {"function": {"name": name, "arguments": json.dumps(args)}}
    return {"choices": [{"message": {"tool_calls": [item]}}]}


def test_metered_proposals():
    with TemporaryDirectory() as temp, patch.object(lab.gateway, "send") as send:
        previous = Path.cwd()
        try:
            os.chdir(temp)
            send.side_effect = [reply("delegate", strategy="parallel", reason="separate files"),
                                reply("propose", filename="cli_view.py", source="cli candidate"),
                                reply("propose", filename="board_view.py", source="board candidate")]
            lab.live()
            assert send.call_count == 3
            assert next(Path(".edualc").glob("*/board.txt")).read_text() == "board candidate"
            assert not Path("board_view.py").exists()
            send.side_effect = [reply("read_rules", project="Web")]
            try:
                lab.live()
            except SystemExit as error:
                assert "did not delegate" in str(error)
            else:
                raise AssertionError("unexpected tool accepted")
            assert send.call_count == 4
        finally:
            os.chdir(previous)


if __name__ == "__main__":
    test_metered_proposals()
