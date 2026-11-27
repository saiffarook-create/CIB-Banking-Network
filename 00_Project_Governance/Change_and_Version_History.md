# Change and Version History

## 1. Host change log

This log records every change made to the lab workstation. Each entry links to its before and after inventory reports.

| ID | Date | Change | Approved by | Pre-change evidence | Post-change evidence | Rollback |
|---|---|---|---|---|---|---|
| HCL-000 | 2026-11-27 | **Baseline: no change.** Read-only inventory only. The Containerlab distro was started for inspection and terminated again (no persistent change). | n/a | — | `18_Screenshots_and_Evidence/Phase00/host_inventory_2026-11-27.txt` | n/a |
| HCL-001 | 2026-11-27 | **DEC-007, stage 1 of 2: copy and verify.** arian747 copied to `G:\VMs\arian747` (34 files, 20.57 GB) and Windows 7 x64 to `D:\VMs\Windows 7 x64` (28 files, 8.34 GB). Every file matches by SHA-256. The OneDrive originals are **still in place**. Stage 2 (boot test, then delete originals) waits for the VMware 26H1u1 upgrade. | Owner | `Phase00/c_drive_space_analysis_2026-11-27.txt` | `Phase01/HCL-001_vm_move_summary.txt`, `vm1_*`, `vm2_*` | Delete `G:\VMs\arian747` and `D:\VMs\Windows 7 x64`. The originals are untouched. |
| HCL-002 | 2026-11-27 | **F.1 backups.** (1) Baseline inventory saved. (2) WSL `Containerlab` exported to `D:\Lab-Backups\Containerlab_2026-11-27.tar` (2.65 GB, 54,334 entries, SHA-256 `908B21B7…6E9A`). (3) Restore point **not possible**: System Protection is off on C:, and it was deliberately left off. | Owner | `Phase01/inventory_pre.txt` | `Phase01/HCL-002_backups_summary.txt` | Delete the tar file |
| HCL-003 | 2026-11-27 | **Stage 2: Windows platform.** Enabled the Hyper-V role (all 7 Hyper-V features, including management tools and the PowerShell module) and the Windows Hypervisor Platform. Added `Dell` to Hyper-V Administrators. VBS stays at status 2, with HVCI and HVPT running before and after. **Rebooted 02:11 (full boot). Closed, PASS:** `vmms` running, `Get-VMHost` works without elevation, Default Switch created, VBS unchanged. | Owner | `Phase01/inventory_pre.txt` | `Phase01/HCL-003_enable_features.log`, `Phase01/inventory_post.txt`, `Phase01/HCL-003_post_reboot_verification.txt` | `Disable-WindowsOptionalFeature -Online -FeatureName HypervisorPlatform,Microsoft-Hyper-V-All -NoRestart`; `Remove-LocalGroupMember -SID S-1-5-32-578 -Member Dell`; reboot |
| HCL-004 | 2026-11-27 | **F.5 downloads (no install).** Wireshark 4.6.10, draw.io 32.7.4, GNS3 2.2.61 all-in-one and the GNS3 VM 2.2.61 (Hyper-V) downloaded to `D:\Lab-Downloads\<tool>\`. All SHA-256 values match publisher sources; all three executables carry valid, timestamped signatures (two signer names manually reviewed and accepted). VMware 26H1u1 is pending the owner's Broadcom download. | Owner | — | `Phase01/HCL-004_downloads_summary.txt`, `HCL-004_downloads_record.txt` | Delete `D:\Lab-Downloads` |
| HCL-005 | 2026-11-27 | **VMware installer verification.** Owner-downloaded 26H1u1 (build 25688693): EV signature by Broadcom Inc, DigiCert chain with online revocation check, version 26.0.1. | Owner | — | `Phase01/HCL-005_vmware_installer_verification.txt` | n/a |
| HCL-006 | 2026-11-27 | **VMware 17.6.3 → 26.0.1 (26H1u1) upgrade.** Exit 0. Now 64-bit in `C:\Program Files\VMware`. VMnet1/VMnet8 adapters fixed (Up). No keyboard driver installed. VBS unchanged; no reboot pending. **Follow-up:** CEIP was left on (its checkbox rendered partly off-dialog); to be disabled in Preferences. | Owner | `Phase01/inventory_post.txt` | `Phase01/HCL-006_vmware_upgrade.txt` | Uninstall via Settings → Apps; reinstall 17.6.3 from `Downloads` (not recommended: vulnerable) |
| HCL-007 | 2026-11-27 | **DEC-007, stage 2: boot tests.** arian747 reached the Windows 11 lock screen from G: (ULM, vTPM unlocked, "I Moved It"). Windows 7 reached its desktop from D: and shut down cleanly via ACPI. arian747 was hard-powered-off (no Tools; VMware fallback). | Owner | — | `Phase01/HCL-007_boot_test_attempt1..3.txt`, `HCL-007_boot_test_final.txt` | n/a |
| HCL-008 | 2026-11-27 | **OneDrive originals deleted** (62 files, 28.9 GB). **C: 7.9 → 36.8 GB free: EC-3 met.** | Owner (explicit) | `Phase01/HCL-007_boot_test_final.txt` | `Phase01/HCL-008_originals_removed.txt` | Restore from the OneDrive online recycle bin (93-day default) |
| HCL-009 | 2026-11-27 | **Installs.** draw.io 32.7.4, Wireshark 4.6.10, **Npcap 1.90** (locked options: WinPcap mode on, raw 802.11 off, admin-only off), GNS3 2.2.61. GNS3 VM disks extracted to E: and **Hyper-V "GNS3 VM" created** (8 GB static, 4 vCPU, nested virtualization). | Owner | — | `Phase01/HCL-009_installs_and_gns3vm.txt`, `HCL-009_optimize_disk2.log` | Uninstall apps; `Remove-VM 'GNS3 VM'` |
| HCL-010 | 2026-11-27 | **GNS3 connected to the GNS3 VM (Hyper-V).** Cleared duplicate and admin-elevated GNS3 instances. Local server on localhost:3080. **V-02 PASS: KVM available inside the GNS3 VM** with VBS/HVCI on. | Owner | — | `Phase01/HCL-010_gns3_gui_to_vm.txt`, `HCL-010_*.jpg` | Preferences → GNS3 VM → untick Enable |
| HCL-011 | 2026-11-27 | **WSL tuning + CIB-Automation.** `.wslconfig` created (14 GB, 10 CPU, 2 GB swap on D:). Ubuntu 26.04 "CIB-Automation" on D:, user `dell` (owner-set password). Ansible 15.0.0 / core 2.22.0 in a venv on Python 3.14.4: ping OK. | Owner | — | `Phase01/HCL-011_wsl_and_ansible.txt` | Delete `.wslconfig`; `wsl --unregister CIB-Automation` |
| HCL-012 | 2026-11-27 | **Phase 2 test footprint.** Containerlab distro: image `quay.io/frrouting/frr:10.7.1` pulled (197 MB, digest `sha256:e995beaa…54d2`); `/root/cib-labs/` created; all CIB labs destroyed afterwards (0 `cib-*` containers or networks left). The owner's mora lab was untouched (started and stopped by WSL as before). The GNS3 VM was shut down gracefully. | Owner ("Start Phase 2") | — | `Phase02/*`, `15_Testing/phase2/PHASE-02_Test_Report_and_Review.md` | `docker rmi quay.io/frrouting/frr:10.7.1`; `rm -rf /root/cib-labs` |
| HCL-013 | 2026-11-27 | **Document-tools venv.** CIB-Automation, user `dell` (no root): `~/venvs/cib-tools` with pypdf 6.21.4 and cryptography 50.0.2 from PyPI, used to inspect PDF permissions. The Ansible venv is untouched. | Owner ("continue phase 3") | — | `Phase03/HCL-013_cib_tools_venv.txt`, `Phase03/EG-FinCSF_v2_permissions.txt` | `rm -rf ~/venvs/cib-tools` |
| HCL-014 | 2026-11-27 | **Phase 4 feasibility labs.** Containerlab distro: `/root/cib-labs/pf01-evpn/` staged; PF-01 and PF-01b labs deployed and destroyed (0 containers and 0 networks left; checked by the scripts). No new images (FRR 10.7.1 reused). | Owner ("Start Phase 4") | — | `Phase04/PF-0*` | `rm -rf /root/cib-labs/pf01-evpn` |

## 2. Device configuration version history

No device configurations exist yet. They begin in Phase 7.

Format, per device file in `09_Device_Configurations/`:

| Device | Version | Date | Phase | Change summary | Validation level | Evidence |
|---|---|---|---|---|---|---|

## 3. Repository releases

| Version | Date | Content |
|---|---|---|
| 0.1.0 | 2026-11-27 | Phase 0: repository skeleton, workstation assessment, examiner review, decision log, source register, host inventory tooling |
| 0.2.0 | 2026-11-27 | Phases 1–2: lab platform installed (HCL-001 to HCL-012), platform tests V-01 to V-09, Phase 1 and Phase 2 reviews |
| 0.3.0 | 2026-11-27 | Phase 3: research findings, business and technical requirements, traceability checker and matrix, DEC-009 to DEC-011, Phase 3 review |
| 0.4.0 | 2026-11-27 | Phase 4: HLD and overview diagram, feasibility tests PF-00/PF-01/PF-01b, DEC-012 to DEC-019, Phase 4 review |
| 0.5.0 | 2026-11-27 | Phase 5: topology source of truth (generator, validator with mutation tests, diagram generator), physical and logical topology, naming standard, DEC-020 to DEC-022, HLD erratum, Phase 5 review. No host changes. |
| 0.5.1 | 2026-11-27 | DEC-020 to DEC-022 approved. **HLD v1.1** (DEC-022: dedicated ATM hub per DC, hub sizing corrected); Phase 5 documents baselined at v1.0. |
| 0.6.0 | 2026-11-27 | Phase 6: IP/VLAN/VRF plan as code (generator, validator I01–I12 with mutation tests, workbook export), IP addressing plan, VLAN/VRF allocation, DEC-023 to DEC-025, Phase 6 review. No host changes (workbook built with the existing Windows Python 3.14 + openpyxl 3.1.5). |
| 0.6.1 | 2026-11-27 | DEC-023 to DEC-025 approved; IP addressing plan and VLAN/VRF allocation baselined at v1.0. |
| 0.6.2 | 2026-11-27 | DEC-008 decided: option (a), keep-alive helper (no `.wslconfig` change). Phase 7 unblocked. |
