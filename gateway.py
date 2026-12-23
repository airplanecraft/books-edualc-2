"""Route cloud requests through the original gateway and meter local inference.
Book: Chapter 12, section 12.5
Run: python compare.py record
"""
import json
import os
from http.client import HTTPConnection
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from time import monotonic_ns
from baseline.final.edualc import gateway as cloud

LOCAL = "qwen3:4b"
lock = Lock()


def local(payload, feature):
    if os.environ.get("OFFLINE") == "1" or payload["model"] != LOCAL:
        raise RuntimeError("Live local inference disabled")
    connection = HTTPConnection("127.0.0.1", 11434, timeout=120)
    start = monotonic_ns()
    stamp = datetime.now(timezone.utc).isoformat()
    try:
        connection.request("POST", "/api/chat", json.dumps(payload), {"Content-Type": "application/json"})
        response = connection.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Local service returned {response.status}")
        result = json.loads(response.read())
    finally:
        connection.close()
    usage = dict(user="local", feature=feature, model=result["model"], at=stamp,
                 input=result["prompt_eval_count"], output=result["eval_count"],
                 start_ns=start, end_ns=monotonic_ns(), api_usd=0)
    with lock:
        path = Path(".edualc/usage.jsonl")
        path.parent.mkdir(exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            print(json.dumps(usage), file=f)
    return dict(request=payload, response=result, usage=usage)
