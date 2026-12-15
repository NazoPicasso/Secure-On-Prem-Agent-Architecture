# Hardening

- `nftables.conf`: host default-deny egress (tighten the allowed subnet to your enclave).
- Compose services drop all capabilities, use read-only root FS and `no-new-privileges`.
- TODO: add a seccomp profile for the tool-sandbox container (start from Docker's default
  and remove syscalls the tools never need), and test with `gVisor` (`runsc`) where available.
