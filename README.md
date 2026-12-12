# AirGap Agent: Running Agentic AI Fully On-Prem for Sensitive Environments

> A reference architecture and benchmark for tool-using agents that run entirely on local, open-weight models, with no outbound network access, and an honest comparison against hosted APIs.

**Status:** 🚧 In design | **Data:** public + synthetic only | **License:** MIT

---

## 1. Problem

Defence, government and critical-infrastructure organisations often cannot send data to external AI APIs. Many agent demos quietly assume cloud access, so the real question remains: **how good can an agent be when it must run locally, offline, and under strict security controls, and what do you give up?**

## 2. Goals

- Build a working agent stack that runs **fully offline** on local hardware.
- **Prove** zero outbound traffic (network-level evidence, not just a claim).
- **Benchmark** local open-weight models against a hosted model on the same agent tasks: accuracy, latency, cost, hardware footprint.
- Implement and test **security controls**: prompt-injection defence, tool permissioning, secrets handling, audit logging.
- Publish a **deployment guide** and a **decision framework** for choosing local vs hosted.

### Non-goals
- Not a claim that local models match frontier models.
- Not a certified secure system or a compliance product.

## 3. Reference architecture

```
┌───────────────────────── Isolated network (no egress) ─────────────────────────┐
│                                                                                │
│  User ──► Gateway (authN/authZ, rate limit, input filters)                     │
│                │                                                               │
│                ▼                                                               │
│        Agent runtime (LangGraph)                                               │
│        ├─ Policy engine (tool allowlist, per-role permissions)                 │
│        ├─ Tool sandbox (containers, read-only FS, no network)                  │
│        ├─ Memory / RAG (local vector DB)                                       │
│        └─ Audit logger (append-only)                                           │
│                │                                                               │
│                ▼                                                               │
│        Model server (vLLM / Ollama / llama.cpp)                                │
│        └─ Local open-weight models (quantised)                                 │
│                                                                                │
│  Observability: local Prometheus + Grafana, local trace store                  │
└────────────────────────────────────────────────────────────────────────────────┘
        ▲
        │  one-way, scripted, hash-verified model and package import
   Staging zone (internet-connected, used only to fetch and scan artefacts)
```

## 4. Workloads (same tasks run across all configurations)

| Task | Why it matters |
|---|---|
| Document Q&A with citations (RAG over public technical docs) | Core enterprise use |
| Structured extraction (reports → JSON schema) | Reliability of formatted output |
| Multi-step tool use (calculator, file search, SQL over a local DB) | Agentic capability |
| Planning and decomposition tasks | Long-horizon reasoning |
| Adversarial set: prompt injection in documents and tool outputs | Security |

## 5. Model and serving matrix (planned)

| Axis | Options to test |
|---|---|
| Model families | Llama 3.x, Qwen 2.5/3, Mistral, Gemma, a small reasoning model |
| Sizes | ~7-8B, ~14B, ~30-70B (as hardware allows) |
| Quantisation | FP16, INT8, 4-bit (GGUF/AWQ/GPTQ) |
| Serving | vLLM, Ollama, llama.cpp server |
| Baseline | One hosted frontier model via API (run in the *connected* staging environment only, for comparison) |

## 6. Security controls

1. **Network isolation:** Docker/Compose internal networks with `internal: true`, plus host firewall rules. Verified by packet capture showing zero egress during test runs.
2. **Supply chain hygiene:** pinned dependencies, hash-verified model weights, SBOM generation, vulnerability scan on images.
3. **Prompt-injection defence:** untrusted-content delimiting, instruction hierarchy, tool-call validation, output filtering, tested against a curated attack set.
4. **Least-privilege tools:** per-role allowlist, argument schema validation, sandboxed execution, no shell by default.
5. **Secrets handling:** no secrets in prompts or logs, local secret store.
6. **Audit logging:** append-only, hash-chained log of prompts, tool calls and outputs.
7. **Data handling:** PII redaction option, configurable retention, no telemetry from any component (verified, not assumed).

## 7. Tech stack (planned)

