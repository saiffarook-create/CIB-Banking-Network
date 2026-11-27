# Progress Report

Last updated: **2026-11-27**

## Phase status

| Phase | Title | Status | Gate evidence |
|---|---|---|---|
| 0 | Workstation inspection and resource assessment | **Done.** Owner proceeded on the approved decisions (DEC-001, DEC-004, DEC-007) | `PHASE-00_Workstation_Assessment.md`, `PHASE-00_Examiner_Review.md`, `18_.../Phase00/*` |
| 1 | Free software preparation and installation | **Done. Approved** (`PHASE-01_Examiner_Review.md`) | HCL-001 to HCL-011 |
| 2 | Software verification and initial lab test | **Done. Approved with conditions**: 8 PASS, V-08 deferred to Phase 7; DEC-008 decided (option a) | `15_Testing/phase2/PHASE-02_Test_Report_and_Review.md` |
| 3 | Research and business requirements | **Done. Approved**: DEC-009, DEC-010, DEC-011 approved by the owner 2026-11-27 (Phase 11 conditions P3-02, P3-07 remain) | `PHASE-03_Examiner_Review.md`, `01_Research/PHASE-03_Research_Findings.md`, `02_Business_Requirements/*` |
| 4 | High-Level Architecture | **Done. Approved**: DEC-012 to DEC-019 approved 2026-11-27; HLD baselined v1.0 (PF-02 to PF-05 remain at their phases) | `03_High_Level_Design/HLD.md`, `PHASE-04_Examiner_Review.md`, PF-00/01/01b |
| 5 | Physical and logical topology | **Done. Approved**: DEC-020 to DEC-022 approved 2026-11-27; HLD v1.1 | `07_Physical_Topology/`, `08_Logical_Topology/`, `PHASE-05_Examiner_Review.md` |
| 6 | IP addressing, VLANs and VRFs | **Done. Approved**: DEC-023 to DEC-025 approved 2026-11-27; plan baselined v1.0 | `05_IP_Addressing/`, `06_VLAN_and_VRF/`, `PHASE-06_Examiner_Review.md` |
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

Phase 0 and Phase 1 owner items are all closed (DEC-001, DEC-004, DEC-007 approved and implemented).

| # | Item | Needed before |
|---|---|---|
| 1 | ~~DEC-009~~: **approved 2026-11-27** | Phase 4 |
| 2 | ~~DEC-010~~: **approved 2026-11-27** | Phase 4 |
| 3 | ~~DEC-011~~: **approved 2026-11-27** | Phase 4 |
| 4 | ~~DEC-008~~: **decided 2026-11-27**, option (a): keep-alive helper (no `.wslconfig` change) | Phase 7 |
| 7 | ~~DEC-012 to DEC-019~~: **approved 2026-11-27** | Phase 5 |
| 8 | ~~DEC-020 to DEC-022~~: **approved 2026-11-27** (HLD updated to v1.1) | Phase 6 |
| 9 | ~~DEC-023 to DEC-025~~: **approved 2026-11-27** | Phase 7 |
| 5 | Optional: save CIB's FY25 earnings release and 2025 annual report from your own browser, so the [P*] figures can be re-read (P3-01) | non-blocking |
| 6 | Optional privacy choices: GNS3 crash reports (`report_errors = True`), Ubuntu Insights consent, System Protection on C:, deleting the unused GNS3 VMware zip | non-blocking |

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

## Phase 3 summary

- **Research:** CIB public scale facts (tagged [P*], CIB's site is CAPTCHA-protected); CBE framework **EG-FinCSF v2.0** verified (388 controls, public, view-only PDF obtained); current versions of NIST CSF 2.0, PCI DSS v4.0.1, SWIFT CSCF v2026/v2027.
- **Requirements:** 26 business requirements, 67 technical requirements, 27 tests. The traceability checker found 4 uncovered BRs on its first run; fixed; second run PASS (26/26 covered).
- **Decisions:** DEC-009 (scale), DEC-010 (compliance scope), DEC-011 (targets), all **approved by the owner on 2026-11-27**.
- **Host change:** HCL-013, a user-level document-tools venv in CIB-Automation.

## Phase 4 summary

- **Feasibility first:** PF-00 (platform preflight, 10/10 after fixing one harness error), PF-01 (EVPN-VXLAN, 13/13), PF-01b (silent failure: 9.2 s without BFD vs 0.8 s with BFD).
- **HLD:** campus, WAN, DC/DR, segmentation (9 VRFs), routing domains, Internet edge, partners, SWIFT, management, resilience table, scaling model, lab mapping; overview diagram (draw.io + PNG).
- **Decisions:** DEC-012 to DEC-019, all **approved by the owner on 2026-11-27**; HLD baselined at v1.0.
- **Open platform proofs:** PF-02 (Phase 8), PF-03 (Phase 11), PF-04 (Phase 10), PF-05 (Phase 7).

## Phase 5 summary

- **Source of truth as code:** 16 sites, 94 devices, 214 cables, 142 adjacencies generated from templates (`sot_build.py`).
- **Validator:** 21 rules (design rules R01–R18, diagram rules D01–D03), **21/21 PASS**; mutation-tested **11/11** after the mutation tests exposed and fixed a validator crash.
- **Diagrams:** 7 physical + 2 logical, generated from the data and visually reviewed; AS relationships as a generated table.
- **Found by computation:** HLD v1.0 hub sizing undercounted (2,910 tunnels per Internet hub) → erratum + DEC-022.

## Phase 6 summary

- **IP plan as code:** 115 blocks, 57 subnets, 594 interface addresses, 38 summaries, 86 VLANs, 10 VRFs generated from rules and the Phase 5 inventory (`ipam_build.py`).
- **Validation (T-23):** 12 rules, **12/12 PASS**, including the brief's duplicate/overlap detection; mutation-tested **15/15**.
- **Central spreadsheet:** `05_IP_Addressing/IP_Plan.xlsx` (read-only export of the validated CSVs, no formulas).
- **Caught in review:** two wrong numbers in the draft documents, corrected against the data.

## Next engineering dependency

**Phase 7 (campus implementation) is unblocked.** DEC-023 to DEC-025 were approved and DEC-008 was decided (option a, keep-alive helper) on 2026-11-27. Phase 7 opens with the lab helper (keep-alive + deploy + link verification), then LAB 1 and V-08 (Packet Tracer), and PF-05 (FHRP timing). The five Phase 3 platform challenges are settled in the HLD: routed vs Layer 2 access (DEC-012), SD-WAN honesty (DEC-013), EVPN-VXLAN proven (PF-01), guest breakout (DEC-018), MPLS encryption (DEC-013); firewall HA is PF-03.
