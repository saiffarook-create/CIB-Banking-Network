#!/bin/sh
# -----------------------------------------------------------------------------
# wsl_lab_inspect.sh  -  read-only inspection of a WSL2 lab distribution
# Project : CIB-Banking-Network
# Target  : WSL2 distribution "Containerlab" (Debian 12, Docker Engine, containerlab)
# Version : 1.0 (2026-11-27)
#
# Usage (from Windows):
#   wsl.exe -d Containerlab -- sh /mnt/<path-to-repo>/14_Automation/host/wsl_lab_inspect.sh
#
# WARNING: running ANY command in the distro boots it. On this host Docker then
# auto-starts the containers of the pre-existing, unrelated "mora" lab
# (27 containers on 172.20.20.0/24). Stop the distro afterwards with:
#   wsl.exe --terminate Containerlab
# The script itself changes nothing: no modprobe, no package changes.
# -----------------------------------------------------------------------------
echo "kernel        : $(uname -r)"
. /etc/os-release && echo "os            : $PRETTY_NAME"
echo "vCPUs visible : $(nproc)"
free -m | head -2

echo "--- KVM (needed for QEMU-based nodes inside WSL) ---"
ls -l /dev/kvm 2>&1
echo "vmx flag count: $(grep -c vmx /proc/cpuinfo)"
(zcat /proc/config.gz 2>/dev/null || echo "no /proc/config.gz") | grep -E '^CONFIG_KVM(_INTEL)?=' || echo "CONFIG_KVM not set"
grep -E '^kvm' /proc/modules 2>/dev/null || echo "kvm modules: none loaded"

echo "--- tools ---"
docker --version 2>&1
containerlab version 2>&1 | grep -E 'version|commit'
echo "docker service: $(systemctl is-active docker 2>&1)"
python3 --version 2>&1

echo "--- disk ---"
df -h / | tail -1

echo "--- container images ---"
docker image ls --format '{{.Repository}}:{{.Tag}} {{.Size}}' 2>&1 | head -30

echo "--- running containers / docker networks ---"
echo "running containers: $(docker ps -q 2>/dev/null | wc -l)"
docker network ls --format '{{.Name}} {{.Driver}}' 2>&1
