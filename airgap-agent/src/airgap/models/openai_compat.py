"""Backend for any OpenAI-compatible server: vLLM, Ollama (/v1), llama.cpp server.

Stdlib only. Local mode refuses to talk to public hosts, so a misconfigured URL
cannot silently leak prompts outside the isolated network.
"""
from __future__ import annotations

import ipaddress
import json
import socket
import time
import urllib.request
from urllib.parse import urlparse

from .base import Completion, Message


class EgressBlocked(RuntimeError):
    pass


def is_local_host(host: str) -> bool:
    """True for loopback, private ranges, and single-label names (compose service names)."""
    if host in ("localhost",):
        return True
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        if "." not in host:  # e.g. "ollama", "vllm" inside a compose network
            return True
        try:
            ip = ipaddress.ip_address(socket.gethostbyname(host))
        except OSError:
            return False
    return ip.is_loopback or ip.is_private


class OpenAICompatBackend:
    def __init__(self, base_url: str, model: str, api_key: str | None = None,
                 allow_remote: bool = False, timeout: float = 120.0):
        host = urlparse(base_url).hostname or ""
        if not allow_remote and not is_local_host(host):
            raise EgressBlocked(
                f"{host!r} is not a local/private host. Pass allow_remote=True only in the "
                "connected staging environment (hosted baseline)."
            )
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.timeout = timeout
        self.name = f"{'hosted' if allow_remote else 'local'}:{model}"

    def complete(self, messages: list[Message], temperature: float = 0.0,
                 max_tokens: int = 512, **extra) -> Completion:
        body = {
            "model": self.model,
            "messages": [m.__dict__ for m in messages],
            "temperature": temperature,
            "max_tokens": max_tokens,
            **extra,  # e.g. response_format / guided_json for constrained decoding
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        req = urllib.request.Request(f"{self.base_url}/chat/completions",
                                     data=json.dumps(body).encode(), headers=headers)
        t0 = time.perf_counter()
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.load(resp)
        dt = time.perf_counter() - t0
        usage = data.get("usage") or {}
        return Completion(
            text=data["choices"][0]["message"]["content"],
            latency_s=dt,
            prompt_tokens=usage.get("prompt_tokens"),
            completion_tokens=usage.get("completion_tokens"),
        )
