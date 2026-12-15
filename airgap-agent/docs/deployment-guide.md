# Deployment guide (offline install)

## 1. Staging zone (internet-connected)
```bash
make stage            # downloads wheels + images, writes bundle/SHA256SUMS
trivy image ollama/ollama:0.5.4
syft dir:bundle -o spdx-json > bundle/sbom.json
```
Copy model weights (GGUF/safetensors) into `bundle/models/` **before** hashing, and record their
upstream checksums.

## 2. Transfer
Move `bundle/` across the one-way boundary (data diode, approved removable media, etc.).

## 3. Isolated zone
```bash
make verify                                   # refuses to continue if any hash differs
sudo nft -f deploy/hardening/nftables.conf    # host default-deny egress
for f in bundle/images/*.tar; do docker load -i "$f"; done
pip install --no-index --find-links bundle/wheels -e .
make up
```

## 4. Prove isolation
```bash
make egress    # runs the benchmark under packet capture; must print PASS
```
Keep the pcap and report with your results.
