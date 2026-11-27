#!/bin/sh
# PF-01 spine data plane: IP forwarding only (addresses and BGP come from frr.conf).
echo 1 > /proc/sys/net/ipv4/ip_forward