- **Language:** Python 3.11+
- **Agent framework:** LangGraph (plus a minimal hand-rolled loop for comparison)
- **Model serving:** vLLM, Ollama, llama.cpp
- **Vector store:** Qdrant (local)
- **Gateway:** FastAPI + OAuth2/JWT, local identity
- **Sandbox:** Docker, gVisor (optional), seccomp profiles
- **Observability:** Prometheus, Grafana, local OpenTelemetry collector
- **Security tooling:** Trivy, Syft (SBOM), tcpdump/Wireshark for egress proof
- **Benchmarking:** custom harness, pytest, lm-eval-style scoring where applicable
- **Packaging:** Docker Compose, Makefile, optional Helm chart

## 8. Key design decisions

1. **Isolation is verified, not asserted.** The repo ships a script that runs the full benchmark while capturing network traffic and reports any egress.
2. **Same harness, swappable backends.** One interface lets the identical task suite run on local and hosted models for fair comparison.
3. **Measure what operators care about:** tokens/sec, time-to-first-token, memory, power if measurable, and cost per task. Accuracy alone is not enough.
4. **Report degradation honestly,** including tasks where local models fail, and what mitigations help (better retrieval, constrained decoding, simpler tool schemas, task decomposition).
5. **Constrained decoding** (JSON schema or grammar) for reliable structured output on smaller models.

## 9. Repository structure

```
airgap-agent/
├── README.md
├── docs/
│   ├── architecture.md
│   ├── threat-model.md
│   ├── deployment-guide.md       # step-by-step offline install
│   ├── hardware-sizing.md
│   ├── decision-framework.md     # when local vs hosted
│   └── decisions/                # ADRs
├── deploy/
│   ├── compose/                  # isolated network stacks
│   ├── offline-bundle/           # scripts to stage and verify artefacts
│   └── hardening/                # seccomp, firewall rules
├── src/airgap/
│   ├── gateway/
│   ├── runtime/                  # agent graph, policy engine
│   ├── tools/                    # sandboxed tool implementations
│   ├── models/                   # backend adapters (vLLM, Ollama, llama.cpp, hosted)
│   ├── rag/
│   ├── guardrails/
│   ├── audit/
│   └── observability/
├── bench/
│   ├── tasks/                    # task definitions + gold answers
│   ├── attacks/                  # prompt-injection suite
│   ├── run_bench.py
│   ├── egress_check.sh           # packet-capture proof
│   └── reports/
├── tests/
├── Makefile
└── pyproject.toml
```

## 10. Evaluation plan

| Dimension | Metric |
|---|---|
| Task accuracy | Exact/semantic match, schema validity rate, tool-call success rate |
| Agentic reliability | Task completion over multi-step runs, loop/failure rate |
| Faithfulness | Citation support rate in RAG tasks |
| Security | Attack success rate before vs after each defence |
| Performance | Tokens/sec, time-to-first-token, p50/p95 latency |
| Resources | VRAM/RAM, CPU/GPU utilisation, optional energy |
| Cost | Hardware amortisation vs API cost per 1k tasks |
| Isolation | Bytes of outbound traffic during runs (target: 0) |

**Deliverable results table (to fill in):**

| Config | Accuracy | Tool success | Attack success | p95 latency | VRAM | Cost / 1k tasks |
|---|---|---|---|---|---|---|
| Local 8B Q4 | TBD | TBD | TBD | TBD | TBD | TBD |
| Local 14B Q4 | TBD | TBD | TBD | TBD | TBD | TBD |
| Local 70B Q4 | TBD | TBD | TBD | TBD | TBD | TBD |
| Hosted baseline | TBD | TBD | TBD | TBD | n/a | TBD |

## 11. Roadmap

- [ ] **Phase 0:** Threat model, hardware inventory, scope
- [ ] **Phase 1:** Local model serving with a unified backend adapter
- [ ] **Phase 2:** Isolated network stack + egress-proof script
- [ ] **Phase 3:** Agent runtime with policy engine and sandboxed tools
- [ ] **Phase 4:** RAG pipeline fully offline
- [ ] **Phase 5:** Benchmark suite and baseline runs
- [ ] **Phase 6:** Security hardening and prompt-injection test suite
- [ ] **Phase 7:** Quantisation and model-size ablations
- [ ] **Phase 8:** Decision framework, deployment guide, final write-up

## 12. Known limitations (to be updated)

- Results depend heavily on available hardware.
- Open-weight model landscape changes fast, so results are dated snapshots.
- Isolation tests cover the software stack, not physical or hardware-level threats.

## 13. Disclaimer

Independent research and portfolio project. Not a certified secure product and not affiliated with any company or agency. Do not rely on it for protecting classified or regulated data without independent review.
