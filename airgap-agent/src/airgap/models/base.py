"""Unified backend interface so the same task suite runs on local and hosted models."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass
class Message:
    role: str
    content: str


@dataclass
class Completion:
    text: str
    latency_s: float
    prompt_tokens: int | None = None
    completion_tokens: int | None = None

    @property
    def tokens_per_s(self) -> float | None:
        if self.completion_tokens and self.latency_s > 0:
            return self.completion_tokens / self.latency_s
        return None


class ModelBackend(Protocol):
    name: str

    def complete(self, messages: list[Message], **kwargs) -> Completion: ...
