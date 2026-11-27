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
| DEC-008 | Containerlab lab persistence vs. WSL idle shutdown (P2-01) | 2 | **Approved**: option (a), keep-alive helper | 2026-11-27 |
| DEC-009 | Fictional "Reference Bank" and scale model (baseline 210 branches / 1,450 ATMs; capacity 400 / 3,000) | 3 | **Approved** by the project owner | 2026-11-27 |
| DEC-010 | Compliance baseline and restricted-zone scope (EG-FinCSF v2.0, NIST CSF 2.0, PCI DSS v4.0.1 CDE, SWIFT CSCF v2026 secure zone) | 3 | **Approved** by the project owner | 2026-11-27 |
| DEC-011 | Service-level and convergence targets (assumptions) | 3 | **Approved** by the project owner | 2026-11-27 |
| DEC-012 | HQ campus: Layer 2 access in a loop-free topology, Layer 3 at distribution, OSPF multi-area | 4 | **Approved** by the project owner | 2026-11-27 |
| DEC-013 | WAN: hybrid transports, IPsec overlay on every transport, dual hubs per DC, per-branch eBGP ASN, VRFs as EVPN type-5 | 4 | **Approved** by the project owner | 2026-11-27 |
| DEC-014 | DC fabric: eBGP underlay + EVPN-VXLAN symmetric IRB, BFD mandatory, routed DCI, same-IP DR activation | 4 | **Approved** by the project owner | 2026-11-27 |
| DEC-015 | Macro-segmentation: nine VRFs, inter-VRF only through firewalls, no route-target leaking | 4 | **Approved** by the project owner | 2026-11-27 |
| DEC-016 | Routing domains: OSPF in campus only, BGP elsewhere, no mutual redistribution, summarise at every boundary | 4 | **Approved** by the project owner | 2026-11-27 |
| DEC-017 | Internet edge and DR inbound: dual ISP per DC, PDC primary, DRDC prepended standby | 4 | **Approved** by the project owner | 2026-11-27 |
| DEC-018 | Guest Wi-Fi: local breakout from a front-door VRF with no route to internal VRFs | 4 | **Approved** by the project owner | 2026-11-27 |
| DEC-019 | Management (OOB + MGMT VRF) and SWIFT secure zone (locally hosted, jump servers with MFA) | 4 | **Approved** by the project owner | 2026-11-27 |
| DEC-020 | Naming, site-code, region and site-id standard (drives ASNs and the Phase 6 address plan) | 5 | **Approved** by the project owner | 2026-11-27 |
| DEC-021 | Physical design standards: dual-homing, diversity, OOB and link classes, enforced by validator rules R01 to R18 | 5 | **Approved** by the project owner | 2026-11-27 |
| DEC-022 | Dedicated off-site ATM hub per DC (ha01); corrects the HLD v1.0 hub-sizing estimate | 5 | **Approved** by the project owner | 2026-11-27 |
| DEC-023 | IPv4 addressing architecture: VRF -> region -> site hierarchy in 10/8, site slot = DEC-020 sequence, same-IP DR service blocks, 172.16/12 lab-only | 6 | **Approved** by the project owner | 2026-11-27 |
| DEC-024 | VLAN, VRF, VNI, RT and RD numbering conventions | 6 | **Approved** by the project owner | 2026-11-27 |
| DEC-025 | Gateway, static, DHCP and management addressing conventions | 6 | **Approved** by the project owner | 2026-11-27 |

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
| Selected approach | **(a) Keep-alive**, wrapped in a start/stop helper script (written in Phase 7) that opens the keep-alive session, deploys the lab, verifies its links, and tears both down together, so the keep-alive is never forgotten. No change to `.wslconfig`. |
| Advantages | (a) No host configuration change; RAM is released when work ends; the owner's mora lab behaves as today. (b) Simplest day-to-day. (c) Always starts from a clean, known state. |
| Disadvantages | (a) One more step per session (removed by the helper). (b) Global: every distro, including mora and CIB-Automation, holds RAM until `wsl --shutdown`; a `.wslconfig` change needs a WSL restart. (c) Loses runtime state (counters, logs, captures) at every stop; redeploy takes 5 to 10 s plus convergence. |
| Failure scenarios | (a) Keep-alive closed by accident or by reboot: the lab drops, which the verification script detects. (b) WSL updates may change idle behaviour. (c) None beyond lost state. |
| Validation approach | V-04 persistence re-run under the chosen option, after more than 60 s with no other session attached. |
| Sources | Phase 2 evidence `V-04_clab_smoke_verify.txt`, `V-04_clab_smoke_persistence.txt`; S-020 (Microsoft Learn, WSL advanced settings; re-read the `[general]` section before applying option b). |
| Approval | **Approved by the project owner on 2026-11-27**: option (a), keep-alive helper. |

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

