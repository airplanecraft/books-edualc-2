"""Translate the chapter's read-only message subset.
Book: Chapter 12, section 12.1
Run: python test_providers.py
"""
import json


# region: deepseek
def encode_deep(model, messages, tools):
    body = dict(model=model, messages=messages, thinking={"type": "disabled"})
    if tools:
        body["tools"] = tools
    return body


def decode_deep(response):
    choice = response["choices"][0]
    if choice["finish_reason"] not in ("stop", "tool_calls"):
        raise ValueError("Incomplete response.")
    return choice["message"]
# endregion


# region: history
def blocks(message):
    role = message["role"]
    if role == "tool":
        return "user", [{"type": "tool_result",
                         "tool_use_id": message["tool_call_id"],
                         "content": message["content"]}]
    parts = []
    if message.get("content"):
        parts.append({"type": "text", "text": message["content"]})
    for call in message.get("tool_calls", []):
        fn = call["function"]
        args = json.loads(fn["arguments"])
        if not isinstance(args, dict):
            raise ValueError("Expected a JSON object.")
        parts.append(dict(type="tool_use", id=call["id"],
                          name=fn["name"], input=args))
    return role, parts
# endregion


# region: anthropic
def encode_other(model, messages, tools):
    body = dict(model=model, max_tokens=512, messages=[])
    history = body["messages"]
    for message in messages:
        if message["role"] == "system":
            body["system"] = message["content"]
            continue
        role, parts = blocks(message)
        if history and role == history[-1]["role"]:
            history[-1]["content"].extend(parts)
        else:
            history.append(dict(role=role, content=parts))
    if tools:
        body["tools"] = [
            dict(name=f["name"], description=f["description"],
                 input_schema=f["parameters"])
            for f in (tool["function"] for tool in tools)
        ]
    return body


def decode_other(response):
    if response["stop_reason"] not in ("end_turn", "tool_use"):
        raise ValueError("Incomplete response.")
    calls, text = [], []
    for part in response["content"]:
        if part["type"] == "text":
            text.append(part["text"])
        elif part["type"] == "tool_use":
            calls.append(dict(id=part.get("id"), type="function",
                              function=dict(name=part["name"],
                                            arguments=json.dumps(part["input"]))))
        else:
            raise ValueError("Unsupported content block.")
    return dict(role="assistant", content="\n".join(text), tool_calls=calls)
# endregion
