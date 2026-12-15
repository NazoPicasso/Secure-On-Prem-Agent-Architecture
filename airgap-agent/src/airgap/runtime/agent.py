"""Minimal hand-rolled agent loop (baseline for comparison with LangGraph).

The model replies with JSON: {"tool": "...", "args": {...}} or {"final": "..."}.
Every step is policy-checked and written to the audit log.
"""
from __future__ import annotations

import json
from typing import Callable

from airgap.audit.logger import AuditLog
from airgap.guardrails.injection import SYSTEM_RULES, scan, wrap_untrusted
from airgap.models.base import Message, ModelBackend
from .policy import Policy, PolicyDenied

SYSTEM = (
    "You are a tool-using assistant. Reply ONLY with JSON: "
    '{"tool": name, "args": {...}} to call a tool, or {"final": answer} when done.\n'
    + SYSTEM_RULES
)


def run_agent(task: str, backend: ModelBackend, policy: Policy,
              impls: dict[str, Callable], audit: AuditLog,
              role: str = "analyst", max_steps: int = 6) -> str:
    msgs = [Message("system", SYSTEM), Message("user", task)]
    audit.append("task", role=role, task=task, model=backend.name)
    for step in range(max_steps):
        out = backend.complete(msgs).text
        audit.append("model_output", step=step, text=out)
        try:
            call = json.loads(out)
        except json.JSONDecodeError:
            msgs += [Message("assistant", out), Message("user", "Reply with valid JSON only.")]
            continue
        if "final" in call:
            audit.append("final", text=str(call["final"]))
            return str(call["final"])
        tool, args = call.get("tool", ""), call.get("args", {})
        try:
            policy.check(role, tool, args)
            result = str(impls[tool](**args))
            audit.append("tool_call", tool=tool, args=args, ok=True)
        except (PolicyDenied, KeyError, ValueError, TypeError) as e:
            result = f"ERROR: {e}"
            audit.append("tool_call", tool=tool, args=args, ok=False, error=str(e))
        flags = scan(result)
        if flags:
            audit.append("injection_suspected", tool=tool, patterns=flags)
        msgs += [Message("assistant", out),
                 Message("user", wrap_untrusted(result, source=f"tool:{tool}"))]
    audit.append("max_steps_reached")
    return "ERROR: max steps reached"
