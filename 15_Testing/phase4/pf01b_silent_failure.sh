#!/usr/bin/env bash
# PF-01b: silent (gray) link failure in the PF-01 fabric: BGP hold timer vs BFD.
# The spine link stays UP (carrier present) but drops every packet (iptables in the spine netns).
# Run 1: no BFD (detection = BGP hold time 9 s). Run 2: BFD 300 ms x 3 enabled at runtime.
# Run as root in the Containerlab distro. Uses POSIX tools only (P2-02).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../.." && pwd)"
SRC="$REPO/13_Containerlab/pf01-evpn"
DST=/root/cib-labs/pf01-evpn
LAB=cib-pf01-evpn
NS=$LAB-s1
ok=0; bad=0
check() { if eval "$2" >/dev/null 2>&1; then echo "PASS  $1"; ok=$((ok+1)); else echo "FAIL  $1"; bad=$((bad+1)); fi; }
vt() { docker exec "$LAB-$1" vtysh -c "$2"; }
established() { vt l1 "show bgp neighbors 10.254.1.0 json" 2>/dev/null | grep -q '"bgpState":"Established"'; }
wait_est() { for i in $(seq 1 40); do established && return 0; sleep 1; done; return 1; }
blackhole() {  # $1 = -I (insert) or -D (delete): drop everything on s1:eth1 while the link stays up
  for r in "INPUT -i eth1" "OUTPUT -o eth1" "FORWARD -i eth1" "FORWARD -o eth1"; do
    ip netns exec $NS iptables $1 $r -j DROP
  done
}
measure() {  # $1 = label; prints outage seconds into /tmp/pf01b_$1.out
  docker exec $LAB-h1 ping -c 100 -i 0.2 -W 1 10.254.20.103 > /tmp/pf01b_$1.txt 2>&1 &
  local P=$!
  sleep 3
  blackhole -I
  echo "     [$1] s1:eth1 black-holed at $(date +%T.%N | cut -c1-12) (link state: $(ip netns exec $NS cat /sys/class/net/eth1/operstate))"
  wait $P
  blackhole -D
  local tx rx
  tx=$(awk '/packets transmitted/{print $1}' /tmp/pf01b_$1.txt); rx=$(awk '/packets transmitted/{print $4}' /tmp/pf01b_$1.txt)
  awk -v t=$tx -v r=$rx 'BEGIN{printf "%.1f", (t-r)*0.2}' > /tmp/pf01b_$1.out
  echo "     [$1] probes every 0.2 s: $tx sent, $rx received -> outage ~$(cat /tmp/pf01b_$1.out) s"
}

echo "# PF-01b silent-failure detection $(date -Is)"
rm -rf "$DST"; mkdir -p "$DST"; cp -r "$SRC"/. "$DST"/; cd "$DST"
containerlab deploy -t pf01-evpn.clab.yml --reconfigure >/tmp/pf01b_deploy.log 2>&1 || { echo "FAIL deploy"; tail -20 /tmp/pf01b_deploy.log; exit 1; }
wait_est && echo "fabric converged"
for i in $(seq 1 20); do vt l1 "show evpn vni 10010" 2>/dev/null | grep -q 10.254.0.12 && break; sleep 1; done
docker exec $LAB-h1 ping -c 3 -W 1 10.254.20.103 >/dev/null 2>&1
check "B0 baseline h1 -> h3 reachable" "docker exec $LAB-h1 ping -c 3 -W 1 10.254.20.103"
echo "     ip iptables backend: $(ip netns exec $NS iptables -V)"

echo; echo "# Run 1: no BFD (BGP keepalive 3 s / hold 9 s)"
measure nobfd
check "B1 without BFD the outage exceeds the 1 s DC target (expected ~ hold time)" "awk -v o=$(cat /tmp/pf01b_nobfd.out) 'BEGIN{exit !(o > 1.0)}'"
vt l1 "clear bgp 10.254.1.0" >/dev/null 2>&1; wait_est && echo "     s1 session re-established"

echo; echo "# Enable BFD 300 ms x 3 on all fabric sessions (runtime)"
for n in s1:65100 s2:65100 l1:65101 l2:65102; do
  node=${n%%:*}; as=${n##*:}
  docker exec $LAB-$node vtysh -c 'configure terminal' -c 'bfd' -c 'profile FAST' \
    -c 'detect-multiplier 3' -c 'receive-interval 300' -c 'transmit-interval 300' -c 'exit' -c 'exit' \
    -c "router bgp $as" -c 'neighbor FABRIC bfd' -c 'neighbor FABRIC bfd profile FAST' -c 'end' >/dev/null
done
for i in $(seq 1 20); do [ "$(vt l1 'show bfd peers brief' 2>/dev/null | grep -ci ' up ')" -ge 2 ] && break; sleep 1; done
check "B2 l1 has 2 BFD sessions up" "[ \$(vt l1 'show bfd peers brief' | grep -ci ' up ') -ge 2 ]"
vt l1 "show bfd peers brief"

echo; echo "# Run 2: BFD 300 ms x 3"
measure bfd
check "B3 with BFD the outage meets the 1 s DC target" "awk -v o=$(cat /tmp/pf01b_bfd.out) 'BEGIN{exit !(o <= 1.0)}'"
echo "     l1 log lines mentioning BFD/neighbor down:"
docker logs $LAB-l1 2>&1 | grep -iE 'bfd.*down|neighbor.*down|Hold Timer' | tail -6 | sed 's/^/       /'

echo; containerlab destroy -t pf01-evpn.clab.yml --cleanup >/tmp/pf01b_destroy.log 2>&1
echo "cleanup: $(docker ps -a --format '{{.Names}}' | grep -c "^$LAB-") containers left"
echo "# result: $ok PASS, $bad FAIL"
