#!/usr/bin/env bash
# Create a user-level document-tools venv in CIB-Automation (no root, separate from the Ansible venv).
# Run as the normal user:  wsl -d CIB-Automation -- bash <repo>/14_Automation/host/cib_tools_venv.sh
set -euo pipefail
VENV="$HOME/venvs/cib-tools"
if [ ! -x "$VENV/bin/python" ]; then
  python3 -m venv "$VENV"
fi
"$VENV/bin/python" -m pip install --disable-pip-version-check --quiet --upgrade pip
"$VENV/bin/python" -m pip install --disable-pip-version-check --quiet "pypdf[crypto]>=5,<7"
"$VENV/bin/python" -c 'import pypdf, cryptography, sys; print("python", sys.version.split()[0], "| pypdf", pypdf.__version__, "| cryptography", cryptography.__version__)'
"$VENV/bin/python" -m pip show pypdf | grep -E '^(Name|Version|Home-page|License):' || true
