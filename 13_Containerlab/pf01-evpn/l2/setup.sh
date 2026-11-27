#!/bin/sh
# PF-01 leaf l2 data plane (Linux kernel): VRF PROD, L2VNI 10010 (VLAN 10), L2VNI 10020 (VLAN 20),
# L3VNI 50001. Anycast gateway: same IP and MAC on every leaf for a given subnet.
set -e
VTEP=10.254.0.12
echo 1 > /proc/sys/net/ipv4/ip_forward
ip link add PROD type vrf table 1001
ip link set PROD up
# L2VNI 10010: subnet 10.254.10.0/24, host h2 on eth3
ip link add br10 type bridge
ip link set br10 master PROD
ip link set br10 address 02:00:00:00:01:10
ip addr add 10.254.10.1/24 dev br10
ip link add vxlan10010 type vxlan id 10010 local $VTEP dstport 4789 nolearning
ip link set vxlan10010 master br10
bridge link set dev vxlan10010 learning off
ip link set eth3 master br10
ip link set vxlan10010 up
ip link set eth3 up
ip link set br10 up
# L2VNI 10020: subnet 10.254.20.0/24, host h3 on eth4 (exists only on l2)
ip link add br20 type bridge
ip link set br20 master PROD
ip link set br20 address 02:00:00:00:01:20
ip addr add 10.254.20.1/24 dev br20
ip link add vxlan10020 type vxlan id 10020 local $VTEP dstport 4789 nolearning
ip link set vxlan10020 master br20
bridge link set dev vxlan10020 learning off
ip link set eth4 master br20
ip link set vxlan10020 up
ip link set eth4 up
ip link set br20 up
# L3VNI 50001: routed (symmetric IRB) traffic for VRF PROD
ip link add br50001 type bridge
ip link set br50001 master PROD
ip link add vxlan50001 type vxlan id 50001 local $VTEP dstport 4789 nolearning
ip link set vxlan50001 master br50001
bridge link set dev vxlan50001 learning off
ip link set vxlan50001 up
ip link set br50001 up