## DEC-012: HQ campus access model

| Field | Content |
|---|---|
| Design objective | A head-office campus that converges in about 1 s, contains failures within one access block, and keeps VRF configuration on as few devices as possible. |
| Business requirement | BR-14, BR-15, BR-22; TR-CAM-01 to 07; brief §7A and LAB 1 (VLANs, trunks, STP, HSRP, EtherChannel). |
| Technical reasoning | Routed access removes STP and the first-hop protocol, but puts an IGP **and a VRF-lite instance per VRF** on every access switch (USER, IOT, MGMT), multiplying routing state and configuration across hundreds of closets. A **loop-free Layer 2 access** (each VLAN confined to one access switch, dual LACP uplinks to a distribution pair whose interconnect is Layer 3) keeps both uplinks forwarding, so spanning tree blocks nothing in steady state. VRFs then live only on the distribution and core switches. This is the Cisco campus CVD pattern (S-037). |
| Alternatives considered | (a) Routed access (L3 to every access switch). (b) Traditional looped Layer 2 with VLANs spanning closets (rejected: large failure domain, STP-dependent convergence). (c) Campus EVPN fabric (rejected for this scale: complexity without a stated need). |
| Selected approach | Loop-free Layer 2 access; Layer 3 at the distribution pair with FHRP (HSRP in Cisco syntax, VRRP in emulation) aligned with the STP root; Rapid-PVST+ as a safety net with BPDU Guard and Root Guard; OSPF multi-area (area 0 core, totally stubby area per block); VRF-lite at distribution and core. |
| Advantages | Small failure domains; VRFs on few devices; exercises every brief LAB 1 feature; standard, well-understood operations. |
| Disadvantages | First-hop failover depends on FHRP timers; sub-second needs tuned timers. STP is still present, so misconfiguration (a VLAN spanning closets) could reintroduce loops. The naming and validation scripts must enforce "VLAN on one access switch". |
| Failure scenarios | Distribution switch loss: FHRP fails over (target ≤ 1 s, measured in PF-05). Uplink loss: LACP member removal or alternate uplink. A VLAN accidentally extended: Root Guard and BPDU Guard contain it; T-12 tests it. |
| Validation approach | LAB 1: Packet Tracer (SIM) for Cisco syntax; containerlab (EMU) for convergence measurement; PF-05; tests T-02, T-03, T-11, T-12. |
| Sources | S-037 (Cisco Campus LAN and WLAN Design Guide; HA Campus Routed Access CVD) |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all eight"), as proposed. |

## DEC-013: WAN architecture

| Field | Content |
|---|---|
| Design objective | Resilient, encrypted, segmented branch connectivity for 400 branches and 3,000 ATMs, with predictable failover in ≤ 5 s. |
| Business requirement | BR-04, BR-07, BR-17, BR-24; TR-WAN-01 to 10; DEC-009, DEC-011. |
| Technical reasoning | A single carrier is a single point of failure at carrier scale, so each tier has two dissimilar transports. Encrypting **every** transport (including MPLS) gives one transport-independent overlay with one routing and security model (BR-17). One private ASN per branch (4-byte, RFC 6996) gives natural loop prevention and per-branch policy without `allowas-in`. Carrying VRFs as EVPN type-5 inside the tunnel needs one tunnel per path, not one per VRF (5x fewer tunnels and BGP sessions at the hubs), and reuses the control plane already proven in PF-01. Branch-to-branch traffic in a bank is small and should be inspected, so hub-and-spoke is preferred over spoke-to-spoke meshing. |
| Alternatives considered | (a) MPLS only (carrier SPOF; no encryption). (b) Internet-only SD-WAN (a vendor product, not free to emulate; weaker transactional SLAs). (c) Per-VRF tunnels (5x tunnel and session count). (d) MPLS L3VPN over GRE/IPsec (depends on the Linux MPLS data plane, unproven on this kernel). (e) OSPF over the overlay (floods across hundreds of spokes; poor policy control). |
| Selected approach | Large/Standard: MPLS + Internet; Small: Internet + LTE/5G; off-site ATM: two cellular/broadband operators. Route-based IPsec (IKEv2, AES-GCM) on every transport to an MPLS hub and an Internet hub in each DC (4 hubs, AS 65000, iBGP between hubs). eBGP from each branch (AS 4200000000 + site-id) with BFD 1 s × 3; PDC hubs preferred; per-class transport preference; VRFs as EVPN type-5 over VXLAN inside IPsec; dynamic hub neighbours (`bgp listen range`); SD-WAN described as concepts, not as a product. |
| Advantages | No single transport or hub is critical; uniform encryption; linear scaling; consistent EVPN control plane from branch to DC. |
| Disadvantages | About 110 bytes of overlay overhead (MTU and MSS management). EVPN on branch routers is less common than DMVPN or vendor SD-WAN. The emulation of IPsec + VXLAN + EVPN is not yet proven (PF-02). |
| Failure scenarios | Transport loss: BFD tears down overlay BGP in about 3 s and traffic moves to the other transport. Hub loss: the second hub in the same DC, then DRDC. Carrier-wide outage: Internet/LTE overlays carry everything. PF-02 failure: lab falls back to per-VRF tunnels; production design unchanged. |
| Validation approach | PF-02 (Phase 8); LAB 2 tests T-08, T-09, T-10, T-16, T-18, T-26. |
| Sources | RFC 6996, RFC 7432, RFC 8365, RFC 9136 (EVPN IP prefix routes); PF-01 evidence |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all eight"), as proposed. |

