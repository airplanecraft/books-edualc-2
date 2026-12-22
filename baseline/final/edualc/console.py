"""Reader-facing transport selection. Only --live enables a network call.
Book: Chapter 4, section 4.3
Run: python lab.py test
"""
import json
from pathlib import Path


def recording():
    path = Path(__file__).with_name("recording.json")
    if not path.exists():
        raise ValueError("Recording unavailable.")
    return json.loads(path.read_text(encoding="utf-8"))["turns"]


def run(args, dialogue, reply, make_payload, read_reply):
    from . import gateway
    try:
        if args == ["--live"]:
            ask = reply
        elif args == ["--replay"]:
            turns = iter(recording())
            def ask(messages):
                turn = next(turns)
                request = turn["request"]
                expected = make_payload(request["model"], messages)
                if "max_tokens" in request:
                    expected["max_tokens"] = gateway.MAX_OUTPUT
                if expected != request:
                    raise ValueError("Recording mismatch. No request sent.")
                print("Recorded request:", json.dumps(request, ensure_ascii=False))
                response = turn["response"]
                answer = read_reply(response)
                usage = response.get("usage") or {}
                print("Model:", response.get("model", "unknown"))
                print(f"Input: {usage.get('prompt_tokens', 'unknown')}  "
                      f"Output: {usage.get('completion_tokens', 'unknown')}  "
                      f"Total: {usage.get('total_tokens', 'unknown')}")
                return answer
        elif not args:
            def ask(messages):
                return "Local example reply."
        else:
            raise ValueError("Choose --replay or --live.")
        dialogue(ask)
    except (ValueError, EOFError) as error:
        raise SystemExit(str(error))
