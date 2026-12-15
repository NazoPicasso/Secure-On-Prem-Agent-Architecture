import json
from airgap.audit.logger import AuditLog
from airgap.models.base import Completion
from airgap.runtime.agent import run_agent
from airgap.runtime.policy import Policy, ToolSpec
from airgap.tools.calculator import calculate


class Scripted:
    name = "scripted"
    def __init__(self, outs): self.outs = list(outs)
    def complete(self, messages, **kw): return Completion(self.outs.pop(0), 0.0)


def test_tool_then_final(tmp_path):
    policy = Policy({"calculator": ToolSpec("calculator", {"expression": str})},
                    {"analyst": {"calculator"}})
    be = Scripted([json.dumps({"tool": "calculator", "args": {"expression": "2+2"}}),
                   json.dumps({"final": "4"})])
    log = AuditLog(tmp_path / "log.jsonl")
    assert run_agent("2+2?", be, policy, {"calculator": calculate}, log) == "4"
    assert AuditLog.verify(tmp_path / "log.jsonl")[0]


def test_denied_tool_is_reported_not_executed(tmp_path):
    policy = Policy({"calculator": ToolSpec("calculator", {"expression": str})}, {"analyst": set()})
    be = Scripted([json.dumps({"tool": "calculator", "args": {"expression": "2+2"}}),
                   json.dumps({"final": "refused"})])
    log = AuditLog(tmp_path / "log.jsonl")
    run_agent("x", be, policy, {"calculator": calculate}, log)
    assert '"ok": false' in (tmp_path / "log.jsonl").read_text()