## DEC-014: Data-centre fabric and DR model

| Field | Content |
|---|---|
| Design objective | A scalable, multi-tenant DC fabric with sub-second recovery and a DR site that can take over Tier-1 services without stretching Layer 2. |
| Business requirement | BR-12, BR-13, BR-22, BR-23; TR-DC-01 to 08; brief §7C ("confirm platform compatibility before complex DC features"). |
| Technical reasoning | The platform was tested **before** this decision. PF-01 (13/13 PASS) proved eBGP underlay ECMP, EVPN type-2/3/5, L2VNI bridging, L3VNI symmetric IRB and wire-level VXLAN (VNI 10010/50001 in captures) on FRR 10.7.1 with the WSL kernel. PF-01b showed a silent link failure costs **9.2 s** with BGP timers alone but **0.8 s** with BFD 300 ms × 3, so BFD is mandatory to meet DEC-011. Symmetric IRB means a leaf needs only the subnets it serves (PF-01 C7). A routed DCI keeps the failure domains of the two DCs separate. |
| Alternatives considered | (a) Three-tier DC with spanning tree (large L2 domains). (b) OSPF underlay + iBGP EVPN with spine route reflectors (valid; rejected for consistency with eBGP everywhere and simpler failure isolation). (c) Asymmetric IRB (every leaf needs every VNI). (d) Stretched L2 between DCs (shared fate; rejected by TR-DC-06). |
| Selected approach | Per DC: 2 spines, leaf pairs (border, service, server); eBGP underlay (RFC 7938) with BFD 300 ms × 3; BGP EVPN overlay; one L3VNI per VRF; distributed anycast gateway; explicit route targets; EVPN multihoming for servers subject to PF-04 (fallback: active/standby bonds); routed EVPN type-5 DCI, encrypted; DR by advertising the same service subnets from DRDC on an audited activation. |
| Advantages | Proven on the platform; horizontal scale; no Layer 2 between DCs; sub-second fabric recovery measured, not assumed. |
| Disadvantages | EVPN operational complexity; same-IP DR needs strict activation control to avoid both DCs advertising the same subnets (split brain). |
| Failure scenarios | Spine or link loss: ECMP + BFD (≤ 1 s, [V] PF-01/01b). Leaf loss: multihoming or bond. Split brain at DR activation: activation requires PDC prefixes to be withdrawn first (procedure and automated check in Phase 10). |
| Validation approach | PF-01, PF-01b (done); PF-04 (Phase 10); LAB 4 and LAB 6; tests T-11, T-12, T-19, T-20, T-21. |
| Sources | RFC 7938, RFC 7432, RFC 8365, RFC 9135 (EVPN IRB), RFC 9136; evidence `18_.../Phase04/PF-01_evpn_run1.txt`, `PF-01b_silent_failure_run1.txt` |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all eight"), as proposed. |

## DEC-015: Macro-segmentation model

