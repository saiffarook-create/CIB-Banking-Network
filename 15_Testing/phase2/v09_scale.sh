#!/bin/bash
# -----------------------------------------------------------------------------
# V-09  Capacity baseline: linear chain of N FRR 10.7.1 routers, OSPF area 0 (point-to-point)
# Project : CIB-Banking-Network, Phase 2   Version 1.1 (2026-11-27): awk arithmetic (bc absent in distro)
# Target  : WSL2 distro "Containerlab" (containerlab 0.83.0, Docker 27.5.1), run as root
# Usage   : bash v09_scale.sh "10 20 30"
# Measures: deploy time, OSPF convergence time (r1 learns rN's loopback), steady-state CPU and memory
#           (per container via docker stats, and the WSL-wide delta via free -m), then destroys the lab.
# Addressing: documentation ranges only (192.0.2.0/24 /30 links, 198.51.100.N/32 loopbacks);
#             management 172.31.254.0/24 (temporary). Labs are destroyed after each run.
# -----------------------------------------------------------------------------
set -u
export NO_COLOR=1
IMG=quay.io/frrouting/frr:10.7.1
used_mb() { free -m | awk '/^Mem:/{print $3}'; }
echo "host: $(nproc) vCPU visible, $(free -m | awk '/^Mem:/{print $2}') MiB WSL RAM; other containers running: $(docker ps -q | wc -l)"
printf "%-4s %-9s %-12s %-11s %-13s %-11s %-9s %s\n" N deploy_s converge_s ctr_mem_MiB per_node_MiB wsl_delta cpu_avg% lsdb_router_lsas
for N in ${1:-10 20 30}; do
  NAME=scale$N; DIR=/root/cib-labs/$NAME
  rm -rf "$DIR"; mkdir -p "$DIR"
  sed 's/^bgpd=yes/bgpd=no/' /root/cib-labs/p2-smoke/common/daemons > "$DIR/daemons"
  echo 'service integrated-vtysh-config' > "$DIR/vtysh.conf"
  {
    echo "name: $NAME"; echo "prefix: cib"
    echo "mgmt:"; echo "  network: cib-scale-mgmt"; echo "  ipv4-subnet: 172.31.254.0/24"
    echo "topology:"; echo "  kinds:"; echo "    linux:"; echo "      image: $IMG"; echo "  nodes:"
    for i in $(seq 1 "$N"); do
      echo "    r$i:"; echo "      kind: linux"; echo "      binds:"
      echo "        - daemons:/etc/frr/daemons"; echo "        - vtysh.conf:/etc/frr/vtysh.conf"; echo "        - r$i.conf:/etc/frr/frr.conf"
    done
    echo "  links:"
    for j in $(seq 1 $((N-1))); do echo "    - endpoints: [\"r$j:eth2\", \"r$((j+1)):eth1\"]"; done
  } > "$DIR/$NAME.clab.yml"
  for i in $(seq 1 "$N"); do
    {
      echo "frr version 10.7.1"; echo "frr defaults traditional"; echo "hostname r$i"; echo "service integrated-vtysh-config"; echo "!"
      if [ "$i" -gt 1 ]; then b=$((4*(i-2))); printf 'interface eth1\n ip address 192.0.2.%s/30\n ip ospf area 0\n ip ospf network point-to-point\nexit\n' $((b+2)); fi
      if [ "$i" -lt "$N" ]; then b=$((4*(i-1))); printf 'interface eth2\n ip address 192.0.2.%s/30\n ip ospf area 0\n ip ospf network point-to-point\nexit\n' $((b+1)); fi
      printf 'interface lo\n ip address 198.51.100.%s/32\n ip ospf area 0\n ip ospf passive\nexit\nrouter ospf\n ospf router-id 198.51.100.%s\nexit\n' "$i" "$i"
    } > "$DIR/r$i.conf"
  done
  base=$(used_mb)
  t0=$(date +%s.%N)
  ( cd "$DIR" && containerlab deploy -t "$NAME.clab.yml" >"$DIR/deploy.log" 2>&1 )
  t1=$(date +%s.%N)
  conv="timeout"
  for k in $(seq 1 120); do
    if docker exec "cib-$NAME-r1" vtysh -c "show ip route 198.51.100.$N/32" 2>/dev/null | grep -q 'Known via "ospf"'; then
      conv=$(awk -v a="$(date +%s.%N)" -v b="$t1" 'BEGIN{printf "%.1f", a-b}'); break; fi
    sleep 1
  done
  sleep 20   # settle to steady state
  stats=$(docker stats --no-stream --format '{{.Name}} {{.CPUPerc}} {{.MemUsage}}' | grep "^cib-$NAME-")
  ctr=$(echo "$stats" | awk '{m=$3; if (m ~ /GiB/) {sub(/GiB/,"",m); m*=1024} else if (m ~ /MiB/) {sub(/MiB/,"",m)} else if (m ~ /KiB/) {sub(/KiB/,"",m); m/=1024}; s+=m} END {printf "%.0f", s}')
  cpu=$(echo "$stats" | awk '{c=$2; sub(/%/,"",c); s+=c; n++} END {printf "%.2f", (n? s/n : 0)}')
  lsas=$(docker exec "cib-$NAME-r1" vtysh -c 'show ip ospf database router' 2>/dev/null | grep -c 'Link State ID')
  delta=$(( $(used_mb) - base ))
  printf "%-4s %-9.1f %-12s %-11s %-13.1f %-11s %-9s %s\n" "$N" "$(awk -v a="$t1" -v b="$t0" 'BEGIN{printf "%.1f", a-b}')" "$conv" "$ctr" "$(awk -v a="$ctr" -v b="$N" 'BEGIN{printf "%.1f", a/b}')" "${delta}MiB" "$cpu" "$lsas"
  ( cd "$DIR" && containerlab destroy -t "$NAME.clab.yml" --cleanup >/dev/null 2>&1 )
done
echo "after: other containers running: $(docker ps -q | wc -l); WSL used $(used_mb) MiB"
