# Engineering Decision Log

Every significant decision is recorded here in a fixed format. The status is one of **Proposed**, **Approved**, **Rejected** or **Superseded**. Only the project owner moves a decision to Approved.

| ID | Title | Phase | Status | Date |
|---|---|---|---|---|
| DEC-001 | Single-hypervisor lab platform (Windows hypervisor) | 0 | **Approved and CONFIRMED**: V-02 PASS (KVM in GNS3 VM) + V-03 PASS (KVM in WSL2) | 2026-11-27 |
| DEC-002 | Containerlab/FRR as primary engine; GNS3 secondary | 0 | **Proposed** | 2026-11-27 |
| DEC-003 | Defer Cisco Modeling Labs Free | 0 | **Proposed** | 2026-11-27 |
| DEC-004 | Disposition of VMware Workstation 17.6.3 | 0 | **Approved**: option (a), upgrade to 26H1u1 | 2026-11-27 |
| DEC-005 | Ansible control node in a dedicated WSL distro without Docker | 0 | **Implemented** (HCL-011): Ubuntu 26.04 on D:, Python 3.14.4 venv | 2026-11-27 |
| DEC-006 | CIB lab management subnet must not overlap 172.20.20.0/24 | 0 | **Proposed** (subnet chosen in Phase 6) | 2026-11-27 |
| DEC-007 | Revised disk placement (VMware VMs leave OneDrive) | 0 | **Approved and implemented**: copy verified (HCL-001); both boot tests passed (HCL-007); originals deleted with owner confirmation (HCL-008) | 2026-11-27 |
| DEC-008 | Containerlab lab persistence vs. WSL idle shutdown (P2-01) | 2 | **Proposed, owner choice** (needed before Phase 7) | 2026-11-27 |
| DEC-009 | Fictional "Reference Bank" and scale model (baseline 210 branches / 1,450 ATMs; capacity 400 / 3,000) | 3 | **Approved** by the project owner | 2026-11-27 |
| DEC-010 | Compliance baseline and restricted-zone scope (EG-FinCSF v2.0, NIST CSF 2.0, PCI DSS v4.0.1 CDE, SWIFT CSCF v2026 secure zone) | 3 | **Approved** by the project owner | 2026-11-27 |
| DEC-011 | Service-level and convergence targets (assumptions) | 3 | **Approved** by the project owner | 2026-11-27 |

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
| Approval | **Approved by the project owner on 2026-11-27.** Per examiner finding EX-01, the decision is re-confirmed at the Phase 2 gate once tests V-02 (KVM in the GNS3 VM) and V-03 (KVM in WSL2) have run. If both fail, the fallback in "Failure scenarios" is brought back to the owner. **Re-confirmed at the Phase 2 gate:** V-02 and V-03 both PASS (`15_Testing/phase2/PHASE-02_Test_Report_and_Review.md`); no fallback needed. |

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
| Approval | **Option (a) approved by the project owner on 2026-11-27.** The owner still uses all three VMs. Consequences: (1) the Windows Hypervisor Platform feature is enabled in the same maintenance window as the Hyper-V role, so one reboot covers both; VBS and HVCI are unchanged. (2) The owner downloads the 26H1u1 installer from the Broadcom Support Portal with their own free account; I verify its signature and hash before it runs. (3) The VMs run in Host VBS mode and are therefore slower than in their February 2026 native-mode runs. |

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

## DEC-007: Revised disk placement (VMware VMs leave OneDrive)