| Field | Content |
|---|---|
| Design objective | Contain compromise and limit compliance scope by separating populations at the routing layer. |
| Business requirement | BR-07, BR-10, BR-12, BR-13, BR-14, BR-16, BR-18; TR-DC-03, TR-SEC-03, TR-SEC-05, TR-SEC-06. |
| Technical reasoning | A destination with no route is unreachable regardless of ACL mistakes, so VRFs are the first control and firewalls the second (AP-2). Leaking routes between VRFs by route-target import would bypass inspection, so it is forbidden; all inter-VRF traffic goes through a stateful firewall that logs it. Keeping SWIFT, PARTNER, DMZ and PROD off the WAN shrinks their exposure. Branch payment terminals in a CDE subnet put only that segment in PCI scope. |
| Alternatives considered | (a) One routing table with ACLs/firewall zones only (a single misconfiguration exposes everything). (b) A VRF per branch zone (too many VRFs; operational burden). (c) Route-target leaking for shared services (bypasses inspection). |
| Selected approach | Nine VRFs: USER, ATM, CDE, IOT, PROD, DMZ, PARTNER, SWIFT, MGMT, plus a local front-door GUEST/INET VRF. Inter-VRF traffic only via the DC firewall cluster or the branch firewall. Zones within a VRF are enforced by firewall policy (Phase 11 matrix). |
| Advantages | Strong isolation; smaller PCI and SWIFT scope; clear policy ownership. |
| Disadvantages | Shared services (DNS, NTP, AAA) need firewall rules from every VRF; more VRF configuration on DC and border devices. |
| Failure scenarios | Firewall cluster failure isolates VRFs from each other (fail closed), not from their own services. Covered by firewall HA (PF-03). |
| Validation approach | T-03, T-05, T-06, T-19, T-20 (segmentation tested from every zone). |
| Sources | PCI DSS v4.0.1 Req. 1 and 11 [K]; CSCF v2026 1.1 [K]; EG-FinCSF guideline Zero-Trust Principles (S-025) |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all eight"), as proposed. |

## DEC-016: Routing-domain design and redistribution policy

| Field | Content |
|---|---|
| Design objective | A routing design that is loop-free by construction, summarised, and easy to reason about during an incident. |
| Business requirement | BR-03, BR-22; TR-WAN-03 to 05; brief §8 (OSPF multi-area, eBGP/iBGP where appropriate, redistribution only where justified). |
| Technical reasoning | Mutual redistribution between two protocols is the classic source of routing loops and sub-optimal paths. Here each domain has one protocol: OSPF inside the campus (multi-area, stub areas for blocks) and BGP everywhere policy matters. At the one place they meet (the HQ border), routes are *originated* one way (default + aggregates into OSPF; HQ aggregate into BGP), never redistributed back. Aggregates are anchored by discard routes and advertised only while a component exists. |
| Alternatives considered | (a) OSPF everywhere (no policy control over the WAN; flooding at scale). (b) Mutual redistribution with tags (works, but fragile and hard to troubleshoot). (c) iBGP with route reflectors on the WAN (possible; eBGP per branch preferred for loop prevention and policy). |
| Selected approach | Placeholder ASN plan: hubs 65000; PDC spines 65110 (leaves 65111–65199); DRDC spines 65210 (leaves 65211–65299); HQ border 65300; branches 4200000000 + site-id; public AS 64496; ISPs 64497/64498 (documentation ASNs). No mutual redistribution; summarise at block, site and region boundaries; branches never transit. |
| Advantages | No redistribution loops possible; small routing tables at the edges; per-site policy. |
| Disadvantages | Many ASNs to manage (automation required, DEC-009 templates). |
| Failure scenarios | Missing summary component: discard route prevents loops; monitoring alerts on aggregate state (T-15). Wrong advertisement from a branch: outbound prefix list blocks it (T-16). |
| Validation approach | T-07, T-08, T-15, T-16; automated routing checks (TR-AUT-02). |
| Sources | RFC 6996, RFC 5398, RFC 4271 |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all eight"), as proposed. |

## DEC-017: Internet edge and DR inbound strategy

