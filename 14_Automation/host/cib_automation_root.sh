#!/bin/bash
# -----------------------------------------------------------------------------
# cib_automation_root.sh - OS packages for the CIB-Automation WSL distro (run as root)
# Project : CIB-Banking-Network (HCL-011)   Version 1.0 (2026-11-27)
# Target  : Ubuntu 26.04 LTS on WSL2 (distro "CIB-Automation")
# Usage   : wsl.exe -d CIB-Automation -u root -- bash /mnt/<repo>/14_Automation/host/cib_automation_root.sh
# Installs only what the Ansible venv needs: python3-venv (provides ensurepip).
# No Docker here on purpose: WSL distros share one network namespace (DEC-005).
# -----------------------------------------------------------------------------
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq python3-venv
dpkg-query -W -f='installed: ${Package} ${Version}\n' python3-venv
python3 -c 'import ensurepip; print("ensurepip: ok")'
