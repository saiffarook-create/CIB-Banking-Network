#!/bin/bash
# -----------------------------------------------------------------------------
# V-03  KVM inside WSL2 (functional test, not just "does /dev/kvm exist")
# Project : CIB-Banking-Network, Phase 2   Version 1.0 (2026-11-27)
# Target  : WSL2 kernel 6.18 (shared by all distros), run as root in CIB-Automation
# Usage   : wsl.exe -d CIB-Automation -u root -- bash /mnt/<repo>/15_Testing/phase2/v03_kvm_wsl.sh
# Effect  : loads kvm_intel into the running WSL kernel (NOT persistent; gone after wsl --shutdown)
# Pass    : /dev/kvm present AND KVM_GET_API_VERSION == 12 AND KVM_CREATE_VM returns a VM fd
# -----------------------------------------------------------------------------
set -u
echo "kernel        : $(uname -r)"
echo "vmx flag      : $(grep -c -w vmx /proc/cpuinfo) of $(nproc) vCPUs"
echo "before        : $(ls -l /dev/kvm 2>&1)"
echo "modules before: $(grep -E '^kvm' /proc/modules | awk '{print $1}' | xargs echo)"
modprobe kvm_intel 2>&1 && echo "modprobe kvm_intel: ok" || echo "modprobe kvm_intel: FAILED"
echo "modules after : $(grep -E '^kvm' /proc/modules | awk '{print $1}' | xargs echo)"
echo "after         : $(ls -l /dev/kvm 2>&1)"
echo "nested param  : $(cat /sys/module/kvm_intel/parameters/nested 2>/dev/null || echo n/a)"
echo "ept param     : $(cat /sys/module/kvm_intel/parameters/ept 2>/dev/null || echo n/a)"
python3 - <<'PY'
import fcntl, os
KVM_GET_API_VERSION, KVM_CREATE_VM = 0xAE00, 0xAE01
try:
    fd = os.open('/dev/kvm', os.O_RDWR | os.O_CLOEXEC)
except OSError as e:
    print(f"open /dev/kvm : FAILED ({e})"); raise SystemExit(1)
api = fcntl.ioctl(fd, KVM_GET_API_VERSION)
print(f"KVM_GET_API_VERSION = {api} (expect 12)")
try:
    vmfd = fcntl.ioctl(fd, KVM_CREATE_VM, 0)
    print(f"KVM_CREATE_VM       = fd {vmfd} -> a hardware-accelerated VM can be created")
    os.close(vmfd)
    ok = (api == 12)
except OSError as e:
    print(f"KVM_CREATE_VM       = FAILED ({e})"); ok = False
os.close(fd)
print("RESULT: PASS" if ok else "RESULT: FAIL")
PY
dmesg 2>/dev/null | grep -i kvm | tail -5
