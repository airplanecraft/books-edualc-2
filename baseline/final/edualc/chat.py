"""Chapter 2. Two requests in one process.
Book: Chapter 4, section 4.1
Run: python lab.py test
"""
import sys
from . import gateway
from .console import run


# region: messages
def build_messages(question):
    return [
        {"role": "system",
         "content": "Explain TaskFlow search in one short sentence."},
        {"role": "user", "content": question},
    ]
# endregion


# region: payload
def make_payload(model, messages, tools=None):
    payload = {"model": model, "messages": messages, "stream": False,
            "thinking": {"type": "disabled"}}
    if tools:
        payload["tools"] = tools
    return payload
# endregion


# region: parse
def read_reply(response):
    if "error" in response:
        raise ValueError(response["error"]["message"])
    choices = response.get("choices", [])
    if not choices:
        raise ValueError("No choices returned.")
    message = choices[0]["message"]
    content = message.get("content")
    has_text = isinstance(content, str) and content.strip()
    if message.get("tool_calls") or has_text:
        return message
    raise ValueError("Empty assistant message.")


def text_only(message):
    if isinstance(message, str):
        return message
    if message.get("tool_calls") or not message.get("content"):
        raise ValueError("Expected text in chat mode.")
    return message["content"]
# endregion


# region: reply
def reply(messages, tools, feature=None):
    payload = make_payload(gateway.config()["model"], messages, tools)
    return read_reply(gateway.send(payload, feature=feature or ("probe" if tools else "chat")))
# endregion


# region: dialogue
def dialogue(ask):
    messages = build_messages(input("First question: "))
    first = text_only(ask(messages))
    print(first)
    messages.append({"role": "assistant", "content": first})
    messages.append({"role": "user", "content": input("Follow-up: ")})
    print(text_only(ask(messages)))
# endregion


if __name__ == "__main__":
    run(sys.argv[1:], dialogue, lambda messages: reply(messages, []), make_payload, read_reply)
