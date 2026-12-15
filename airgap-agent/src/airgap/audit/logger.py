"""Append-only, hash-chained audit log (JSON Lines).

Each record stores the SHA-256 of the previous record, so any edit, deletion or
reordering breaks verification. Tamper-*evident*, not tamper-proof: ship the head
hash to a separate system for stronger guarantees.
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

GENESIS = "0" * 64


def _digest(prev: str, body: dict) -> str:
    payload = json.dumps(body, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256((prev + payload).encode()).hexdigest()


class AuditLog:
    def __init__(self, path: str | Path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._head = GENESIS
        if self.path.exists():
            ok, last = self.verify(self.path)
            if not ok:
                raise ValueError("Existing audit log failed verification")
            self._head = last

    def append(self, event: str, **fields) -> str:
        body = {"ts": time.time(), "event": event, **fields}
        h = _digest(self._head, body)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"prev": self._head, "hash": h, "body": body}) + "\n")
        self._head = h
        return h

    @staticmethod
    def verify(path: str | Path) -> tuple[bool, str]:
        prev = GENESIS
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            if rec["prev"] != prev or rec["hash"] != _digest(prev, rec["body"]):
                return False, prev
            prev = rec["hash"]
        return True, prev
