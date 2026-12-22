"""Confirm and meter one personal DeepSeek session, using only the standard library.
Book: Chapter 2, section 2.3
Run: python lab.py check-config
"""
import json
import os
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from http.client import HTTPSConnection
from pathlib import Path

# USD per million tokens, peak cache-miss and output prices checked 2026-12-22.
# https://api-docs.deepseek.com/quick_start/pricing
MODEL = "deepseek-flash"
HOST = "api.deepseek.com"
MAX_OUTPUT = 512
RESERVE = Decimal("0.0105")  # Allow 32,768 input tokens and 512 output tokens.
spent = Decimal("0")
blocked = False


def config() -> dict:
    fields = {}
    path = Path(".env")
    if path.is_file() and not path.is_symlink():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            name, _, value = line.partition("=")
            fields[name.strip()] = value.strip()
    try:
        limit = Decimal(fields.get("EDUALC_MAX_COST_USD", "0"))
    except InvalidOperation:
        limit = Decimal("0")
    if not limit.is_finite() or limit <= 0:
        limit = Decimal("0")
    return {"model": fields.get("EDUALC_MODEL", ""), "limit": limit,
            "key": fields.get("DEEPSEEK_API_KEY", "")}


def check() -> bool:
    settings = config()
    valid = bool(settings["key"] and settings["model"] == MODEL and settings["limit"] > 0)
    print("Local settings OK. No request sent." if valid else
          "Check .env: DEEPSEEK_API_KEY, EDUALC_MODEL, EDUALC_MAX_COST_USD.")
    return valid


def _post(body: bytes, key: str) -> dict:
    connection = HTTPSConnection(HOST, timeout=45)
    try:
        connection.request("POST", "/chat/completions", body, {
            "Content-Type": "application/json", "Authorization": "Bearer " + key})
        response = connection.getresponse()
        if response.status != 200:
            return {"error": {"message": f"HTTP {response.status}"}}
        return json.loads(response.read())
    finally:
        connection.close()


def error(message: str) -> dict:
    return {"error": {"message": message}}


def send(payload: dict, feature: str = "chat") -> dict:
    global spent, blocked
    settings = config()
    if os.environ.get("OFFLINE") == "1" or blocked:
        return error("Offline or previous cost unknown. No request sent.")
    if not check() or payload.get("model") != MODEL:
        return error("Invalid settings. No request sent.")
    if spent + RESERVE > settings["limit"]:
        return error("Insufficient session budget. No request sent.")
    request = dict(payload, max_tokens=MAX_OUTPUT, stream=False, thinking={"type": "disabled"})
    body = json.dumps(request, ensure_ascii=False).encode()
    if len(body) > 8192 or settings["key"] in body.decode():
        return error("Oversized or sensitive payload. No request sent.")
    print(f"live | {HOST} | {MODEL} | cap USD {settings['limit']} | reserve USD {RESERVE}")
    print(body.decode())
    try:
        approved = input("Send these practice data? Type yes: ") == "yes"
    except EOFError:
        approved = False
    if not approved:
        return error("Cancelled. No request sent.")
    log = Path(".edualc/usage.jsonl")
    log.parent.mkdir(exist_ok=True)
    blocked = True
    with log.open("a", encoding="utf-8") as ledger:
        try:
            reply = _post(body, settings["key"])
        except Exception:
            reply = error("Transport failure. Check usage before trying again.")
        usage = reply.get("usage") or {}
        prompt = usage.get("prompt_tokens")
        completion = usage.get("completion_tokens")
        cost = None
        if type(prompt) is int and type(completion) is int and min(prompt, completion) >= 0:
            cost = (Decimal("0.30") * prompt + Decimal("1.20") * completion) / 1000000
            spent += cost
            blocked = cost > RESERVE
        record = {"at": datetime.now(timezone.utc).isoformat(), "user": "local",
                  "source": "live", "feature": feature, "task": os.getpid(), "model": MODEL,
                  "input": prompt, "output": completion, "peak_usd": str(cost) if cost is not None else None}
        ledger.write(json.dumps(record) + "\n")
        print("Usage:", prompt, completion, "Peak USD estimate:", cost)
    return reply
