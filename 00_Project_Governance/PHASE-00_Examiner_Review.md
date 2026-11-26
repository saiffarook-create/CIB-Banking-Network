# PHASE 0: Independent Technical Review Report

| Field | Value |
|---|---|
| Document ID | CIB-NET-GOV-P00-REV |
| Reviewed artefact | `PHASE-00_Workstation_Assessment.md` v1.0, `Decision_Log.md` (DEC-001 to DEC-006), evidence files in `18_Screenshots_and_Evidence/Phase00/` |
| Reviewer role | Independent CCIE examiner (adversarial review) |
| Date | 2026-11-27 |
| **Verdict** | **Documentation APPROVED WITH CONDITIONS. Phase 1 entry NOT yet authorised.** |

## 1. Coverage against the brief (section 2, "First, inspect…")

| Required item | Delivered | Evidence quality |
|---|---|---|
| Exact CPU model | i7-1265U | Measured |
| Available RAM | 32 GB installed, 31.44 GB visible, 15.7 GB free | Measured |
| Windows edition and version | 11 Pro 26H2, build 26300.9974 | Measured |
| SSD and disk space | 1 TB NVMe; per-volume free space | Measured |
| Hardware virtualization support | VT-x + EPT | Published + inferred |
| VT-x enabled | Yes | **Inferred** (see EX-04) |
| Hyper-V / WHP state | Both disabled; Virtual Machine Platform enabled | Measured |
| VBS state | Running: HVCI + HVPT | Measured |
| Installed virtualization software | VMware 17.6.3, WSL 3.0.5 + Containerlab | Measured |
| Installed network simulation software | Packet Tracer 9.0.0, containerlab 0.83.0 | Measured |
| Deliverables A to F | All present | — |

## 2. Findings

Severity levels:

- **Major**: blocks a phase gate or undermines the architecture.
- **Minor**: must be closed in the stated phase.
- **Obs**: an observation outside lab scope.

| ID | Sev. | Finding | Challenge | Required action | Status |
|---|---|---|---|---|---|
| EX-01 | **Major** | DEC-001 depends on two capabilities that have not been tested: nested KVM in a Hyper-V GNS3 VM, and `/dev/kvm` in WSL2. | If both fail, no QEMU appliance (OPNsense HA for LAB 5) can run under Option 1. The recommendation would then fall back to a security trade-off. | Make V-02 and V-03 **Phase 2 gate criteria**. DEC-001 is re-confirmed only after they pass. | Open |
| EX-02 | **Major** | C: has about 9 GB free (5 %). | Installers, Windows Update and the page file all compete for C:. A full C: during a Hyper-V or VMware install risks a failed install and an unstable host. | EC-3: at least 25 GB free before Phase 1. | Open |
| EX-03 | **Major** | With CML deferred, Cisco evidence comes only from Packet Tracer, which is a simulator. | The brief forbids imaginary CLI. A Cisco IOS-XE config that Packet Tracer cannot parse would be unvalidated. | From Phase 7, every config header carries a **Validation Level**: `EMULATED` (real NOS image), `SIMULATED` (Packet Tracer), or `DOCUMENTED` (reference syntax only, not executed). Re-assess CML at the Phase 2 gate. | Open |
| EX-04 | Minor | "VT-x enabled in firmware" is inferred, not observed. | Is the inference sound? Yes. VBS status 2 is not achievable without VT-x and SLAT, and the WSL2 guest sees `vmx`. The WMI `False` is a documented side effect of running as a root-partition guest. | None. The inference is accepted as conclusive. | **Accepted** |
| EX-05 | Minor | The claims that VMware Host VBS mode needs WHP, and that VMs "may not power on" now, are marked [U]. | DEC-004 option (a) depends on this. | Verify while executing DEC-004 (upgrade path), and record the result. | Open |
| EX-06 | Minor | Per-node memory figures (FRR, SR Linux, cEOS, OPNsense) and the "6 to 10 QEMU vs. dozens of containers" ceiling are estimates. | Section E.1 uses them for capacity profiles. | Replace them with V-09 measurements in Phase 2 and update E.1. | Open |
| EX-07 | Minor | Packet Tracer currency is unknown (a 9.0.1 build is reported only by an unofficial source). | A stale simulator may lack features needed for LAB 1. | You check the official Skills for All page and report the build shown. | Open |
| EX-08 | Minor | Docker Engine 27.5.1 in the Containerlab distro was not checked for currency. That distro also hosts your unrelated mora lab. | Upgrading it in place could break your other project. Not upgrading may miss fixes that containerlab relies on. | Phase 2 decision, taken **after** the F.1 backup export. | Open |
| EX-09 | Minor | The GNS3 Hyper-V import procedure (zip contents) has not been read. | Plan step 5.4 is incomplete until it is. | Read the zip contents before execution. No script runs unreviewed. | Open, by design |
| EX-10 | Minor | Source S-019 (Ansible control node not supported on Windows) was not re-fetched. | DEC-005 rests partly on it. | Re-fetch in Phase 1. | Open |
| EX-11 | Minor | GNS3 VM networking on a Wi-Fi-only host is not yet designed. | An external vSwitch bridged to Wi-Fi is a known failure mode. | Specify the Hyper-V switch type (Default Switch / internal) in the Phase 1 runbook. | Open |
| EX-12 | Obs | Secure Boot is **off**, BitLocker is **off** and Defender Tamper Protection is **off** on the host. | Lab configurations, backups and later lab credentials will live on this unencrypted disk. VBS without Secure Boot is weaker against pre-boot tampering. | Recommended independently of the lab, in this order: (1) enable Secure Boot in Dell BIOS setup; (2) enable Tamper Protection; (3) **then** enable BitLocker, so that it seals against the final boot configuration. Your decision; not a Phase 1 prerequisite. | Advisory |
| EX-13 | Obs | Personal VMware VMs (28.9 GB) sit in a OneDrive work-account folder. | Storage pressure on C:, plus data governance (personal VMs syncing into an organisation's tenant). | Your decision (assessment E.2, option 1). | Advisory |
| EX-14 | Obs | A U-series CPU in a thin chassis will throttle under sustained load. | Convergence-timing tests (Phase 14) can be distorted by host throttling. | V-09 records CPU clock and temperature over 15 minutes of sustained load. Failover timing tests always report host load alongside the result. | Advisory |
| EX-15 | Minor | The inspection booted the Containerlab distro and auto-started 27 containers of the unrelated lab. | Uncontrolled side effects on your other work. | It was restored immediately. `wsl_lab_inspect.sh` now carries a warning, and the procedure ends with `wsl --terminate`. | **Closed** |

## 3. Challenges to the brief, recorded for the project owner

1. **"VMware Workstation Pro as the preferred desktop hypervisor."** This is rejected for lab duty on this host (DEC-001). It would cost either nested virtualization or Memory Integrity.
2. **"GNS3 as primary network emulation platform."** The proposal is to demote GNS3 to secondary (DEC-002). On a 15 W, two-performance-core CPU, a container-first design is the engineering-correct choice. GNS3 remains essential for appliance labs and presentation.
3. **"Cisco Modeling Labs Free."** Deferred (DEC-003) for licensing-compatible platform and disk reasons, not for preference.

## 4. Gate decision

- **Phase 0:** complete as a documentation phase, with conditions EX-01 to EX-03 carried forward.
- **Phase 1 may start only when:**
  - DEC-001 is approved;
  - DEC-004 is decided;
  - C: has at least 25 GB free;
  - the F.1 backups exist.
