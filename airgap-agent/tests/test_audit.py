import json
from airgap.audit.logger import AuditLog


def test_chain_verifies(tmp_path):
    p = tmp_path / "a.jsonl"
    log = AuditLog(p)
    log.append("a", x=1); log.append("b", x=2)
    ok, _ = AuditLog.verify(p)
    assert ok


def test_tamper_detected(tmp_path):
    p = tmp_path / "a.jsonl"
    log = AuditLog(p)
    log.append("a", x=1); log.append("b", x=2)
    lines = p.read_text().splitlines()
    rec = json.loads(lines[0]); rec["body"]["x"] = 999
    lines[0] = json.dumps(rec)
    p.write_text("\n".join(lines) + "\n")
    ok, _ = AuditLog.verify(p)
    assert not ok