| Field | Content |
|---|---|
| Design objective | Meet EC-3 (C: at least 25 GB free) while keeping all three VMware VMs and the 10 GB floor on every volume that hosts a growing virtual disk. |
| Business requirement | The owner keeps the VMs (DEC-004a). Lab software must still fit, at zero cost. |
| Technical reasoning | Two VMs (28.9 GB) sit in the work OneDrive Documents folder on C: [V]. Running a VM from a sync folder makes OneDrive re-upload multi-GB virtual disks after every session and risks sync conflicts on open files [E]. It also keeps personal VMs in an organisation's tenant. No external drive was connected during inspection [V]. All four volumes are partitions of the **same NVMe SSD** [V], so placement is purely a free-space question with no performance difference. With 125 GB free in total, the original E.2 layout cannot absorb 28.9 GB without trimming. Its budgets were deliberately generous, so they are reduced to realistic estimates [E]. |
| Alternatives considered | (1) OneDrive "Free up space" (R1b): no local cost, but the VMs re-download (about 29 GB) on every use and stay in the work tenant. (2) Move both VMs to G: and keep the GNS3 VM on G:: infeasible, because G: would end with about 10 GB and no room for the GNS3 VM. (3) An external drive: best option, but no drive was seen and a purchase would break the zero-budget rule. |
| Selected approach | Split the VMs across D: and G:, move the GNS3 VM budget to E:, and trim the budgets (table below). |
| Advantages | C: reaches about 36 GB free. Every volume stays at or above the 10 GB floor. VMs run from local, non-synced storage. Personal data leaves the work tenant. |
| Disadvantages | Little headroom on D: and E: (about 11 to 12 GB). VM disks grow when used, and captures accumulate. The cloud copy in OneDrive is removed once the originals are deleted; it goes to the OneDrive recycle bin, whose retention your organisation sets. |
| Failure scenarios | A volume falls below 10 GB. Stop labs, prune images, or move the GNS3 VM to C: (about 21 GB would remain). The inventory script reports free space per volume at every phase gate. A copy is corrupt: originals are only removed after a SHA-256 match **and** a successful boot from the new path. |
| Validation approach | Pre- and post-move inventory; per-file SHA-256 comparison of source and destination; each VM boots from its new location after the VMware upgrade. |
| Sources | Evidence `host_inventory_2026-11-27.txt`, `c_drive_space_analysis_2026-11-27.txt` |
| Approval | **Approved by the project owner on 2026-11-27**, including removal of the OneDrive originals once verification and a test boot have passed. Execution is tracked as HCL-001. Pre-flight finding: `arian747` contains an **empty** `arian747.vmx.lck` folder (dated 2026-04-11). Its last `vmware.log` ends with a clean `VMX exit (0)` and there are no suspend files, so the lock is stale. It is copied unchanged (`-AllowEmptyLockFolders`), not deleted. |

**Revised placement.** Sizes are in GB. Budgets marked [E] are estimates and are re-measured in V-09.

| Volume | Free now | Placed there | Budget | Free after |
|---|---|---|---|---|
| C: | 9.0 | arian747 + Windows 7 VMs leave (+28.9); program installs | −2 | **≈ 35.9** |
| D: | 30.1 | Windows 7 x64 VM (8.3); repository, evidence, captures (5) [E]; verified installers, transient (2); WSL backup export (3.5) | −18.8 | **≈ 11.3** |
| E: | 47.1 | WSL Containerlab growth (12) [E]; WSL swap (4); CIB-Automation distro (4) [E]; **GNS3 VM + images + projects (15)** [E] | −35 | **≈ 12.1** |
| G: | 39.1 | arian747 VM (20.6) | −20.6 | **≈ 18.5** |

**Changes against assessment E.2:**

- The GNS3 VM moves from G: to E:.
- WSL growth is trimmed from 20 to 12 GB.
- WSL swap is trimmed from 8 to 4 GB. A 4 GB swap is adequate under a 14 GB memory ceiling.
- The GNS3 budget is trimmed from 25 to 15 GB.
- The repository and evidence budget is trimmed from 10 to 5 GB.
- `wslconfig.proposed` is updated to `swap=4GB`.

**Move procedure** (runs only after the owner approves it):

1. Confirm that no `vmware.exe` or `vmware-vmx.exe` process is running.
2. Copy each VM with `robocopy <src> <dst> /E /COPY:DAT /DCOPY:DAT /R:1 /W:1`, writing a log to `18_.../Phase01/`. The destinations are `G:\VMs\arian747` and `D:\VMs\Windows 7 x64`.
3. Compare the SHA-256 of every file in source and destination. Any mismatch stops the procedure.
4. After the VMware 26H1u1 upgrade, open each `.vmx` from its new path and answer **"I Moved It"**. That keeps the VM's UUID and MAC address.
5. Only after each VM boots from its new path, delete the OneDrive originals. They go to the OneDrive recycle bin.
6. Re-run the inventory and record the result as HCL-001.

