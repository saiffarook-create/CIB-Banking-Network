# PHASE 1: Independent Technical Review Report

| Field | Value |
|---|---|
| Document ID | CIB-NET-GOV-P01-REV |
| Reviewed | Host change log HCL-001 to HCL-011, evidence in `18_Screenshots_and_Evidence/Phase01/`, DEC-001 to DEC-007 |
| Reviewer role | Independent CCIE examiner (adversarial review) |
| Date | 2026-11-27 |
| **Verdict** | **Phase 1 APPROVED. Phase 2 may start.** Conditions are carried forward below. |

## 1. Entry and exit criteria

| ID | Criterion | Evidence | Result |
|---|---|---|---|
| EC-1 | DEC-001 approved | Decision log | ✅ |
| EC-2 | DEC-004 decided | Decision log; HCL-006 | ✅ (upgrade to 26H1u1) |
| EC-3 | C: has at least 25 GB free | HCL-008 (36.8 GB); now about 25 GB | ✅ but **at the floor** (see P1-04) |
| EC-4 | Backups | HCL-002 | ⚠️ WSL export ✅; **no restore point** (System Protection off) |
| Exit | Every planned tool installed **and verified by a functional test**, not just by an installer exit code | HCL-004/005/006/009/010/011 | ✅ |

## 2. Findings

Severity levels:

- **Major**: blocks a gate.
- **Minor**: must be tracked.
- **Obs**: an observation.

| ID | Sev. | Finding | Challenge / evidence | Disposition |
|---|---|---|---|---|
| P1-01 | Minor | No System Restore point exists; System Protection is off on C:. | Feature changes relied on feature-level rollback. That worked, but it is weaker than a restore point. | Owner decision: enable System Protection with a capped size (for example 5 GB) once C: has headroom. **Open.** |
| P1-02 | Minor | VMware Tools is not running inside arian747 (and Windows 7 has none). "Shut Down Guest" silently fell back to a hard power-off. | HCL-007 logs: "Unable to do soft power off… Trying hard powerOff". | Owner VMs, not lab-critical. Repair Tools in arian747 when convenient. **Open (advisory).** |
| P1-03 | Obs | Installer side effects. GNS3's all-in-one installer (a) downgraded Wireshark/Npcap; (b) launched GNS3 **elevated**; (c) downloaded the unused VMware GNS3 VM zip (0.85 GB). | HCL-009/010. All remediated except (c), which is the owner's file. | Lesson recorded: verify versions after every bundle install; never let an elevated installer launch the app. **Closed.** |
| P1-04 | Minor | Disk headroom is tight on every volume: C: ~25 GB, D: ~16.5 GB, E: ~25.3 GB, G: ~18.6 GB. The GNS3 data disk (16.8 GB) cannot be compacted from Windows. About 8.5 GB on C: belongs to the Claude app's sandbox VM. | Re-measured at every step. | Measure free space at every phase gate. Do not pull large NOS images without a space check. **Open (monitor).** |
| P1-05 | Obs | VMware VMs boot far slower under ULM (arian747: about 16 min, against 3 min 20 s native). | Expected consequence of DEC-001 (Memory Integrity kept on). | Accepted trade-off. **Closed.** |
| P1-06 | Obs | Telemetry: VMware CEIP **off**; Ubuntu Insights **on** (owner's answer); GNS3 crash-report setting **not yet reviewed**. | HCL-006, HCL-011. | Review the GNS3 setting in Phase 2. **Open.** |
| P1-07 | Obs | The GNS3 VM compute API (`172.26.33.100:80`) is unauthenticated. | Reachable only via the Hyper-V Default Switch (host-only NAT). | Acceptable for a lab; revisit if the switch type changes. **Closed.** |
| P1-08 | Obs | Npcap `admin_only` is off, against the Npcap guide's recommendation. | Deliberate, so that the Wireshark dissectors never run elevated. | Documented trade-off. **Closed.** |

## 3. Phase 0 findings: status update

| ID | Status after Phase 1 |
|---|---|
| EX-01 (nested KVM unproven) | **Retired** (updated in Phase 2): V-02 PASS, KVM inside the GNS3 VM (HCL-010), and V-03 PASS, KVM inside WSL2 (`Phase02/V-03_kvm_wsl.txt`). |
| EX-02 (C: free space) | **Closed** (HCL-008). |
| EX-03 (Cisco-native coverage gap) | Open by design (CML deferred). Validation Level labels apply from Phase 7. |
| EX-05 (VMware needs WHP) | **Closed**: WHP enabled; VMs run in ULM mode (HCL-003/007). |
| EX-07 (Packet Tracer currency) | Open: 9.0.0.810 installed; the official latest build is not confirmed. |
| EX-08 (Docker 27.5.1 in the Containerlab distro) | **Closed** (updated in Phase 2): handled V-04, V-05 and V-09 without fault; re-evaluate only if a NOS image needs a newer engine (P2-06). |
| EX-09 (GNS3 zip unread) | **Closed**: scripts read; a reviewed replacement was used (HCL-009). |
| EX-10 (Ansible on Windows) | **Closed / moot**: the control node is in WSL (DEC-005, HCL-011). |
| EX-11 (GNS3 VM networking on Wi-Fi) | **Closed**: Default Switch (NAT), V-02 PASS. |

## 4. Gate decision

Phase 1 is approved. Phase 2 must execute V-03 to V-09 with saved evidence before any lab design work (Phase 4 onwards) depends on the platform.
