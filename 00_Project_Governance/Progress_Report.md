# Progress Report

Last updated: **2026-11-27**

## Phase status

| Phase | Title | Status | Gate evidence |
|---|---|---|---|
| 0 | Workstation inspection and resource assessment | **Done. Awaiting owner review.** | `PHASE-00_Workstation_Assessment.md`, `PHASE-00_Examiner_Review.md`, `18_.../Phase00/*` |
| 1 | Free software preparation and installation | **Done. Approved** (`PHASE-01_Examiner_Review.md`) | HCL-001 to HCL-011 |
| 2 | Software verification and initial lab test | **Done. Approved with conditions**: 8 PASS, V-08 deferred, DEC-008 open | `15_Testing/phase2/PHASE-02_Test_Report_and_Review.md` |
| 3 | Research and business requirements | **In progress.** Done: research findings, business requirements (BR-01 to BR-26), technical requirements (TRs, tests T-01 to T-27). Remaining: `build_rtm.py` + traceability CSV (referenced but not yet written), source register S-025 to S-042, DEC-009/010/011 entries, examiner review | `01_Research/PHASE-03_Research_Findings.md`, `02_Business_Requirements/*` |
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

## Phase 2 summary

- **Result:** 8 of 9 tests PASS with saved evidence; V-08 (Packet Tracer) deferred to Phase 7. Full report: `15_Testing/phase2/PHASE-02_Test_Report_and_Review.md`.
- **DEC-001 confirmed:** KVM works both inside the GNS3 VM (V-02) and inside WSL2 (V-03), with VBS/HVCI left on.
- **Capacity (measured, replaces the Phase 0 estimate):** about 19 MiB of container memory per FRR router (about 21 MiB including kernel overhead); 30 routers deployed in 7.5 s and converged in about 15 s.
- **New owner decision:** DEC-008, lab persistence when WSL idle-stops a distro (P2-01).

## Next engineering dependency

Phase 3 (research and business requirements) is documentation work and does not depend on DEC-008. DEC-008 must be decided before Phase 7 builds the first long-running lab.
