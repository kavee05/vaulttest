"""Client for a language model served by Ollama on THIS machine only."""
from __future__ import annotations

import json
import time
import urllib.request
from urllib.parse import urlparse

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
DEFAULT_HOST = "http://localhost:11434"


class NotLocalError(RuntimeError):
    pass


def check_local(host: str) -> None:
    if urlparse(host).hostname not in LOCAL_HOSTS:
        raise NotLocalError(f"Refusing model host {host!r}: VaultTest only uses a model on this machine.")


def chat_json(model: str, system: str, user: str, host: str = DEFAULT_HOST,
              temperature: float = 0.0, timeout: int = 300, num_predict: int = 1200) -> tuple[dict, float]:
    """Ask the model for a JSON object. Returns (object, seconds)."""
    check_local(host)
    body = {
        "model": model,
        "stream": False,
        "format": "json",
        "options": {"temperature": temperature, "num_ctx": 8192, "seed": 7, "num_predict": num_predict},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
    }
    req = urllib.request.Request(host + "/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=timeout) as r:
        out = json.loads(r.read().decode())
    secs = time.time() - t0
    text = out["message"]["content"]
    try:
        return json.loads(text), secs
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        return json.loads(text[start:end + 1]), secs
