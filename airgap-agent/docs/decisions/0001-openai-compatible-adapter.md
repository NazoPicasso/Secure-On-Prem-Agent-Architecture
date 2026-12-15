# ADR 0001: Single OpenAI-compatible adapter for all backends

**Status:** Accepted

**Context.** vLLM, Ollama (`/v1`), and llama.cpp server all expose an OpenAI-compatible chat API,
as do hosted providers. We need identical task suites across local and hosted models.

**Decision.** One stdlib-only adapter (`airgap.models.openai_compat`) with a local-only guard that
refuses public hosts unless `allow_remote=True`.

**Consequences.** (+) Fair comparison, minimal dependencies to vet. (-) Engine-specific features
(guided decoding flags) must be passed through `**extra`.
