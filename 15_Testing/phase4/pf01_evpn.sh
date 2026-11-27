#!/usr/bin/env bash
# PF-01: EVPN-VXLAN feasibility test on FRR 10.7.1 + Linux VXLAN (containerlab 0.83).
# One session: stage -> deploy -> converge -> checks -> capture -> link failover -> destroy.
# Run as root in the Containerlab distro. Uses POSIX tools only (no python3/jq/bc there: P2-02).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
SRC="$REPO/13_Containerlab/pf01-evpn"
DST=/root/cib-labs/pf01-evpn
CAPDIR="$REPO/16_Wireshark_Captures"
LAB=cib-pf01-evpn
ok=0; bad=0
check() { if eval "$2" >/dev/null 2>&1; then echo "PASS  $1"; ok=$((ok+1)); else echo "FAIL  $1"; bad=$((bad+1)); fi; }
vt() { docker exec "$LAB-$1" vtysh -c "$2"; }
sh_() { echo; echo "---- $1: $2"; vt "$1" "$2" 2>&1; }

echo "# PF-01 EVPN-VXLAN feasibility $(date -Is)"
echo "# containerlab: $(containerlab version 2>/dev/null | awk '/version:/{print $2; exit}') | kernel $(uname -r)"
rm -rf "$DST"; mkdir -p "$DST"; cp -r "$SRC"/. "$DST"/
cd "$DST"
if ! containerlab deploy -t pf01-evpn.clab.yml --reconfigure >/tmp/pf01_deploy.log 2>&1; then
  echo "FAIL  deploy"; tail -25 /tmp/pf01_deploy.log; exit 1
fi
grep -iE 'error|failed' /tmp/pf01_deploy.log | grep -v 'level=info' | head -10
echo "deployed: $(docker ps --format '{{.Names}}' | grep -c "^$LAB-") containers"

# ---- convergence (max 90 s) -------------------------------------------------
t0=$(date +%s)
for i in $(seq 1 45); do
  if vt l1 "show bgp neighbors 10.254.1.0 json" 2>/dev/null | grep -q '"bgpState":"Established"' \
     && vt l1 "show evpn vni 10010" 2>/dev/null | grep -q '10.254.0.12'; then break; fi
  sleep 2
done
echo "converged after ~$(( $(date +%s) - t0 )) s"
docker exec $LAB-h1 ping -c 2 -W 1 10.254.10.102 >/dev/null 2>&1   # warm-up ARP
docker exec $LAB-h1 ping -c 2 -W 1 10.254.20.103 >/dev/null 2>&1

# ---- control-plane checks ---------------------------------------------------
echo; echo "# Checks"
for n in 10.254.1.0 10.254.2.0; do
  check "C1 l1 eBGP to spine $n Established" "vt l1 'show bgp neighbors $n json' | grep -q '\"bgpState\":\"Established\"'"
done
check "C2 l1 reaches VTEP l2 (10.254.0.12) over 2 ECMP paths" "[ \$(docker exec $LAB-l1 ip route show 10.254.0.12/32 | grep -c nexthop) -eq 2 ]"
check "C3 L2VNI 10010 on l1 lists remote VTEP 10.254.0.12 (type-3 IMET)" "vt l1 'show evpn vni 10010' | grep -q '10.254.0.12'"
check "C4 L3VNI 50001 bound to VRF PROD on l1" "vt l1 'show evpn vni 50001' | grep -q 'PROD'"
H2MAC=$(docker exec $LAB-h2 cat /sys/class/net/eth1/address)
check "C5 h2 MAC $H2MAC learned on l1 as remote (type-2)" "vt l1 'show evpn mac vni 10010 mac $H2MAC' | grep -q '10.254.0.12'"
check "C6 l1 has 10.254.20.0/24 in VRF PROD via BGP (type-5)" "vt l1 'show ip route vrf PROD 10.254.20.0/24' | grep -q 'Known via \"bgp\"'"
check "C7 l1 has NO local VNI 10020 (symmetric IRB, not asymmetric)" "! vt l1 'show evpn vni' | grep -qw 10020"

