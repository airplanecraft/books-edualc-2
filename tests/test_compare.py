"""Test that a recorded edit cannot introduce extra actions.
Book: Chapter 12, section 12.5
Run: python -m pytest tests/test_compare.py
"""
from pathlib import Path
import sys
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compare import validate
from factory import view_source


def test_scope():
    for role in ("cli", "board"):
        source = view_source(role, True)
        assert validate(role, source) == source
        with pytest.raises(ValueError):
            validate(role, source + "print('extra action')")
        with pytest.raises(ValueError):
            validate(role, source.replace("ready(project)", 'ready("Web")'))


def test_reject_and_resubmit(tmp_path, monkeypatch):
    from compare import rejected, replay
    import importlib.util
    root = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(root/"ch11/end"))
    spec = importlib.util.spec_from_file_location("review_engine", root/"ch11/end/engine.py")
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    from factory import init
    main = init(tmp_path, "pair", "integration")
    target = main.parent/"board/board_view.py"
    draft = main.parent/"drafts/board_view.py"
    draft.parent.mkdir()
    draft.write_text(rejected())
    old = target.read_bytes()
    def step(*commands):
        return engine.run(main, commands)["tasks"]["board"]
    task = step("/tasks add board", "/tasks run serial")
    stale = task["request"]
    assert step("/reject "+stale)["phase"] == "rejected"
    assert target.read_bytes() == old
    draft.write_text(replay()["parallel","board"])
    task = step("/tasks resubmit", "/approve "+stale)
    assert task["request"] != stale and task["phase"] == "write"
    assert target.read_bytes() == old


def test_same_inputs_and_failed_proposal():
    from compare import HERE, rejected, replay
    first = replay(HERE / "first-attempt.json", True)
    assert len(first) == 2
    with pytest.raises(ValueError):
        validate("board", rejected())
    final = replay()
    for role in ("cli", "board"):
        assert final["serial", role] == final["parallel", role]
