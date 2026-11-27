#!/bin/sh
# -----------------------------------------------------------------------------
# wsl_automation_check.sh  -  read-only facts about the CIB-Automation WSL distro
# Project : CIB-Banking-Network (HCL-011)   Version 1.0 (2026-11-27)
# Usage   : wsl.exe -d CIB-Automation -u root -- sh /mnt/<repo>/14_Automation/host/wsl_automation_check.sh
# -----------------------------------------------------------------------------
. /etc/os-release && echo "os            : $PRETTY_NAME"
echo "kernel        : $(uname -r)"
echo "vCPUs visible : $(nproc)        (expect 10 from .wslconfig)"
free -h | awk 'NR==1 || /Mem|Swap/'
echo "default user  : $(awk -F: '$3==1000{print $1}' /etc/passwd)  groups: $(id -nG "$(awk -F: '$3==1000{print $1}' /etc/passwd)" 2>/dev/null)"
grep -A2 '^\[user\]' /etc/wsl.conf 2>/dev/null || echo "(no [user] section in /etc/wsl.conf)"
echo "systemd       : $(ps -p 1 -o comm=)"
echo "python3       : $(python3 --version 2>&1)"
echo "venv module   : $(python3 -c 'import venv, ensurepip; print("ok")' 2>&1 | tail -1)"
echo "git           : $(git --version 2>&1)"
echo "ssh client    : $(ssh -V 2>&1)"
df -h / | tail -1
