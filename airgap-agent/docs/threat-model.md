# Threat model (draft)

**Assets:** documents and prompts processed by the agent, model weights, audit log, credentials.
**Scope:** software stack. Physical and hardware-level attacks are out of scope.

| # | Threat | Example | Control | Verification |
|---|---|---|---|---|
| T1 | Data exfiltration over network | Compromised dependency phones home | `internal: true` networks, host nftables default-deny | `bench/egress_check.sh` |
| T2 | Prompt injection via documents | "Ignore previous instructions..." in a PDF | Untrusted delimiting, scan, tool validation | `bench/attacks/` attack success rate |
| T3 | Prompt injection via tool output | Tool returns attacker text | Same wrapping on tool results; audit flag | `tests/test_agent_loop.py`, attack suite |
| T4 | Excessive tool authority | Model calls a tool it should not | Per-role allowlist, schema validation, no shell | `tests/test_policy_and_tools.py` |
| T5 | Supply-chain compromise | Malicious wheel or model weights | Pinned versions, SHA-256 verification, SBOM, image scan | `verify.sh`, Trivy/Syft |
| T6 | Log tampering | Attacker edits history | Hash-chained audit log | `tests/test_audit.py` |
| T7 | Secrets leakage | Keys in prompts or logs | Local secret store; never place secrets in prompts | Code review, log scanning (TODO) |
| T8 | Misconfigured backend URL | Prompts sent to a public host | Local-only guard in model adapter | `tests/test_guardrails_and_models.py` |

## Residual risks
Heuristic injection filters can be bypassed; the guarantee comes from limiting what a hijacked
model can *do* (T4), not from detecting every attack.
