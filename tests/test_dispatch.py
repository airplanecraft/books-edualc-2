"""Verify three offline runs and their independent acceptance checks.
Book: Chapter 12, section 12.6
Run: python tests/test_dispatch.py
"""
import json
import os
from pathlib import Path
import subprocess
import sys


def test_dispatch():
    root = Path(__file__).resolve().parents[1]
    rows = []
    for mode in ('auto', 'serial', 'parallel'):
        path = root / 'dispatch-runs' / mode
        record = json.loads((path / 'result.json').read_text())
        assert record['mode'] == mode
        assert len(set(record['ids'])) == len(record['ids'])
        assert record['after'].splitlines() == ['API PASS', 'Web PASS', 'Docs PASS']
        assert 'board-ready' in record['before']
        assert any(not x['approved'] for x in record['decisions'])
        assert record['api_usd'] == 0
        cached = sum(json.loads((path / (key + '.json')).read_text())['response']['prompt_eval_cached_count']
                     for key in record['ids'])
        assert cached == (821 if mode == 'parallel' else 895)
        rows.append(record)
    assert len({row['base'] for row in rows}) == 1
    result = subprocess.run([sys.executable, 'dispatch.py', 'replay'], cwd=root,
                            env=dict(os.environ, OFFLINE='1'), check=True,
                            text=True, capture_output=True)
    assert result.stdout.count(' PASS') == 3


if __name__ == '__main__':
    test_dispatch()
