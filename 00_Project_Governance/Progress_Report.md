# Progress Report

Last updated: **2026-11-27**

## Phase status

| Phase | Title | Status | Gate evidence |
|---|---|---|---|
| 0 | Workstation inspection and resource assessment | **Done. Awaiting owner review.** | `PHASE-00_Workstation_Assessment.md`, `PHASE-00_Examiner_Review.md`, `18_.../Phase00/*` |
| 1 | Free software preparation and installation | **In progress**: EC-1 to EC-4 met (EC-4 without a restore point; System Protection off) | HCL-001 to HCL-008 |
| 2 | Software verification and initial lab test | Not started | V-01 to V-09 defined |
| 3 | Research and business requirements | Not started | — |
| 4 | High-Level Architecture | Not started | — |
| 5 | Physical and logical topology | Not started | — |
| 6 | IP addressing, VLANs and VRFs | Not started | — |
| 7 | Campus network implementation | Not started | — |
| 8 | WAN implementation | Not started | — |
| 9 | Banking branch implementation | Not started | — |
| 10 | Data Center and DR implementation | Not started | — |
| 11 | Security implementation | Not started | — |
| 12 | Enterprise integration | Not started | — |
| 13 | Automation | Not started | — |
| 14 | Testing and troubleshooting | Not started | — |
| 15 | Independent engineering review | Not started | — |
| 16 | Final documentation and presentation | Not started | — |

## Phase 0 summary

- **Done:**
  - Read-only inspection of hardware, OS, VBS, virtualization, storage, software and WSL.
  - Version and licence checks against official sources.
  - Deliverables A to F.
  - Decision log entries DEC-001 to DEC-006.
  - Source register.
  - Examiner review.
  - Re-runnable inventory script.
- **Host changes made:** none. The Containerlab distro was started briefly for inspection and then returned to Stopped (documented in the evidence file).
- **Limitations:** VT-x firmware state is inferred (accepted). KVM availability in the GNS3 VM and in WSL2 has not been tested. Capacity figures are estimates.

## Waiting on the project owner

| # | Item | Needed for |
|---|---|---|
| 1 | ~~Approve or reject DEC-001~~: **approved 2026-11-27** | Phase 1 |
| 2 | ~~Choose DEC-004~~: **approved 2026-11-27**, option (a): upgrade to 26H1u1 and keep the VMs. **Your action:** download the 26H1u1 Windows installer from the Broadcom Support Portal (free account). | Phase 1 |
| 3 | Free C: to at least 25 GB. DEC-007 approved. **Copy and verify done (HCL-001)**: both VMs are on G: and D:, SHA-256 identical. The originals are deleted only after the boot test that follows the VMware upgrade, which takes C: to about 38 GB. | Phase 1 |
| 4b | **Your action:** download the VMware Workstation Pro 26H1u1 Windows installer from the Broadcom Support Portal and tell me the file path | Phase 1 |
| 4 | ~~Approve backups F.1~~: **done (HCL-002)**. The WSL export is verified. A restore point is impossible because System Protection is off on C:. Stage 2 relies on feature-level rollback instead. Decide on System Protection after C: has been freed. | Phase 1 |
| 5 | Optional: check the Packet Tracer build on Skills for All | Phase 2 |

## Phase 1 execution log

| Step | Status | Evidence |
|---|---|---|
| F.1 Backups | Done (restore point not possible) | HCL-002 |
| F.2 Hyper-V role + WHP + Hyper-V Administrators | **Done and verified after reboot** | HCL-003 |
| DEC-007 stage 1: copy and verify VMs | Done | HCL-001 |
| F.3 VMware 26H1u1 upgrade | **Done and verified** (26.0.1, VMnet adapters fixed). CEIP disabled by the owner (per-user preference). | HCL-005, HCL-006 |
| DEC-007 stage 2: boot test, remove originals | **Done**: both VMs boot from D:/G:; originals deleted; **C: 36.8 GB free (EC-3 met)** | HCL-007, HCL-008 |
| F.4 WSL tuning | **Done**: `.wslconfig` 14 GB / 10 CPU / 2 GB swap on D: (verified in the distro) | HCL-011 |
| F.5 CIB-Automation (Ubuntu 26.04) + Ansible | **Done**: ansible 15.0.0 / core 2.22.0, ping OK | HCL-011 |
| F.5 Applications: downloads | **Done, all verified** (Wireshark, draw.io, GNS3, GNS3 VM) | HCL-004 |
| F.5 Applications: installs | **Done**: draw.io 32.7.4, Wireshark 4.6.10, Npcap 1.90, GNS3 2.2.61 | HCL-009 |
| F.5 GNS3 VM (Hyper-V) + GNS3 connection | **Done**: connected; **V-02 PASS (KVM in the GNS3 VM)** | HCL-009, HCL-010 |

## Next engineering dependency

Phase 1 runbook execution: Hyper-V role, then applications, then WSL tuning. The Phase 2 gate (V-02 and V-03 nested KVM tests) then confirms or overturns DEC-001.
