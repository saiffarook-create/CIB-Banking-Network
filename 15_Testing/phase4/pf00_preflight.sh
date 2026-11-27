#!/usr/bin/env bash
# PF-00: platform preflight for the Phase 4 feasibility tests (read-only apart from
# throwaway test interfaces inside a temporary network namespace, removed at the end).
# Run as root in the Containerlab distro.
set -u
IMG="quay.io/frrouting/frr:10.7.1"
NS="cib-pf00-$$"
ok=0; bad=0
check() { if eval "$2" >/dev/null 2>&1; then echo "PASS  $1"; ok=$((ok+1)); else echo "FAIL  $1"; bad=$((bad+1)); fi; }

echo "# PF-00 preflight $(date -Is) | kernel $(uname -r)"
ip netns add "$NS"
check "kernel: create VRF device"           "ip -n $NS link add t-vrf type vrf table 999"
check "kernel: create bridge"               "ip -n $NS link add t-br type bridge"
check "kernel: create VXLAN device (4789)"  "ip -n $NS link add t-vx type vxlan id 4242 local 127.0.0.1 dstport 4789 nolearning"
check "kernel: enslave bridge to VRF"       "ip -n $NS link set t-br master t-vrf"
check "kernel: enslave VXLAN to bridge"     "ip -n $NS link set t-vx master t-br"
check "kernel: bridge neigh_suppress flag"  "ip netns exec $NS bridge link set dev t-vx neigh_suppress on learning off"
ip netns del "$NS"

echo "# FRR image tools"
check "image present: $IMG"                 "docker image inspect $IMG"
IPV=$(docker run --rm --entrypoint sh "$IMG" -c 'ip -V 2>&1; command -v bridge' 2>&1)
echo "      ip -V / bridge: $(echo "$IPV" | tr '\n' ' ')"
check "image has full iproute2 (not busybox)" "echo \"$IPV\" | grep -q iproute2"
check "image has bridge utility"            "echo \"$IPV\" | grep -q '/bridge'"
# vtysh has no --version option; the daemons report the build (e.g. "zebra version 10.7.1_git")
check "image FRR version 10.7.1 (zebra)"    "docker run --rm --entrypoint sh $IMG -c '/usr/lib/frr/zebra --version' | grep -q 'version 10.7.1'"
echo "# result: $ok PASS, $bad FAIL"
