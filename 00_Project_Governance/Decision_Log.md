# Engineering Decision Log

Every significant decision is recorded here in a fixed format. The status is one of **Proposed**, **Approved**, **Rejected** or **Superseded**. Only the project owner moves a decision to Approved.

| ID | Title | Phase | Status | Date |
|---|---|---|---|---|
| DEC-001 | Single-hypervisor lab platform (Windows hypervisor) | 0 | **Approved** (re-confirm at Phase 2 gate) | 2026-11-27 |
| DEC-002 | Containerlab/FRR as primary engine; GNS3 secondary | 0 | **Proposed** | 2026-11-27 |
| DEC-003 | Defer Cisco Modeling Labs Free | 0 | **Proposed** | 2026-11-27 |
| DEC-004 | Disposition of VMware Workstation 17.6.3 | 0 | **Owner choice needed** | 2026-11-27 |
| DEC-005 | Ansible control node in a dedicated WSL distro without Docker | 0 | **Proposed** | 2026-11-27 |
| DEC-006 | CIB lab management subnet must not overlap 172.20.20.0/24 | 0 | **Proposed** (subnet chosen in Phase 6) | 2026-11-27 |

---

## DEC-001: Single-hypervisor lab platform

| Field | Content |
|---|---|
| Design objective | A stable lab host that can run hardware-accelerated network appliances without weakening Windows security. |
| Business requirement | The brief says to preserve Windows security protections wherever possible, to avoid installing multiple competing hypervisors, and to spend nothing. |
| Technical reasoning | VBS, Memory Integrity (HVCI) and HVPT are running, so the Windows hypervisor owns VT-x [V]. VMware then runs in Host VBS mode through the WHP API. In that mode VMware cannot expose VT-x/EPT to its guests, so a GNS3 VM or CML VM inside VMware gets no KVM acceleration [P: Broadcom KB 389469]. Hyper-V can expose nested virtualization to its own guests [P], and WSL2 already receives VT-x [V]. The hypervisor is already loaded, so enabling the Hyper-V role adds management tooling, not another hypervisor layer [I]. |
| Alternatives considered | (2) Turn off HVCI, HVPT and the hypervisor so VMware runs natively. (3) A second boot entry with the hypervisor off, used for lab sessions. |
| Selected approach | **Option 1:** the Windows hypervisor only. Use WSL2 for container labs and Hyper-V for the GNS3 VM with nested virtualization. Keep Option 3 as a documented fallback. |
| Advantages | Security posture unchanged. The existing WSL/Containerlab lab keeps working. One virtual-networking stack. Fully reversible. Costs nothing. |
| Disadvantages | CML-Free is not officially supported on Hyper-V. Existing VMware VMs become slower, because they run in Host VBS mode. GNS3's Hyper-V integration is less widely used than its VMware integration. |
| Failure scenarios | (a) Nested KVM in the GNS3 VM on Hyper-V is too slow or unstable. Fallback: run QEMU nodes through KVM in WSL2 (V-03). (b) `/dev/kvm` cannot be enabled in WSL2. Mitigation: GNS3 VM covers QEMU workloads. (c) Both fail. Escalate to Option 3, with your approval. |
| Validation approach | Phase 2 tests V-01, V-02, V-03 and V-09. |
| Sources | S-003, S-004, S-020, S-021, S-007 (see `01_Research/Source_Register.md`) |
| Approval | **Approved by the project owner on 2026-11-27.** Per examiner finding EX-01, the decision is re-confirmed at the Phase 2 gate once tests V-02 (KVM in the GNS3 VM) and V-03 (KVM in WSL2) have run. If both fail, the fallback in "Failure scenarios" is brought back to the owner. |

## DEC-002: Containerlab/FRR primary, GNS3 secondary

| Field | Content |
|---|---|
| Design objective | Maximise the number of realistic routing nodes per unit of CPU and RAM, and keep topologies reproducible. |
| Business requirement | The project must run on a 32 GB laptop, be tracked in Git, and support automation and evidence-based testing. |
| Technical reasoning | The i7-1265U has two fast cores and a 15 W base power [P]. Containers share one kernel and use almost no idle CPU, whereas every QEMU appliance is a full VM [E]. Containerlab topologies are YAML files that can be diffed, reviewed and redeployed. GNS3 is still the best tool for QEMU appliances (OPNsense HA) and for visual demonstrations. |
| Alternatives considered | GNS3 as the primary engine (as the brief states). Packet Tracer only. CML only. |
| Selected approach | Containerlab is primary for LAB 2, 3, 4 and 6. GNS3 is used for appliance labs (LAB 5) and presentation. Packet Tracer is used for Cisco IOS campus syntax (LAB 1). |
| Advantages | 5 to 10 times more nodes for the same resources [E]. Topologies as code. Native fit with Ansible and Nornir. |
| Disadvantages | FRR's CLI is close to IOS but not identical, so every config file must state the platform explicitly. There is less GUI drag-and-drop. |
| Failure scenarios | A required feature (for example a Cisco-specific HSRP behaviour) is missing in FRR. In that case it is shown in Packet Tracer or CML, or documented conceptually, and labelled as such. |
| Validation approach | V-04 smoke test, then each lab's test matrix. |
| Sources | S-011, S-012, S-013, S-022 |

