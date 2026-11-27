#!/bin/bash
# -----------------------------------------------------------------------------
# cib_automation_user.sh - Ansible control-node venv for the CIB project (run as the normal user)
# Project : CIB-Banking-Network (HCL-011, DEC-005)   Version 1.0 (2026-11-27)
# Target  : Ubuntu 26.04 LTS on WSL2, Python 3.14; ansible 15.0.0 / ansible-core 2.22.x
# Usage   : wsl.exe -d CIB-Automation -u dell -- bash /mnt/<repo>/14_Automation/host/cib_automation_user.sh
# Idempotent: reuses an existing venv; pins the Ansible package version for reproducibility.
# -----------------------------------------------------------------------------
set -euo pipefail
VENV="$HOME/venvs/cib-ansible"
if [ -x "$VENV/bin/python" ]; then
  echo "venv exists: $VENV"
else
  python3 -m venv "$VENV"
  echo "venv created: $VENV"
fi
"$VENV/bin/python" -m pip install --quiet --disable-pip-version-check --upgrade pip
"$VENV/bin/python" -m pip install --quiet --disable-pip-version-check "ansible==15.0.0"
echo "--- versions ---"
"$VENV/bin/python" --version
"$VENV/bin/python" -m pip show ansible ansible-core | grep -E '^(Name|Version):'
"$VENV/bin/ansible" --version | head -1
echo "--- smoke test: ansible localhost ping ---"
cd /tmp
ANSIBLE_LOCALHOST_WARNING=False "$VENV/bin/ansible" localhost -m ansible.builtin.ping
