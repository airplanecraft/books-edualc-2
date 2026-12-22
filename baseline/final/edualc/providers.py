"""Exercise two protocols through an injected offline transport.
Book: Chapter 12, section 12.3
Run: python -m edualc.providers
"""
import json
from pathlib import Path
from .loop import run
from .protocols import decode_deep, decode_other, encode_deep, encode_other


# region: profiles
PROFILES = {
    "deepseek": ("api.deepseek.com", "DEEPSEEK_API_KEY",
                 encode_deep, decode_deep),
    "other": ("api.anthropic.com", "ANTHROPIC_API_KEY",
              encode_other, decode_other),
}


def adapter(profile, model, secrets, transport, supports_tools=True):
    host, key, encode, decode = PROFILES[profile]

    def reply(messages, tools):
        if tools and not supports_tools:
            return dict(role="assistant",
                        content="Inspect the exercise file yourself.")
        body = encode(model, messages, tools)
        raw = transport(host, secrets[key], body)
        return decode(raw)
    return reply
# endregion


# region: fixture
def fixture(profile):
    def send(host, fake_key, body):
        history = body["messages"]
        if profile == "deepseek":
            if history[-1]["role"] == "tool":
                return {"choices": [{"finish_reason": "stop", "message": {
                    "role": "assistant", "content": "Receipt received."}}]}
            sample = Path(__file__).with_name("probe.json")
            return json.loads(sample.read_text())["response"]
        if history[-1]["content"][0]["type"] == "tool_result":
            return {"stop_reason": "end_turn", "content": [
                {"type": "text", "text": "Receipt received."}]}
        return {"stop_reason": "tool_use", "content": [
            dict(type="tool_use", id="sample-1", name="read_line",
                 input={"key": "line"})]}
    return send
# endregion


def demo():
    for profile in PROFILES:
        key = PROFILES[profile][1]
        reply = adapter(profile, "offline-sample", {key: "fake"}, fixture(profile))
        reason, answer, reads = run("Read the search function.", reply, event=lambda r: None)
        print(f"{profile}: {reason}, reads={reads}, {answer}")


if __name__ == "__main__":
    demo()
