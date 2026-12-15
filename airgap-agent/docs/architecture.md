# Architecture

See the diagram in the top-level README. Components and where they live:

| Component | Path | Notes |
|---|---|---|
| Gateway (authN/authZ, rate limit) | `src/airgap/gateway/` | FastAPI + JWT; not yet implemented |
| Agent runtime + policy engine | `src/airgap/runtime/` | Hand-rolled loop implemented; LangGraph variant planned |
| Tools (sandboxed) | `src/airgap/tools/` | Calculator implemented; file search + SQL planned |
| Model adapters | `src/airgap/models/` | OpenAI-compatible adapter covers vLLM, Ollama, llama.cpp, hosted |
| RAG | `src/airgap/rag/` | Qdrant (local) planned |
| Guardrails | `src/airgap/guardrails/` | Delimiting + heuristic scan implemented |
| Audit | `src/airgap/audit/` | Hash-chained JSONL implemented |

## Trust boundaries
1. **User / gateway:** untrusted input.
2. **Agent runtime:** trusted code, untrusted model output.
3. **Tool sandbox:** least privilege, no network.
4. **Document and tool content:** untrusted data (wrapped before reaching the model).
5. **Staging zone to isolated zone:** one-way, hash-verified transfer only.
