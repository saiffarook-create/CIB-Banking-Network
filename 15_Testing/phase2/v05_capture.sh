#!/bin/bash
# -----------------------------------------------------------------------------
# V-05  Capture OSPF + BGP on the p2-smoke r1<->r2 link, for decoding in Windows Wireshark
# Project : CIB-Banking-Network, Phase 2   Version 1.0 (2026-11-27)
# Target  : WSL2 distro "Containerlab" (tcpdump 4.99.3), lab p2-smoke running (V-04), run as root
# Usage   : wsl.exe -d Containerlab -u root -- bash /mnt/<repo>/15_Testing/phase2/v05_capture.sh /mnt/<repo>/16_Wireshark_Captures/<file>.pcap
# Method  : tcpdump inside r1's network namespace (no tools added to the router image); a hard BGP
#           reset during the capture records the whole session setup (OPEN/KEEPALIVE/UPDATE).
# -----------------------------------------------------------------------------
set -u
OUT="${1:?usage: v05_capture.sh <pcap-output-path>}"
NS=cib-p2-smoke-r1
TMP=/tmp/v05_ospf_bgp.pcap
rm -f "$TMP"
ip netns exec "$NS" timeout 35 tcpdump -i eth1 -nn -U -w "$TMP" 'ip proto 89 or tcp port 179' >/tmp/v05_tcpdump.log 2>&1 &
TP=$!
sleep 3
echo "$(date +%T) clearing BGP session r1 -> 192.0.2.2 (hard reset) to capture session setup"
docker exec cib-p2-smoke-r1 vtysh -c 'clear bgp ipv4 unicast 192.0.2.2'
wait $TP
echo "--- tcpdump ---"; cat /tmp/v05_tcpdump.log
cp "$TMP" "$OUT" && ls -l "$OUT"
echo "--- session state after capture ---"
docker exec cib-p2-smoke-r1 vtysh -c 'show bgp ipv4 unicast summary' | awk '/^Neighbor|^192\.0\.2\.2/'
