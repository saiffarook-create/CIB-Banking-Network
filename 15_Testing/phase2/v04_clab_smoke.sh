#!/bin/bash
# -----------------------------------------------------------------------------
# V-04  Containerlab smoke test: 2 x FRR 10.7.1, OSPF area 0 + filtered eBGP
# Project : CIB-Banking-Network, Phase 2   Version 1.1 (2026-11-27): text-based checks; VERIFY_ONLY=1 mode
# Target  : WSL2 distro "Containerlab" (Debian 12, Docker 27.5.1, containerlab 0.83.0), run as root
# Usage   : wsl.exe -d Containerlab -u root -- bash /mnt/<repo>/15_Testing/phase2/v04_clab_smoke.sh /mnt/<repo>/13_Containerlab/p2-smoke
# Pass    : OSPF neighbour Full on both routers; eBGP Established with exactly 1 prefix received;
#           198.51.100.2/32 selected via BGP on r1 (AD 20 beats OSPF 110); only own loopback advertised;
#           loopback-to-loopback ping succeeds.
# Leaves the lab RUNNING for V-05/V-07. Destroy with:
#   containerlab destroy -t /root/cib-labs/p2-smoke/p2-smoke.clab.yml --cleanup
# -----------------------------------------------------------------------------
set -u
export NO_COLOR=1
SRC="${1:?usage: v04_clab_smoke.sh <repo-lab-dir>}"
DST=/root/cib-labs/p2-smoke
IMG=quay.io/frrouting/frr:10.7.1
R1=cib-p2-smoke-r1; R2=cib-p2-smoke-r2
pass=0; fail=0
check() { if eval "$2"; then echo "  [PASS] $1"; pass=$((pass+1)); else echo "  [FAIL] $1"; fail=$((fail+1)); fi; }

echo "== environment =="
echo "containerlab: $(containerlab version 2>/dev/null | awk '/version:/{print $2}')  docker: $(docker version --format '{{.Server.Version}}' 2>&1)"
echo "running containers before (incl. other labs): $(docker ps -q | wc -l)"

if [ "${VERIFY_ONLY:-0}" = "1" ]; then
  echo "== VERIFY_ONLY=1: skipping stage/pull/deploy; verifying the running lab =="
else
echo "== stage lab into Linux filesystem =="
mkdir -p /root/cib-labs
if containerlab inspect -t "$DST/p2-smoke.clab.yml" >/dev/null 2>&1; then
  containerlab destroy -t "$DST/p2-smoke.clab.yml" --cleanup >/dev/null 2>&1
fi
rm -rf "$DST" && cp -r "$SRC" "$DST" && find "$DST" -type f -exec sed -i 's/\r$//' {} +
ls -R "$DST" | sed 's/^/  /'

echo "== pull image =="
docker pull -q "$IMG" && docker image inspect "$IMG" --format 'image id {{.Id}}  repo digest {{index .RepoDigests 0}}  size {{.Size}}'

echo "== deploy =="
cd "$DST" && containerlab deploy -t p2-smoke.clab.yml 2>&1 | grep -viE 'ascii|^\s*$' | tail -12

echo "== wait for convergence (max 90 s) =="
for i in $(seq 1 30); do
  if docker exec $R1 vtysh -c 'show bgp ipv4 unicast summary' 2>/dev/null | grep -q '192.0.2.2.*[0-9]\+\s*$' \
     && docker exec $R1 vtysh -c 'show ip ospf neighbor' 2>/dev/null | grep -q Full; then
    echo "  converged after ~$((i*3)) s"; break; fi
  sleep 3
done
fi   # end VERIFY_ONLY

for R in $R1 $R2; do
  echo "== $R : show ip ospf neighbor =="; docker exec $R vtysh -c 'show ip ospf neighbor' | sed 's/^/  /'
  echo "== $R : show bgp ipv4 unicast summary =="; docker exec $R vtysh -c 'show bgp ipv4 unicast summary' | sed 's/^/  /'
done
echo "== r1 : show ip route =="; docker exec $R1 vtysh -c 'show ip route' | sed 's/^/  /'
echo "== r1 : show ip route 198.51.100.2/32 =="; docker exec $R1 vtysh -c 'show ip route 198.51.100.2/32' | sed 's/^/  /'
echo "== r1 : advertised-routes to r2 =="; docker exec $R1 vtysh -c 'show bgp ipv4 unicast neighbors 192.0.2.2 advertised-routes' | sed 's/^/  /'
echo "== r1 : ping r2 loopback from r1 loopback =="; docker exec $R1 ping -c 3 -I 198.51.100.1 198.51.100.2 | sed 's/^/  /'
echo "== containerlab inspect =="; containerlab inspect -t "$DST/p2-smoke.clab.yml" 2>&1 | sed 's/^/  /'

echo "== verdict =="
check "OSPF neighbour Full on r1"            "docker exec $R1 vtysh -c 'show ip ospf neighbor' | grep -q Full"
check "OSPF neighbour Full on r2"            "docker exec $R2 vtysh -c 'show ip ospf neighbor' | grep -q Full"
# v1.1: the Containerlab distro has no python3, so the checks parse FRR text output with awk/grep.
# In 'show bgp ... summary', column 10 (State/PfxRcd) is a NUMBER only when the session is Established.
check "eBGP r1->r2 Established, 1 pfx rcvd"  "docker exec $R1 vtysh -c 'show bgp ipv4 unicast summary' | awk '\$1==\"192.0.2.2\" && \$10==\"1\" {f=1} END {exit !f}'"
check "eBGP r2->r1 Established, 1 pfx rcvd"  "docker exec $R2 vtysh -c 'show bgp ipv4 unicast summary' | awk '\$1==\"192.0.2.1\" && \$10==\"1\" {f=1} END {exit !f}'"
check "r1 selects 198.51.100.2/32 via BGP"   "docker exec $R1 vtysh -c 'show ip route 198.51.100.2/32' | grep -q 'Known via \"bgp\", distance 20' && docker exec $R1 vtysh -c 'show ip route 198.51.100.2/32' | grep -q 'Selected'"
check "r1 advertises only its own loopback"  "docker exec $R1 vtysh -c 'show bgp ipv4 unicast neighbors 192.0.2.2 advertised-routes' | grep -q 'Total number of prefixes 1,' && docker exec $R1 vtysh -c 'show bgp ipv4 unicast neighbors 192.0.2.2 advertised-routes' | grep -q '198\.51\.100\.1/32'"
check "loopback-to-loopback ping"            "docker exec $R1 ping -c 2 -W 2 -I 198.51.100.1 198.51.100.2 >/dev/null"
check "mgmt IPs on 172.31.255.0/24 (not mora's 172.20.20.0/24)" "docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $R1 $R2 | grep -c '^172\.31\.255\.' | grep -q 2"
echo "RESULT: $pass passed, $fail failed -> $([ $fail -eq 0 ] && echo PASS || echo FAIL)"
