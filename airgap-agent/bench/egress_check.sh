#!/usr/bin/env bash
# Run a command while capturing any traffic leaving for NON-private addresses.
# Usage: bash bench/egress_check.sh <command...>     (needs tcpdump + sudo)
# Exit 0 = no egress packets captured; exit 1 = egress detected.
set -euo pipefail
IFACE="${IFACE:-any}"
OUT="${OUT:-bench/reports/egress.pcap}"
FILTER='ip and not (dst net 10.0.0.0/8 or dst net 172.16.0.0/12 or dst net 192.168.0.0/16 or dst net 127.0.0.0/8 or dst net 169.254.0.0/16 or multicast or broadcast)'
mkdir -p "$(dirname "$OUT")"
sudo tcpdump -i "$IFACE" -U -w "$OUT" "$FILTER" >/dev/null 2>&1 &
TCPDUMP_PID=$!
sleep 1
set +e; "$@"; CMD_STATUS=$?; set -e
sleep 1
sudo kill "$TCPDUMP_PID" 2>/dev/null || true; wait "$TCPDUMP_PID" 2>/dev/null || true
PKTS=$(tcpdump -nr "$OUT" 2>/dev/null | wc -l | tr -d ' ')
echo "command exit status: $CMD_STATUS"
echo "egress packets to non-private addresses: $PKTS (capture: $OUT)"
if [ "$PKTS" -gt 0 ]; then echo "FAIL: outbound traffic detected"; exit 1; fi
echo "PASS: zero egress observed"
