#!/usr/bin/env python3
"""Ask Grok (xAI API) a question. Stdlib only, Python 3.9+.

Usage:  grok.py "your prompt"      (or pipe text on stdin)
Key:    env XAI_API_KEY, or the file ~/.config/claude-grok/key (chmod 600).
Model:  env GROK_MODEL, else the first model the API lists for your key.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

BASE_URL = "https://api.x.ai/v1"
KEY_FILE = os.path.expanduser("~/.config/claude-grok/key")
TIMEOUT_SECONDS = 300


def load_key():
    key = os.environ.get("XAI_API_KEY", "").strip()
    if not key and os.path.exists(KEY_FILE):
        with open(KEY_FILE) as handle:
            key = handle.read().strip()
    if not key:
        raise SystemExit(
            "No xAI key. Set XAI_API_KEY or put the key in " + KEY_FILE
        )
    return key


def call(path, key, payload=None):
    request = urllib.request.Request(
        BASE_URL + path,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "User-Agent": "claude-grok-duo/1.0",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            return json.load(response)
    except urllib.error.HTTPError as err:
        detail = err.read().decode(errors="replace")[:500]
        raise SystemExit("xAI API error %s: %s" % (err.code, detail))
    except urllib.error.URLError as err:
        raise SystemExit("Network error: %s" % err.reason)


def pick_model(key):
    chosen = os.environ.get("GROK_MODEL", "").strip()
    if chosen:
        return chosen
    models = [m["id"] for m in call("/models", key).get("data", [])]
    # Plain chat models are named grok-<major>.<minor>; this skips the
    # imagine (image/video), multi-agent and dated variants.
    chat = [m for m in models if re.fullmatch(r"grok-\d+(\.\d+)?", m)]
    if not chat:
        raise SystemExit("No grok chat models available for this key.")
    return max(chat, key=lambda m: tuple(int(p) for p in m[5:].split(".")))


def chat(messages):
    """Send a full message history (list of role/content dicts); return the reply."""
    key = load_key()
    body = call(
        "/chat/completions",
        key,
        {"model": pick_model(key), "messages": messages},
    )
    return body["choices"][0]["message"]["content"]


def ask(prompt, system=None):
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    return chat(messages)


if __name__ == "__main__":
    text = " ".join(sys.argv[1:]) or sys.stdin.read()
    if not text.strip():
        raise SystemExit(__doc__)
    print(ask(text))