## DEC-008: Containerlab lab persistence vs. WSL idle shutdown

| Field | Content |
|---|---|
| Design objective | A lab that is up when the engineer comes back to it, and that never looks up while its links are silently gone. |
| Business requirement | The brief requires evidence-based testing. A lab that half-restarts (containers running, links missing) produces false FAIL results and wastes troubleshooting time. |
| Technical reasoning | WSL stops a distro once no Windows-side session is attached and the idle timeout has expired (default 15 s) [V: T-2 in the Phase 2 report]. Docker daemons inside the distro do not keep it alive [V]. On the next start, Docker restarts the containers from their restart policy, but containerlab creates its veth links only at `deploy` time, so the links are gone [V: `V-04_clab_smoke_verify.txt`]. |
| Alternatives considered | **(a)** Keep a session open (`wsl -d Containerlab -- sleep infinity`) while a lab is in use; end it when finished. **(b)** Set `instanceIdleTimeout=-1` under `[general]` in `.wslconfig`, so distros never idle-stop. **(c)** Accept idle stops, and always run `containerlab deploy --reconfigure` before working with a lab. |
| Selected approach | **Recommended: (a)**, wrapped in a start/stop helper script written in Phase 7, so the keep-alive is never forgotten. Owner to choose. |
| Advantages | (a) No host configuration change; RAM is released when work ends; the owner's mora lab behaves as today. (b) Simplest day-to-day. (c) Always starts from a clean, known state. |
| Disadvantages | (a) One more step per session (removed by the helper). (b) Global: every distro, including mora and CIB-Automation, holds RAM until `wsl --shutdown`; a `.wslconfig` change needs a WSL restart. (c) Loses runtime state (counters, logs, captures) at every stop; redeploy takes 5 to 10 s plus convergence. |
| Failure scenarios | (a) Keep-alive closed by accident or by reboot: the lab drops, which the verification script detects. (b) WSL updates may change idle behaviour. (c) None beyond lost state. |
| Validation approach | V-04 persistence re-run under the chosen option, after more than 60 s with no other session attached. |
| Sources | Phase 2 evidence `V-04_clab_smoke_verify.txt`, `V-04_clab_smoke_persistence.txt`; S-020 (Microsoft Learn, WSL advanced settings; re-read the `[general]` section before applying option b). |
| Approval | **Proposed.** Owner decision needed before Phase 7. |

## DEC-009: Fictional "Reference Bank" and scale model

| Field | Content |
|---|---|
| Design objective | Size every later design (addressing, summarisation, hub capacity) for a bank of CIB's public scale, without describing CIB's real network. |
| Business requirement | BR-01, BR-02, BR-03. The brief requires a design that represents hundreds of branches without emulating them all. |
| Technical reasoning | Public figures [P*]: 204 branches + 10 units (FY25 release) or 214 (AR25), 1,434 ATMs, 2.5 million customers, more than 2.0 million digital users (S-029, S-030). Sizing to about 2x the baseline means the address plan and summary boundaries survive growth without renumbering, which is the costliest change in a bank network. |
| Alternatives considered | (a) Size to today's figures exactly: no growth room, renumbering later. (b) Size to an arbitrary large number (for example 1,000 branches): wastes address space and makes summaries meaningless. |
| Selected approach | Baseline 210 branches (20 large / 130 standard / 60 small, tier split assumed) and 1,450 ATMs (870 at branches / 580 off-site, assumed); design capacity 400 branches and 3,000 ATMs; head office about 3,000 endpoints, capacity 5,000. The organisation is a fictional "Reference Bank". |
| Advantages | Realistic scale; growth room; the 204-vs-214 source conflict becomes irrelevant; no CIB-confidential claim. |
| Disadvantages | Tier split and ATM placement are assumptions, not facts; a real bank would size from its asset inventory. |
| Failure scenarios | Growth beyond capacity: the hierarchical plan (Phase 6) must reserve a further block so a second region can be added without renumbering. |
| Validation approach | T-23 (IP plan validation at capacity); examiner review in Phase 6. |
| Sources | S-029, S-030, S-031; `02_Business_Requirements/Business_Requirements.md` §2 |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all three"), as proposed. |

