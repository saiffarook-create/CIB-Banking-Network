#!/bin/sh
# PF-01 leaf l1 data plane (Linux kernel): VRF PROD, L2VNI 10010 (VLAN 10), L3VNI 50001.
# Anycast gateway: same IP and MAC on every leaf for a given subnet.
set -e
VTEP=10.254.0.11
echo 1 > /proc/sys/net/ipv4/ip_forward
ip link add PROD type vrf table 1001
ip link set PROD up
# L2VNI 10010: subnet 10.254.10.0/24, host h1 on eth3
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
# L3VNI 50001: routed (symmetric IRB) traffic for VRF PROD
ip link add br50001 type bridge
ip link set br50001 master PROD
ip link add vxlan50001 type vxlan id 50001 local $VTEP dstport 4789 nolearning
ip link set vxlan50001 master br50001
bridge link set dev vxlan50001 learning off
ip link set vxlan50001 up
ip link set br50001 up
