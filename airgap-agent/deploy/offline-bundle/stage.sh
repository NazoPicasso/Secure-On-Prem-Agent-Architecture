#!/usr/bin/env bash
# Run in the CONNECTED staging zone. Downloads artefacts, hashes them, produces a bundle.
set -euo pipefail
OUT="${OUT:-bundle}"; mkdir -p "$OUT/wheels" "$OUT/images"
pip download -d "$OUT/wheels" -e ".[dev]" || pip download -d "$OUT/wheels" pytest
# Save container images (edit list to match docker-compose.yml)
for img in ollama/ollama:0.5.4 qdrant/qdrant:v1.12.4; do
  docker pull "$img"; docker save "$img" -o "$OUT/images/$(echo "$img" | tr '/:' '__').tar"
done
# Model weights: copy GGUF/safetensors into $OUT/models/ yourself, then they get hashed below.
( cd "$OUT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS )
echo "Scan before transfer, e.g.: trivy image <img>; syft dir:$OUT -o spdx-json > sbom.json"
echo "Bundle ready in $OUT/. Transfer one-way, then run verify.sh inside the isolated zone."