## DEC-003: Defer CML-Free

| Field | Content |
|---|---|
| Design objective | Cisco-native validation (IOL, IOL-L2, ASAv) where it adds real value. |
| Business requirement | The brief asks for "small-scale Cisco-native validation" within the licence terms. |
| Technical reasoning | CML-Free 2.11 is officially supported only on VMware or bare metal and needs VT-x/EPT exposed to the CML VM [P]. That is not possible under DEC-001. It also needs 32 GB or more of disk plus a refplat ISO over 10 GB [P], and no volume has 45 to 50 GB free [V]. Telemetry cannot be disabled [P]. |
| Alternatives considered | Install now through the community Hyper-V guide (unsupported). Install under Option 3 (security trade-off). |
| Selected approach | Defer. Revisit after Phase 2, once disk has been freed and nested-virtualization performance is known. |
| Advantages | Avoids an unsupported install and a disk-full risk. |
| Disadvantages | Until then, Cisco IOS evidence comes from Packet Tracer, which is a simulator. |
| Failure scenarios | No path to Cisco-native images. All Cisco configs are then labelled "syntax-validated in Packet Tracer" or "documented, not emulated". |
| Validation approach | A re-assessment gate at the end of Phase 2. |
| Sources | S-008, S-009, S-010 |

## DEC-004: VMware Workstation 17.6.3 disposition (owner choice)

| Field | Content |
|---|---|
| Design objective | Do not leave a vulnerable hypervisor installed. |
| Business requirement | Preserve security. Do not install competing hypervisors unnecessarily. |
| Technical reasoning | 17.6.3 falls within the affected range of VMSA-2025-0013 (fixed in 17.6.4) [P]. Later advisories were fixed in 25H2u1 and 26H1u1 [P]. You have three VMware VMs (Kali, arian747, Windows 7) [V] that are not part of this project. |
| Alternatives considered | (a) Upgrade to 26H1u1 and keep it for your existing VMs only. (b) Uninstall it. (c) Leave it as it is. **Option (c) is rejected.** |
| Selected approach | **Your choice between (a) and (b).** Recommendation: (a) if you still use those VMs, otherwise (b). |
| Advantages | (a) keeps your VMs. (b) gives the smallest attack surface. |
| Disadvantages | (a) needs Windows Hypervisor Platform enabled, and the VMs run slower. (b) leaves the VMs unbootable until VMware is reinstalled. |
| Failure scenarios | The upgrade fails or the VMs will not start in Host VBS mode. Roll back by uninstalling. The VM files stay untouched. |
| Validation approach | Inventory shows the new version; one VM powers on. |
| Sources | S-001, S-002, S-005 |

## DEC-005: Ansible control node location

| Field | Content |
|---|---|
| Design objective | A supported, isolated automation environment that runs as a non-root user. |
| Business requirement | Python, Ansible and Git automation (brief section 8). |
| Technical reasoning | Windows is not a supported Ansible control node [P, to re-verify]. ansible-core 2.22 needs Python ≥ 3.13 [P]. Debian 12 in the Containerlab distro ships Python 3.11 [P, verify in Phase 1]. That distro runs as root and also hosts your unrelated mora lab [V]. WSL2 distros share one network namespace, so a second distro can reach containerlab management IPs. For the same reason, it must not run its own Docker daemon [I]. |
| Alternatives considered | A venv with uv-managed Python inside the Containerlab distro. Pin an older ansible-core that supports Python 3.11. |
| Selected approach | A new WSL distro "CIB-Automation" (Ubuntu LTS) on E:, without Docker, running as a non-root user with a project venv. |
| Advantages | Clean separation from the lab runtime and from the mora project. Current Ansible. Least privilege. |
| Disadvantages | One more distro to maintain, and about 5 GB of disk. |
| Failure scenarios | The Ubuntu image's Python is below 3.13. Fallback: install Python 3.13+ with uv inside the venv. |
| Validation approach | V-07. |
| Sources | S-018, S-019, S-020 |

## DEC-006: Lab management subnet separation

| Field | Content |
|---|---|
| Design objective | No address overlap between CIB labs and the existing mora lab. |
| Business requirement | IP addressing must have no overlapping prefixes (brief section 10). |
| Technical reasoning | The mora lab uses containerlab's default management network 172.20.20.0/24 [V]. Two labs on that default would collide. |
| Alternatives considered | Stop mora whenever CIB runs. Use a different WSL distro (rejected, because WSL distros share a network namespace). |
| Selected approach | Every CIB topology file sets its own management network. The prefix will be allocated from the Phase 6 addressing plan. |
| Advantages | Both labs can coexist; the overlap validator (Phase 6) will check it. |
| Disadvantages | None significant. |
| Failure scenarios | A forgotten `mgmt:` block falls back to 172.20.20.0/24. The Phase 13 validation script will reject topologies without one. |
| Validation approach | V-04 uses a non-default subnet; automated check in Phase 13. |
| Sources | S-011 |