| Field | Content |
|---|---|
| Design objective | Keep digital channels reachable through the loss of an ISP, an edge device or the whole PDC. |
| Business requirement | BR-06, BR-23, BR-24; TR-SEC-01, TR-SEC-02. |
| Technical reasoning | Two ISPs in each DC remove the provider single point of failure; two edge routers with iBGP remove the device single point of failure. Advertising the public service prefixes from PDC normally, and from DRDC with AS-path prepending, gives an automatic inbound fallback path while keeping traffic symmetric in normal operation (stateful firewalls need symmetry). On DR activation the prepend moves to PDC. |
| Alternatives considered | (a) Single ISP per DC (provider SPOF). (b) Active/active anycast of services from both DCs (needs active/active applications; not assumed). (c) DNS-based failover only (slow, cache-dependent). |
| Selected approach | Per DC: ISP A and ISP B, two edge routers (public AS 64496, documentation), perimeter firewall pair, DMZ; PDC advertises service prefixes, DRDC advertises them prepended; outbound via local ISPs with BGP default or partial routes. |
| Advantages | Inbound and outbound resilience; deterministic, symmetric paths. |
| Disadvantages | Inbound convergence on the Internet takes minutes and is outside the bank's control (DEC-011 ≤ 3 min, documented). |
| Failure scenarios | ISP loss: the other ISP carries traffic (T-10). Edge router loss: iBGP partner. PDC loss: prepended DRDC path becomes best after DR activation. |
| Validation approach | T-10, T-13, T-21 in LAB 2 and LAB 6. |
| Sources | RFC 4271; RFC 5398 (documentation ASNs); RFC 5737 |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all eight"), as proposed. |

## DEC-018: Guest Wi-Fi breakout

| Field | Content |
|---|---|
| Design objective | Guests get Internet access and can never reach a bank system. |
| Business requirement | BR-14; TR-BRN-03; T-06. |
| Technical reasoning | If guest traffic lives in a front-door VRF whose only route is a default to the local Internet underlay, there is **no route** to any internal VRF: isolation by routing, not only by ACL. Tunnelling guest traffic to the DC would consume WAN and hub capacity for non-bank traffic and bring untrusted traffic into the DC. |
| Alternatives considered | (a) Tunnel guest traffic to a DC guest DMZ (central logging, but WAN cost and untrusted traffic in the DC). (b) Guest in the USER VRF with ACLs (one ACL error exposes the branch). |
| Selected approach | Guest SSID → GUEST VLAN → front-door GUEST/INET VRF → NAT → local Internet transport, through the branch firewall with DNS filtering. Never carried on the overlay. |
| Advantages | Isolation by construction; no WAN or DC load. |
| Disadvantages | Guest logging is distributed per branch (logs sent to the SIEM over the MGMT VRF). Small branches with LTE-only backup may limit guest service during failover. |
| Failure scenarios | Internet transport down: guest service down (acceptable; not a banking service). |
| Validation approach | T-06 in LAB 3: guest client reaches the Internet test host; every internal VRF unreachable. |
| Sources | HLD §4, §8 |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all eight"), as proposed. |

## DEC-019: Management architecture and SWIFT secure zone

| Field | Content |
|---|---|
| Design objective | Administer the network even when production is down, and isolate the SWIFT environment to CSCF v2026 standards. |
| Business requirement | BR-09, BR-13, BR-15, BR-19, BR-20; TR-SEC-06 to 09; TR-OPS-01 to 05; DEC-010. |
| Technical reasoning | An out-of-band network at HQ and the DCs keeps management reachable during production failures (TR-OPS-04). Branches cannot justify dedicated OOB circuits at scale, so they use the MGMT VRF on the overlay (large branches may add LTE OOB). For SWIFT, a **locally hosted** secure zone (A1/A2-style) is the most demanding architecture to segment, which is why it is modelled: separate operator and administrator jump servers with MFA, no Internet route, and a protected back-office flow (CSCF 2.4, mandatory from v2026). |
| Alternatives considered | (a) In-band management everywhere (lost when production fails). (b) SWIFT via a service bureau or Type B/A4 (simpler, but demonstrates less segmentation engineering). |
| Selected approach | OOB at HQ and DCs; MGMT VRF everywhere; AAA, NTP, logging, NMS, backup and jump hosts duplicated in both DCs; NOC/SOC at HQ with DRDC consoles; SWIFT VRF in both DCs with jump-server-only entry. |
| Advantages | Management survives production failures; SWIFT exposure limited to two jump paths. |
| Disadvantages | Extra OOB hardware and VRF; SWIFT DR copy must be kept in sync. |
| Failure scenarios | Production down: OOB path used (T-14 variant). Jump server down: second jump server in the other DC. |
| Validation approach | T-14, T-20, T-22, T-24, T-25 in LAB 5 and LAB 6. |
| Sources | S-035, S-036 (CSCF v2026); S-025 (EG-FinCSF Remote Access Security guideline) |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all eight"), as proposed. |

