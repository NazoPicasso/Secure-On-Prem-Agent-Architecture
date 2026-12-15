#!/usr/bin/env bash
# Run INSIDE the isolated zone. Refuses to proceed if any artefact hash differs.
set -euo pipefail
cd "${1:-bundle}"
sha256sum -c SHA256SUMS --quiet && echo "All artefacts verified."
