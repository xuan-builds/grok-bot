#!/usr/bin/env python3
"""Grok (xAI) API wrapper — stdlib only.

Reads GROK_API_KEY from .env in this directory (or the GROK_API_KEY env var).
Usage:
    python3 grok.py "你好"                  # one-shot chat
    python3 grok.py --model grok-4 "问题"    # pick a model

Default model: grok-3-mini (cheap, fast helper). Override with GROK_MODEL.
NOTE: no key has been obtained yet (xAI console login is blocked by Google's
temporary sign-in limit). Until the key lands in .env, calls fail gracefully
with no_api_key instead of crashing.
"""
import argparse
import json
import os
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BASE_URL = "https://api.x.ai/v1/chat/completions"
DEFAULT_MODEL = "grok-3-mini"


def load_key():
    key = os.environ.get("GROK_API_KEY")
    if key:
        return key.strip()
    env_path = os.path.join(HERE, ".env")
    if os.path.exists(env_path):
        with open(env_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("GROK_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def chat(prompt, model=None, timeout=180):
    key = load_key()
    if not key:
        return {"ok": False, "error": "no_api_key",
                "hint": "GROK_API_KEY 未设置。等 xAI API Key 拿到后写入 grok-bot/.env 再试。"}
    model = model or os.environ.get("GROK_MODEL", DEFAULT_MODEL)
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }).encode("utf-8")
    req = urllib.request.Request(
        BASE_URL, data=body,
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {key}"},
        method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return {"ok": False, "error": "http_%s" % e.code,
                "hint": e.read().decode("utf-8", "ignore")[:300]}
    except Exception as e:  # network etc.
        return {"ok": False, "error": "request_failed", "hint": str(e)}
    try:
        text = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        return {"ok": False, "error": "bad_response", "hint": json.dumps(data)[:300]}
    return {"ok": True, "model": model, "text": text}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Grok (xAI) one-shot chat")
    parser.add_argument("prompt", nargs="+", help="要问的问题")
    parser.add_argument("--model", default=None, help="模型, 默认 grok-3-mini")
    args = parser.parse_args()
    print(json.dumps(chat(" ".join(args.prompt), model=args.model),
                     ensure_ascii=False, indent=2))
