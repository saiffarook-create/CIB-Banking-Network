#!/usr/bin/env bash
# Run the RTM builder inside the CIB-Automation distro and save evidence.
# Usage (from Windows): wsl -d CIB-Automation -- bash <repo>/14_Automation/requirements/run_rtm.sh <label>
set -u
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
LABEL="${1:-run}"
OUT="$REPO/18_Screenshots_and_Evidence/Phase03/RTM_check_${LABEL}.txt"
mkdir -p "$(dirname "$OUT")"
{
  echo "# RTM check ($LABEL) $(date -Is)"
  echo "# python: $(python3 --version 2>&1)"
  python3 -I "$REPO/14_Automation/requirements/build_rtm.py" --repo "$REPO"
  echo "# exit code: $?"
} 2>&1 | tee "$OUT"