## DEC-010: Compliance baseline and restricted-zone scope

| Field | Content |
|---|---|
| Design objective | Fix which frameworks, at which versions, the security architecture must satisfy, and whether the card and SWIFT environments are in scope. |
| Business requirement | BR-09 to BR-13; brief §6 and §7E ("treat PCI and SWIFT as restricted environments ... when included in scope"). |
| Technical reasoning | EG-FinCSF v2.0 is the CBE's current framework for the sector [V] (S-025). NIST CSF 2.0 is public and stable, so it is a good shared taxonomy [P*]. PCI DSS v4.0.1 is the only current PCI DSS version [P*]. CSCF v2026 governs the attestation window open since 2026-07-01; v2027 (published 2026-07) applies from the 2027 cycle [P*]/[C]. Including the CDE and the SWIFT secure zone forces real segmentation engineering and testing (T-19, T-20), which is the core skill a bank network must demonstrate. |
| Alternatives considered | (a) Exclude CDE and SWIFT: a simpler design that misses the hardest banking requirements. (b) Include only one of them. (c) Target CSCF v2027 now: it is not yet the attested version. |
| Selected approach | **EG-FinCSF v2.0** primary; **NIST CSF 2.0** taxonomy; **PCI DSS v4.0.1** CDE in scope (card issuing and POS acquiring); **SWIFT CSCF v2026** secure zone in scope, with the v2027 delta (Secrets and Keys Vault) reviewed in Phase 11. The SWIFT architecture type is chosen in Phase 4; a locally hosted secure zone is recommended because it exercises the segmentation controls. |
| Advantages | Covers the regulator's framework and both industry regimes; every restricted zone gets a testable boundary. |
| Disadvantages | More zones, more firewall policy and more tests. The EG-FinCSF text is view-only (S-026), so control mapping is manual. |
| Failure scenarios | Framework revised mid-project: the source register records versions, and Phase 15 re-checks them. |
| Validation approach | TR-GEN-05 mapping review; tests T-19 and T-20. |
| Sources | S-025, S-026, S-033, S-034, S-035, S-036 |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all three"), as proposed. |

## DEC-011: Service-level and convergence targets

| Field | Content |
|---|---|
| Design objective | Turn "highly available" into numbers that later tests can pass or fail. |
| Business requirement | BR-22, BR-23, BR-24. |
| Technical reasoning | CIB's real targets are not public, so these are engineering assumptions. Detection drives convergence: sub-second targets need BFD or fast hellos, and multi-second WAN targets allow transport-level detection. Inbound Internet convergence depends on global BGP and is outside the bank's control, so it is documented and not emulated. |
| Alternatives considered | (a) No numeric targets: tests could never fail. (b) Aggressive sub-second targets everywhere: unrealistic over carrier WAN and the Internet. |
| Selected approach | Tier-1 path availability 99.99 %; branch 99.95 % (large/standard) or 99.9 % (small); campus and DC failover ≤ 1 s; branch WAN ≤ 5 s; ISP outbound ≤ 5 s, inbound ≤ 3 min (documented); DR re-routing ≤ 5 min after activation; application RTO 2 h / RPO 15 min owned by the BCP. Full table: `Business_Requirements.md` §4. |
| Advantages | Every resilience test has a pass/fail threshold; targets match what the emulation can measure. |
| Disadvantages | Assumed, not derived from a business-impact analysis. |
| Failure scenarios | Emulated convergence differs from hardware (software forwarding, container timing). Results are reported with that caveat, and thresholds are not silently relaxed. |
| Validation approach | T-07 to T-13 and T-21, with 10 ms probe loss measurement. |
| Sources | Business requirements §4; Phase 2 V-04/V-09 timing |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all three"), as proposed. |