# ---- data-plane checks + capture on both spines ----------------------------
for s in s1 s2; do
  ip netns exec $LAB-$s timeout 20 tcpdump -i eth1 -nn -U -w /tmp/pf01_$s.pcap 'udp port 4789' >/dev/null 2>&1 &
done
sleep 2
check "C8 h1 -> h2 same subnet across fabric (L2VNI bridging)" "docker exec $LAB-h1 ping -c 5 -W 1 10.254.10.102"
check "C9 h1 -> h3 different subnet (L3VNI routing)"          "docker exec $LAB-h1 ping -c 5 -W 1 10.254.20.103"
wait
for s in s1 s2; do
  tcpdump -nn -v -r /tmp/pf01_$s.pcap 2>/dev/null > /tmp/pf01_$s.txt
  echo "     capture $s eth1: $(grep -c 'VXLAN' /tmp/pf01_$s.txt) VXLAN pkts | vni 10010: $(grep -c 'vni 10010' /tmp/pf01_$s.txt) | vni 50001: $(grep -c 'vni 50001' /tmp/pf01_$s.txt)"
  cp /tmp/pf01_$s.pcap "$CAPDIR/PF-01_${s}-eth1_vxlan.pcap"
done
check "C10 wire shows VNI 10010 for bridged traffic"  "cat /tmp/pf01_s1.txt /tmp/pf01_s2.txt | grep -q 'vni 10010'"
check "C11 wire shows VNI 50001 for routed traffic"   "cat /tmp/pf01_s1.txt /tmp/pf01_s2.txt | grep -q 'vni 50001'"

# ---- failover: fail the spine link that carried the routed flow -------------
c1=$(grep -c 'vni 50001' /tmp/pf01_s1.txt); c2=$(grep -c 'vni 50001' /tmp/pf01_s2.txt)
SP=s1; [ "$c2" -gt "$c1" ] && SP=s2
INT=0.2; docker exec $LAB-h1 ping -c 2 -i 0.2 -W 1 10.254.20.103 >/dev/null 2>&1 || INT=1
echo; echo "# Failover: routed flow used $SP; failing $SP:eth1 (link to l1) while h1 pings h3 every ${INT}s"
docker exec $LAB-h1 ping -c 60 -i $INT -W 1 10.254.20.103 > /tmp/pf01_fo.txt 2>&1 &
PING=$!
sleep 3
ip netns exec $LAB-$SP ip link set eth1 down
echo "     $SP:eth1 down at $(date +%T)"
wait $PING
tx=$(awk '/packets transmitted/{print $1}' /tmp/pf01_fo.txt); rx=$(awk '/packets transmitted/{print $4}' /tmp/pf01_fo.txt)
lost=$(( tx - rx ))
echo "     probes: $tx sent, $rx received, $lost lost (~$(awk -v l=$lost -v i=$INT 'BEGIN{printf "%.1f", l*i}') s outage)"
check "C12 routed flow survives spine-link failure (loss <= 1 s, DEC-011 DC target)" "awk -v l=$lost -v i=$INT 'BEGIN{exit !(l*i <= 1.0)}'"
ip netns exec $LAB-$SP ip link set eth1 up

# ---- evidence: key state ----------------------------------------------------
echo; echo "# Evidence (state before cleanup)"
sh_ l1 "show bgp summary"
sh_ l1 "show evpn vni"
sh_ l1 "show evpn vni 50001"
sh_ l1 "show bgp l2vpn evpn route type prefix"
sh_ l1 "show evpn mac vni 10010"
sh_ l1 "show ip route vrf PROD"
echo; echo "---- l1 kernel: ip route show 10.254.0.12/32"; docker exec $LAB-l1 ip route show 10.254.0.12/32

# ---- cleanup -----------------------------------------------------------------
echo; containerlab destroy -t pf01-evpn.clab.yml --cleanup >/tmp/pf01_destroy.log 2>&1
left=$(docker ps -a --format '{{.Names}}' | grep -c "^$LAB-")
nets=$(docker network ls --format '{{.Name}}' | grep -c 'cib-pf01')
echo "cleanup: $left $LAB containers left, $nets cib-pf01 networks left"
echo "# result: $ok PASS, $bad FAIL"
