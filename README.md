# CIB-Banking-Network

An enterprise banking network reference architecture, inspired by Commercial International Bank (CIB), Egypt, and engineered, emulated, tested and documented at CCIE level.

> **Disclaimer.** This is an academic and engineering reference architecture. It is **not** a reconstruction of CIB's production network. Equipment, addressing, sites, providers, routing protocols and security policies are fictional engineering choices, unless a document explicitly cites a public CIB source. Every document separates **verified public information**, **engineering assumptions** and **proposed design decisions**.

## Status

| Phase | Title | Status |
|---|---|---|
| 0 | Workstation inspection and resource assessment | **Done** |
| 1 | Free software preparation and installation | **Done. Approved** |
| 2 | Software verification and initial lab test | **Done. Approved with conditions** (8 of 9 tests PASS; V-08 moved to Phase 7) |
| 3 | Research and business requirements | **Done. Approved** (DEC-009 to DEC-011 approved; requirements baselined at v1.0) |
| 4 | High-Level Architecture | **Done. Approved** (DEC-012 to DEC-019 approved; HLD baselined v1.0) |
| 5 | Physical and logical topology | **Done. Approved** (DEC-020 to DEC-022 approved; HLD v1.1) |
| 6 | IP addressing, VLANs and VRFs | **Done. Approved** (DEC-023 to DEC-025 approved; plan baselined v1.0; DEC-008 open before Phase 7) |
| 7 to 16 | See `00_Project_Governance/Progress_Report.md` | Not started |

Start with these documents:

- [Progress report](00_Project_Governance/Progress_Report.md)
- [Decision log](00_Project_Governance/Decision_Log.md)
- [Business requirements](02_Business_Requirements/Business_Requirements.md) and [technical requirements](02_Business_Requirements/Technical_Requirements.md)
- [IP addressing plan](05_IP_Addressing/IP_Addressing_Plan.md), [IP plan spreadsheet](05_IP_Addressing/IP_Plan.xlsx), [VLAN/VRF allocation](06_VLAN_and_VRF/VLAN_VRF_Allocation.md) and [Phase 6 review](00_Project_Governance/PHASE-06_Examiner_Review.md)
- [Physical topology](07_Physical_Topology/Physical_Topology.md), [logical topology](08_Logical_Topology/Logical_Topology.md) and [Phase 5 review](00_Project_Governance/PHASE-05_Examiner_Review.md)
- [High-Level Design](03_High_Level_Design/HLD.md) and [Phase 4 review](00_Project_Governance/PHASE-04_Examiner_Review.md)
- [Phase 2 test report](15_Testing/phase2/PHASE-02_Test_Report_and_Review.md) and [Phase 3 review](00_Project_Governance/PHASE-03_Examiner_Review.md)

## Lab platform (DEC-001, approved 2026-11-27)

| Layer | Component |
|---|---|
| Host | Dell Latitude 7430 · i7-1265U (2P + 8E) · 32 GB · 1 TB NVMe · Windows 11 Pro 26H2, with VBS and Memory Integrity **on** |
| Hypervisor | Windows hypervisor only: Hyper-V VMs and WSL2 |
| Primary engine | Containerlab 0.83 in WSL2, running FRRouting 10.7 and Linux nodes |
| Appliance / GUI engine | GNS3 2.2.61 with the GNS3 VM on Hyper-V (nested KVM) |
| Cisco IOS syntax | Cisco Packet Tracer 9.0 (simulator) |
| Tooling | Wireshark 4.6 + Npcap, draw.io 32.7, VS Code, Git, Python 3.14, Ansible 15 (in WSL) |

Every tool is free within its licence. No vendor OS image is stored in this repository; `.gitignore` enforces this.

## Repository structure

| Folder | Content |
|---|---|
| `00_Project_Governance/` | Phase reports, examiner reviews, decision log, progress report, change history |
| `01_Research/` | Source register and research notes |
| `02_Business_Requirements/` | Business and technical requirements (Phase 3) |
| `03_High_Level_Design/` / `04_Low_Level_Design/` | HLD and LLD |
| `05_IP_Addressing/` / `06_VLAN_and_VRF/` | Addressing plan, VLAN/VRF allocation, validators |
| `07_Physical_Topology/` / `08_Logical_Topology/` | draw.io diagrams |
| `09_Device_Configurations/` | One file per device, with a platform and version header |
| `10_GNS3_Labs/` · `11_Packet_Tracer/` · `12_CML_Labs/` · `13_Containerlab/` | Lab sources per engine |
| `14_Automation/` | Python, Ansible and host scripts |
| `15_Testing/` · `16_Wireshark_Captures/` · `17_Troubleshooting/` | Test matrix, captures, runbooks |
| `18_Screenshots_and_Evidence/` | Execution evidence per phase |
| `19_Final_Documentation/` · `20_Final_Presentation/` | Final deliverables |

## Conventions

- **Evidence tags:**
  - **[V]** verified on the host
  - **[P]** published by the vendor
  - **[I]** inferred
  - **[E]** estimate
  - **[U]** unverified
- **Device configurations** (from Phase 7) start with a header block containing: device name, role, platform/image, OS version, lab, and **Validation Level**. The Validation Level is one of:
  - `EMULATED`: run on a real NOS image
  - `SIMULATED`: run in Packet Tracer
  - `DOCUMENTED`: reference syntax only, not executed
- **No test is reported as passed without saved evidence** in `18_Screenshots_and_Evidence/`.

## Re-running the host inventory

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\14_Automation\host\Get-LabHostInventory.ps1 -OutFile .\18_Screenshots_and_Evidence\Phase01\host_inventory_pre.txt
```

The script is read-only and needs no administrator rights.