## DEC-020: Naming, site-code, region and site-id standard

| Field | Content |
|---|---|
| Design objective | One identifier per site that joins device names, ASNs, address blocks and file paths, and can be checked by script. |
| Business requirement | BR-03, BR-21; TR-GEN-03 (naming defined before Phase 6 and enforced by a script); DEC-009 capacity. |
| Technical reasoning | If the branch ASN and (in Phase 6) its address block are both derived from the numeric site-id embedded in the name, a mismatch between name, ASN and prefix becomes mechanically detectable. Four abstract regions give the address plan a summarisation level between site and enterprise without naming real places. Lower-case names are valid DNS labels and Linux hostnames. Keeping the tier out of the name means a branch can change tier without renaming. |
| Alternatives considered | (a) Free-form names (cannot be validated). (b) City-based codes (implies real locations; brief §5 forbids inventing CIB facts). (c) Tier in the name (renaming on tier change). |
| Selected approach | `<site>-<role><NN>`; sites `hqNN`, `dcNN`, `b<region><3 digits>`, `a<region><5 digits>`, `x-<org>`; ASN = 4200000000 + site-id for branches and ATMs; full standard in `07_Physical_Topology/Naming_and_Site_Standard.md`. |
| Advantages | Machine-checkable (R01); capacity far above DEC-009 (3,996 branches, 399,996 ATMs); deterministic ASN derivation. |
| Disadvantages | Regions are abstract [A]; a real bank would align them with its operating regions. |
| Failure scenarios | A device created outside the templates with a wrong name: R01 fails the build (proven by mutation M01). |
| Validation approach | R01 on every build; `test_validator.py` M01. |
| Sources | RFC 6996; DEC-009; DEC-016 |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all three"), as proposed. |

## DEC-021: Physical design standards

| Field | Content |
|---|---|
| Design objective | Turn the HLD resilience intent into physical rules that are checked automatically, not by inspection. |
| Business requirement | BR-22, BR-24; TR-CAM-01/05, TR-DC-01/05/06, TR-WAN-01, TR-SEC-01, TR-OPS-04; brief §15 ("single points of failure"). |
| Technical reasoning | Redundancy claims in diagrams are easy to get wrong and hard to review at scale. Each rule is a function over the source of truth: leaves on exactly two spines; servers on two leaves; access switches with two LACP bundles to two distribution switches; two different transports on two providers per branch; two ISPs per DC; OOB to every HQ/DC network device; firewall HA links; diverse DCI and metro; hubs on two border leaves; no switch-to-switch L2 links; every BGP adjacency with consistent ASNs. Link speeds and hardware classes are assumptions sized for the DEC-009 scale. |
| Alternatives considered | (a) Manual review checklist (does not scale; not repeatable). (b) Rules only in documentation (no enforcement). |
| Selected approach | Rules R01 to R18 and D01 to D03 in `validate_topology.py`; the validator is mutation-tested (`test_validator.py`, 10 injected faults). |
| Advantages | Every regeneration is re-proved; SPOFs and missing cables are caught before any lab is built. |
| Disadvantages | Rules encode today's design; a deliberate exception (for example a single-homed appliance) needs an explicit rule change, which is reviewed. |
| Failure scenarios | A rule with a bug lets a fault through: mitigated by mutation tests (one validator crash was found and fixed this way). |
| Validation approach | `validate_topology.py` 21/21 PASS; `test_validator.py` 11/11 PASS (evidence in `18_.../Phase05/`). |
| Sources | HLD v1.0 §2 (AP-6, AP-9), §12 |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all three"), as proposed. |

## DEC-022: Dedicated off-site ATM hub per DC

| Field | Content |
|---|---|
| Design objective | Size the WAN hubs correctly for DEC-009 capacity and separate the ATM estate's failure domain from the branches. |
| Business requirement | BR-07, BR-22, BR-24; DEC-009 (1,200 off-site ATMs at capacity); DEC-013. |
| Technical reasoning | Computing tunnels from the source of truth shows HLD v1.0 undercounted: small branches and off-site ATMs each have two Internet-type transports. One Internet hub per DC would carry 2,910 tunnels (each with eBGP + BFD). Of these, 2,400 are ATM tunnels. A dedicated ATM hub (`ha01`) per DC isolates the ATM estate (a hub fault or a mass LTE reconnection storm cannot disturb branch traffic), lets ATMs use their own timer and policy profile (only ATM and MGMT VRFs), and brings the branch Internet hub down to 510 tunnels. |
| Alternatives considered | (a) Keep one Internet hub per DC at 2,910 tunnels (shared failure domain; feasible on large hardware). (b) A pair of Internet hubs per DC sharing all spokes (more capacity but no domain separation). (c) ATMs on one DC only (loses DR for ATMs). |
| Selected approach | Add `ha01` per DC (AS 65000, dual-attached to the border leaves). Its Internet circuit is on the ISP not used by that DC's branch Internet hub (dc01 `hi01`→ISP A, `ha01`→ISP B; dc02 crossed). Off-site ATMs tunnel only to `ha01` in both DCs. |
| Advantages | Correct capacity; failure-domain separation; per-estate policy; ISP diversity between hub types. |
| Disadvantages | Two more hubs (6 in total) and 6 more iBGP sessions in the hub mesh (route reflectors in Phase 8 LLD). |
| Failure scenarios | `ha01` loss in PDC: ATMs fail over to DRDC `ha01` (BFD). ISP B loss: dc01 ATM hub reachable via dc02 `ha01` on ISP A. |
| Validation approach | R14 (every DC has hm/hi/ha dual-attached), R16 (ATM tunnels to both DCs); LAB 2/3 tests T-05, T-09. |
| Sources | `Physical_Topology.md` §5; `sot_build.py` capacity(); HLD v1.0 §7.1 erratum |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all three"), as proposed. |

## DEC-023: IPv4 addressing architecture

| Field | Content |
|---|---|
| Design objective | An address plan that summarises cleanly per VRF, gives security policy one object per population, scales to DEC-009 capacity without renumbering, and can be validated mechanically. |
| Business requirement | BR-03, BR-14, BR-21; TR-IP-01 to 05; brief §10 (RFC 1918, by site and function, VLSM, no overlaps, summaries, automated overlap validation); DEC-009, DEC-014, DEC-020. |
| Technical reasoning | In a multi-VRF network, summarisation and firewall objects are per VRF. A site-first plan (one block per branch, split by VRF) interleaves every VRF across thousands of blocks, so a hub cannot summarise ATM routes and a firewall cannot name "all ATMs" in one object. VRF-first makes each population contiguous: all branch ATMs are `10.102.0.0/16`, region 1 USER is `10.64.0.0/13`. Deriving each site's slot from its DEC-020 sequence ties name, ASN and prefix together, so a mismatch is detectable (I09). Reserving `172.16.0.0/12` for the lab platform removes any chance of collision with WSL, Docker or Hyper-V NAT. Same-IP DR (DEC-014) needs service subnets that exist once and are present in both DCs. |
| Alternatives considered | (a) Site-first (one /21 per branch): simple per site, but no per-VRF summarisation and no population-wide firewall objects. (b) Sequential allocation from a free pool: compact, but no derivable relationship between name and prefix. (c) Unique guest subnets per branch: needs about 100x more guest space for an unrouted population. |
| Selected approach | 10/8 split by VRF, then 4 regions, then site slot = DEC-020 sequence (1,024 branch slots and 4,096 off-site ATM slots per region); DC service VRFs in `10.0.0.0/12` (same IP in both DCs); DC infrastructure unique per DC (`10.16/14`, `10.20/14`); HQ `10.32.0.0/16`; guest `192.168.100.0/24` reused locally at branches; external/provider space from RFC 5737/6598; 172.16/12 lab only. Full plan in `05_IP_Addressing/IP_Addressing_Plan.md`. |
| Advantages | One summary per VRF per region at the hubs; one firewall object per population; deterministic, derivable addressing; about 64 % of 10/8 left unassigned for growth. |
| Disadvantages | Per-site VRF blocks are sized for a large branch, so small branches carry unused space (acceptable at about 10 % slot utilisation). Guest reuse means guest attribution relies on per-branch NAT logs. |
| Failure scenarios | A device addressed by hand outside the generator: I04/I06/I09 catch duplicates, overlaps and name/prefix mismatches (proven by mutations M01, M06, M07). |
| Validation approach | `ipam_validate.py` I01–I12 (T-23): 12/12 PASS; `test_ipam.py`: 15/15 (14 injected faults plus the clean copy). |
| Sources | RFC 1918, RFC 5737, RFC 6598, RFC 6996; DEC-009, DEC-014, DEC-020 |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all three"), as proposed. |

## DEC-024: VLAN, VRF, VNI, RT and RD numbering conventions

| Field | Content |
|---|---|
| Design objective | Numbers that tell an engineer the security zone at a glance and make cross-layer mismatches impossible to miss. |
| Business requirement | Brief §10 ("consistent VLAN naming and numbering convention"); TR-CAM-06 (native VLAN carries no user traffic); DEC-012, DEC-014, DEC-015. |
| Technical reasoning | One number per VRF reused everywhere (ID = RT suffix = L3VNI − 50000 = kernel table − 1000 = transit sub-interface tag) removes a class of mapping errors. Branch VLANs use the tens digit for the VRF, so a port's VLAN reveals its zone. HQ VLANs are per access switch, because a VLAN spanning two access switches would loop through the distribution pair (DEC-012). Explicit enterprise route targets are required because auto-derived targets differ per leaf AS in eBGP EVPN (found in PF-01). Type-1 route distinguishers (`loopback:id`) keep the same prefix from two DCs distinct. |
| Alternatives considered | (a) Free VLAN allocation per site (unreadable, error-prone). (b) Auto-derived RTs (breaks eBGP EVPN with per-leaf ASNs). (c) Per-VRF arbitrary L3VNIs (no derivable mapping). |
| Selected approach | VRF IDs USER 10, ATM 20, CDE 30, IOT 40, PROD 50, DMZ 60, PARTNER 70, SWIFT 80, MGMT 90, GUEST 99; RT `65000:<id>`; L3VNI `50000+<id>`; RD `<loopback>:<id>`. Branch VLANs 10–15, 20, 30, 40–41, 60, 90; native 998, parking 999; HQ `1000 + 10 × switch + function`; DC L2VNI `10000 + VLAN`. Detail in `06_VLAN_and_VRF/VLAN_VRF_Allocation.md`. |
| Advantages | Readable, derivable, validated (I10). |
| Disadvantages | Branch tens-digit scheme allows 10 VLANs per VRF per site (sufficient for the template). |
| Failure scenarios | A VLAN placed in the wrong VRF range or misnamed: I10 fails (mutation M08). |
| Validation approach | I10; mutation M08. |
| Sources | PF-01 evidence (explicit RTs); RFC 7432 (route distinguishers and targets); DEC-012 |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all three"), as proposed. |

## DEC-025: Gateway, static, DHCP and management addressing conventions

| Field | Content |
|---|---|
| Design objective | Predictable host addressing in every subnet, DHCP only where the population is dynamic, and management reachable independently of user traffic. |
| Business requirement | Brief §10 (default gateways, DHCP scopes, management addresses); BR-12, BR-13, BR-15; TR-SEC-08, TR-OPS-04. |
| Technical reasoning | A fixed gateway position (`.1`) and fixed FHRP router positions (`.2`/`.3`) let configurations and troubleshooting assume the layout everywhere. Restricted or inventory-controlled populations (ATM, CDE, IOT, MGMT, printers) get static addresses, so an unknown device cannot obtain an address in them: a control that supports PCI and SWIFT asset discipline. DHCP for user populations is relayed to two servers, one in each DC, so the loss of either DC does not stop address assignment. Management uses OOB in DC/HQ and a MGMT-VRF loopback on branch routers, so it does not depend on any user-facing interface being up. |
| Alternatives considered | (a) DHCP everywhere with reservations (an unknown device still gets an address in restricted VRFs). (b) A single DHCP server (DC single point of failure). (c) In-band management on user VLANs (fails with user-plane faults; violates AP-8). |
| Selected approach | Gateway `.1` (VIP with two routers; anycast in DCs); routers `.2/.3`; static range from `.2` or `.4` to `.20` (whole range in /28–/29); DHCP `.21`–broadcast−1 for USER subnets only, relayed to `10.16.8.11` and `10.20.8.11`; guest DHCP local; management via OOB (DC/HQ), MGMT loopbacks (branch routers), first static address (switches). |
| Advantages | Uniform, auditable; restricted VRFs closed to unknown devices; no DHCP single point of failure. |
| Disadvantages | Static populations need inventory-driven address assignment (automation in Phase 13). |
| Failure scenarios | DHCP range overlapping the gateway or statics: I05 fails (mutation M03). |
| Validation approach | I05, I11; mutations M02, M03, M04, M14. |
| Sources | HLD v1.1 §11 (management), AP-8; PCI DSS v4.0.1 Req. 1 and 2 [K] |
| Approval | **Approved by the project owner on 2026-11-27** ("Approve all three"), as proposed. |
