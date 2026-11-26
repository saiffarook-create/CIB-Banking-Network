# PHASE 0: Workstation Inspection and Resource Assessment

| Field | Value |
|---|---|
| Document ID | CIB-NET-GOV-P00-001 |
| Version | 1.0 |
| Date | 2026-11-27 |
| Status | Submitted for owner review. Nothing has been installed or changed. |
| Author | Principal Network Architect (Claude) |
| Evidence | `18_Screenshots_and_Evidence/Phase00/host_inventory_2026-11-27.txt`, `18_Screenshots_and_Evidence/Phase00/wsl_containerlab_inspection_2026-11-27.txt` |
| Re-run | `14_Automation/host/Get-LabHostInventory.ps1` (read-only, no elevation) |

**Evidence legend used in every table**

| Tag | Meaning |
|---|---|
| **[V]** | Verified on this machine by a command whose output is saved as evidence |
| **[P]** | Published by the vendor (see `01_Research/Source_Register.md`) and not measured here |
| **[I]** | Inferred from verified facts, with the reasoning stated |
| **[E]** | Engineering estimate. Phase 2 will measure it |
| **[U]** | Unverified. Must be checked before anyone relies on it |

---

## 0. Executive summary

1. **The CPU is a low-power laptop part.** The CPU is an **Intel Core i7-1265U**: 2 performance cores, 8 efficient cores, 12 threads, 15 W base power, in a Dell Latitude 7430 ultrabook. RAM (32 GB) is adequate. **CPU throughput and free disk space are the binding constraints.**
2. **Windows already owns the hardware hypervisor.** Virtualization-based security and Memory Integrity (HVCI) are running, so the Windows hypervisor is loaded at boot. As a result, VMware Workstation can only run in its slower "Host VBS mode" and cannot pass VT-x into a guest. A GNS3 VM or CML VM hosted in VMware would therefore run without KVM acceleration. The only way around that is to switch off Memory Integrity and the hypervisor.
3. **The host has changed since VMware was last used.** VMware logs from February 2026 show VMware ran natively (`VBS is set to 0`, `Monitor Mode: CPL0`). Since then WSL2, a Containerlab distribution and Memory Integrity have all come into use. The machine has, in effect, already moved to the Windows-hypervisor side.
4. **Recommendation (DEC-001): one hypervisor, security preserved.**
   - Keep VBS and Memory Integrity on.
   - Use the Windows hypervisor for everything: **WSL2 + Containerlab** as the primary lab engine, and the **GNS3 VM on Hyper-V** (nested virtualization) for appliance and GUI labs.
   - Keep **Packet Tracer** for Cisco IOS campus syntax.
   - **Defer CML-Free.**
   - Do not use VMware for lab hypervisor duties.
5. **Blocking issue: C: has about 9 GB free (5 %).** It must reach at least 25 GB free before any installation. About 29 GB of VMware VMs are stored on C: inside a OneDrive work-account Documents folder. That is also a data-governance concern.
6. **Several tools are already present and current:**
   - Packet Tracer 9.0.0
   - Git 2.53
   - VS Code 1.148
   - Python 3.14.4
   - WSL 3.0.5 with containerlab 0.83.0, which is the latest release
7. **VMware Workstation 17.6.3 is outdated.** It is affected by VMSA-2025-0013, which is fixed in 17.6.4. The current release is 26H1u1. Leaving it unpatched is not acceptable.

---

## A. Hardware inspection report

### A.1 Platform, CPU and memory

| Item | Finding | Tag |
|---|---|---|
| Platform | Dell Inc. Latitude 7430, BIOS 1.42.0 (2026-07-23), x64 | [V] |
| CPU model | 12th Gen Intel Core i7-1265U | [V] |
| Cores / threads | 10 cores / 12 logical processors; reported base clock 1800 MHz; L2 6.5 MB; L3 12 MB | [V] |
| Core topology | 2 P-cores (Golden Cove, Hyper-Threading, 1.8 to 4.8 GHz) + 8 E-cores (Gracemont, no HT, 1.3 to 3.6 GHz). The observed 10 cores / 12 threads equals 2 × 2 + 8 × 1, which matches. | [P] + [V] |
| Power | 15 W base power, 55 W maximum turbo power (Intel ARK). A thin chassis will not sustain turbo under long multi-core load. | [P] |
| RAM installed | 32 GB = 2 × 16 GB DDR4-3200 (dual channel) | [V] |
| RAM visible to Windows | 31.44 GB | [V] |
| RAM free at inspection | 15.7 GB with normal desktop applications open | [V] |
| Largest memory users | Chrome 3.9 GB, Claude 2.6 GB, WebView2 2.1 GB, svchost 1.6 GB, Memory Compression 1.4 GB, ChatGPT 0.8 GB, Discord 0.6 GB, Packet Tracer 0.6 GB, Grammarly 0.4 GB | [V] |
| Page file | `C:\pagefile.sys`, 2.6 GB allocated; commit limit 34.07 GB | [V] |

**What the CPU means for lab design.**
- Every QEMU router or firewall is a full virtual machine with its own kernel and boot sequence, and many vendor images use measurable CPU even when idle.
- A container (FRRouting, Linux host) shares the WSL kernel and uses almost no idle CPU.
- With only two fast cores, the practical ceiling is roughly **6 to 10 light QEMU appliances**, compared with **several dozen FRR containers** [E].
- Phase 2 test V-09 will measure the real figures.

This is the main technical reason for a container-first lab design.

### A.2 Operating system and security state

| Item | Finding | Tag |
|---|---|---|
| Edition / version | Windows 11 Pro, version 26H2, build 26300.9974, 64-bit | [V] |
| Insider | Not enrolled; this is a release build | [V] |
| Hypervisor | Present (`HypervisorPresent = True`; systeminfo: "A hypervisor has been detected") | [V] |
| VBS | Running (`VirtualizationBasedSecurityStatus = 2`) | [V] |
| Memory Integrity (HVCI) | Running (security service 2). Enabled locally: no Group Policy or MDM DeviceGuard policy key, and not UEFI-locked | [V] |
| Hypervisor-Enforced Paging Translation | Running (security service 7) | [V] |
| Credential Guard | Not running | [V] |
| Secure Boot | **Off** (`UEFISecureBootEnabled = 0`; property 2 absent from `AvailableSecurityProperties`) | [V] |
| BitLocker | **Off** on C:, D:, E: and G: | [V] |
| Defender | Real-time protection on; **Tamper Protection off** | [V] |
| Administrator rights | User `Dell` is a local Administrator through UAC (split token). This shell is not elevated, so each elevated step raises a UAC prompt that you approve yourself. | [V] |
| Hyper-V Administrators group | Not a member | [V] |
| Device management | Not domain-joined and not Entra-joined. A work or school account is registered (`WorkplaceJoined = YES`). | [V] |

### A.3 Hardware virtualization

| Item | Finding | Tag |
|---|---|---|
| Intel VT-x + EPT present | Yes | [P] + [I] |
| VT-x enabled in firmware | **Yes, by inference.** VBS cannot run without VT-x and SLAT, and the WSL2 guest sees the `vmx` flag on all 12 vCPUs. WMI reports `VirtualizationFirmwareEnabled = False`, but that is expected: once the Windows hypervisor is loaded, Windows itself is a guest and the flags are hidden from it. Direct confirmation would mean viewing the BIOS setup screen. That is not needed and was not done. | [I] |
| Nested VT-x reaching WSL2 | Yes. `vmx` is visible inside the Containerlab distro. | [V] |
| `/dev/kvm` in WSL2 | **Not present.** KVM is built as modules (`CONFIG_KVM_INTEL=m`) but is not loaded. Phase 2 test V-03 covers this. | [V] |
| Hyper-V role (`Microsoft-Hyper-V-All`) | Disabled | [V] |
| Windows Hypervisor Platform (`HypervisorPlatform`) | Disabled | [V] |
| Virtual Machine Platform | Enabled (used by WSL2) | [V] |
| Windows Subsystem for Linux optional feature | Disabled. This is not needed: the Store-delivered WSL 3.0.5 runs on Virtual Machine Platform. | [V] |

### A.4 Storage

One physical disk: **WD PC SN810 NVMe, 1 TB (953.9 GB), healthy** [V]. It is split into four NTFS partitions:

| Volume | Size | Free | Free % | Notes | Tag |
|---|---|---|---|---|---|
| C: | 179.0 GB | **≈ 9 GB** | **5 %** | System. **Critically low.** Holds 28.9 GB of VMware VMs inside a OneDrive work-account Documents folder. | [V] |
| D: | 108.6 GB | 30.1 GB | 27.7 % | Proposed location for the project repository and evidence | [V] |
| E: | 473.1 GB | 47.1 GB | 10.0 % | Holds the WSL Containerlab VHDX (3.4 GB) and the Kali VM (33.6 GB) | [V] |
| G: | 191.4 GB | 39.1 GB | 20.4 % | Proposed location for the GNS3 VM | [V] |
| **Total free** | | **≈ 125 GB** | | Shared by every lab component | [V] |

### A.5 Existing virtualization and lab software

| Software | Version found | State and findings | Tag |
|---|---|---|---|
| VMware Workstation | 17.6.3 (build 24583834) | Installed. Services and `vmx86` driver are running. **VMnet1/VMnet8 host adapters are "Not Present"** (VMnetAdapter driver stopped). The Windows Hypervisor Platform feature is disabled, but Host VBS mode depends on it, so VMs may not power on at all in the current state [U]. The version falls inside the VMSA-2025-0013 affected range (fixed in 17.6.4). The current release is 26H1u1 (2026-09-03). | [V] / [P] |
| VMware VMs | Kali 2023.3 (E:, 33.6 GB, last run 2026-02-26); "arian747" (C: OneDrive, 20.6 GB, last run 2025-11-11); "Windows 7 x64" (C: OneDrive, 8.3 GB, not in the VMware inventory) | All last ran with `VBS is set to 0` and `Monitor Mode: CPL0` (native mode), before VBS was enabled | [V] |
| WSL | 3.0.5.0, kernel 6.18.58.1, WSLg 1.0.79 | No `.wslconfig`, so the defaults apply: 50 % RAM ceiling (15.7 GB), all 12 threads, 8 GB swap in `%TEMP%` on **C:** | [V] / [P] |
| WSL distro "Containerlab" | Debian 12, Docker Engine 27.5.1, containerlab 0.83.0 | VHDX at `E:\WSL\Containerlab\ext4.vhdx` (3.4 GB); default user root. Contains an **existing, unrelated lab "mora"** (27 containers, Prometheus/Grafana, management subnet **172.20.20.0/24**). These containers **auto-start whenever the distro boots**. | [V] |
| Cisco Packet Tracer | 9.0.0.810 | Installed. A 9.0.1 build is reported only by an unofficial site [U]. | [V] |
| Git / GitHub CLI / GitHub Desktop | 2.53.0.windows.3 / 2.96.0 / 3.6.7 | Installed; global identity configured | [V] |
| Visual Studio Code | 1.148.0 (per-user) | Installed | [V] |
| Python | 3.14.4 via Python Install Manager | `py` and `python` aliases both resolve to a working interpreter | [V] |
| winget | 1.29.380 | Available | [V] |
| Not installed | GNS3, GNS3 VM, Wireshark, Npcap, draw.io Desktop, Ansible, CML, NetBox, PowerShell 7, Docker on Windows | | [V] |
| Network adapters | Intel Wi-Fi 6E AX211 (the only active uplink; no wired Ethernet in use); WSL Hyper-V virtual switch up | | [V] |

### A.6 Side effect disclosed

Inspecting the Containerlab distro **booted it**, and Docker then auto-started the 27 "mora" containers. I returned the distro to its original **Stopped** state with `wsl --terminate Containerlab`. No files, packages, modules or container definitions were changed. The evidence file records this.

---

## B. Recommended virtualization architecture

### B.1 The deciding fact: who owns VT-x

Only one hypervisor can own Intel VT-x at a time. On this machine the **Windows hypervisor** owns it, because Memory Integrity, HVPT and WSL2 all need it. Every other virtualization product therefore has two choices:

1. Run **as a guest of the Windows hypervisor**: Hyper-V VMs and WSL2. These are fast, and nested VT-x can be exposed to them.
2. Run **through the Windows Hypervisor Platform API**: VMware "Host VBS mode", VirtualBox and QEMU-on-Windows. These are slower, and **cannot** pass VT-x into their guests [P: Broadcom KB 389469].

GNS3 VM and CML both depend on KVM inside their VM. Under option 2 they would fall back to software emulation, which is unusable for router images.

**Why enabling the Hyper-V role costs almost nothing here.** The hypervisor is already loaded for VBS. Enabling the Hyper-V role adds the management stack (VMMS, Hyper-V Manager, PowerShell module) and virtual switching. It does not add a second hypervisor layer [I].

### B.2 Options evaluated

| Criterion | **Option 1: Windows hypervisor only (recommended)** | Option 2: VMware native | Option 3: dual boot entry |
|---|---|---|---|
| What changes | Enable the Hyper-V role; keep VBS/HVCI; WSL2 stays | Turn off Memory Integrity and HVPT, set `hypervisorlaunchtype off`, disable Virtual Machine Platform | Add a second BCD entry with the hypervisor off and boot it for lab sessions |
| Windows security | **Unchanged** (VBS, HVCI, HVPT stay on) | **Reduced**: kernel memory-integrity protections off permanently | Reduced only while booted into the lab entry |
| WSL2 / Containerlab distro | Works | **Stops working** | Not available in the lab boot |
| GNS3 VM with KVM | Yes, Hyper-V nested virtualization | Yes, VMware nested VT-x | Yes, in the lab boot |
| CML-Free (official path) | No. Hyper-V is community-supported only | Yes (VMware Workstation 17+) | Yes, in the lab boot |
| Existing VMware VMs | Run in Host VBS mode after patching and enabling WHP; slower [U] | Run natively | Run natively in the lab boot |
| Complexity | Low; one stack | Low, but breaks the existing WSL lab | Medium; reboot to switch; two security postures to manage |
| Reversibility | Fully reversible | Reversible, but needs care | Reversible (delete the entry) |

### B.3 Recommendation

**Adopt Option 1** and keep Option 3 as a documented fallback, to be used only if Cisco-native CML validation becomes essential (see DEC-001 and DEC-003).

This deliberately challenges the brief, which names "VMware Workstation Pro as the preferred desktop hypervisor". On this hardware, choosing VMware means either losing nested virtualization or switching off Windows kernel protections. Neither is justified for a project whose subject is banking security.

### B.4 Target lab platform (proposed)

```
 Windows 11 Pro 26H2  (VBS + Memory Integrity ON)
 ┌───────────────────────────────────────────────────────────────────────────┐
 │  Windows applications: GNS3 GUI 2.2.61 · Packet Tracer 9.0 · Wireshark    │
 │  4.6.10 + Npcap · draw.io 32.7 · VS Code · Git · Python 3.14               │
 └───────────────▲──────────────────────────────▲────────────────────────────┘
                 │ GNS3 API                      │ SSH / Ansible / captures
 ┌───────────────┴─────────────┐  ┌──────────────┴─────────────────────────────┐
 │ Hyper-V VM: GNS3 VM 2.2.61  │  │ WSL2 utility VM (one VM, one kernel)        │
 │ static RAM, nested VT-x     │  │  ├─ distro "Containerlab" (Docker + clab)   │
 │  └─ KVM → QEMU appliances   │  │  │    FRR 10.7, Linux hosts, nftables FW,   │
 │     (OPNsense HA, Linux)    │  │  │    RADIUS/TACACS+, syslog, NOS images    │
 │  └─ Docker nodes (FRR)      │  │  └─ distro "CIB-Automation" (no Docker)     │
 └─────────────────────────────┘  │       Python venv: Ansible 15, Nornir…      │
                                  └─────────────────────────────────────────────┘
 ═══════════════ Windows hypervisor (already running for VBS) ═══════════════════
 ═══════════════ Intel VT-x / EPT  ·  i7-1265U  ·  32 GB  ·  1 TB NVMe ═══════════
```

### B.5 Candidate mapping of labs to engines

This mapping is a candidate only. It will be finalised in Phases 4 and 5 after the requirements review. No architectural decision is implied.

| Lab | Primary engine | Why | Cisco-native coverage |
|---|---|---|---|
| LAB 1 Campus | Packet Tracer 9.0, plus Containerlab for routed-access pieces | PT provides IOS syntax for VLAN, trunk, STP, EtherChannel/LACP, HSRP and port security. Per-command coverage (for example DAI) will be checked in Phase 7 [U]. | PT is a **simulator** (a subset of IOS) and will be labelled that way |
| LAB 2 WAN & routing | Containerlab + FRR 10.7 | OSPF, BGP, route-maps, prefix-lists, VRF, BFD and IPsec (strongSwan) on a code-defined, Git-tracked topology | FRR syntax, mapped to IOS equivalents in the documentation |
| LAB 3 Branch | Containerlab (FRR router, Linux endpoints, nftables firewall) | Light enough to model three branch types | Documented mapping |
| LAB 4 Data Center | Containerlab with a free NOS image (Nokia SR Linux or Arista cEOS-lab), or FRR EVPN | EVPN/VXLAN needs a real control plane. The platform will be chosen only after image and licence checks in Phases 4 and 10. | Documented mapping |
| LAB 5 Security | GNS3 VM (OPNsense HA pair) + Containerlab (FreeRADIUS, tac_plus, syslog, Suricata) | Stateful firewall failover needs a real firewall OS | n/a |
| LAB 6 Integration | Containerlab, with optional GNS3 bridging | Lowest resource cost per node | Documented mapping |

---

## C. Free software installation matrix

Versions were checked against the official release sources on 2026-11-27. "Action" is a proposal only and needs your approval.

| # | Software | Purpose in project | Current official version | On host | Proposed action | Official source | Admin | Reboot | Download |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Hyper-V role | Hosts the GNS3 VM with nested virtualization | Windows feature | Disabled | **Enable** | Windows | Yes | **Yes** | none |
| 2 | GNS3 GUI (all-in-one) | Topology GUI, appliance labs | **2.2.61** (2026-07-30); 3.0.6 also stable (2026-01-28); 3.1 is alpha | No | **Install 2.2.61** | github.com/GNS3/gns3-gui/releases | Yes | No | 104 MB |
| 3 | GNS3 VM for Hyper-V | Runs QEMU/Docker nodes with KVM | **2.2.61**; must match the GUI version exactly [P] | No | **Import into Hyper-V** (G:) | same release page | Yes (Hyper-V) | No | 876 MB |
| 4 | Cisco Packet Tracer | Cisco IOS syntax for campus features | 9.0.0 (a 9.0.1 is reported unofficially [U]) | **9.0.0.810** | **Keep**; check Skills for All for a newer build | skillsforall.com / netacad.com | Yes, if updated | No | n/a |
| 5 | Cisco Modeling Labs Free | Cisco-native IOL / IOL-L2 / ASAv validation | CML **2.11** docs; 5 network + 5 auxiliary nodes | No | **Defer** (DEC-003) | software.cisco.com (CML-Free) | Yes | n/a | ISO + OVA, more than 10 GB |
| 6 | Containerlab (WSL distro) | Primary code-based lab engine | **0.83.0** (2026-11-07); WSL image 0.83.0-1.0 | **0.83.0** | **Keep**. It is already current. | github.com/srl-labs/containerlab | No | No | none |
| 7 | Docker Engine (inside WSL) | Container runtime for Containerlab | n/a; not re-checked [U] | 27.5.1 | **Keep for now**. Upgrade decision in Phase 2, after a backup. | Debian/Docker apt repos | No (WSL root) | No | n/a |
| 8 | FRRouting | Routing protocols (OSPF, BGP, EVPN, BFD) | **frr-10.7.1** (2026-08-31) | No | **Pull container image** in Phase 2; confirm the tag exists when pulling | github.com/FRRouting/frr, quay.io/frrouting/frr | No | No | about 0.2 GB [E] |
| 9 | VMware Workstation Pro | Not a lab hypervisor under Option 1. Keeps your existing VMs runnable. | **26H1u1** (2026-09-03); free for personal, educational and commercial use | **17.6.3, outdated** | **Decision needed (DEC-004)**: upgrade to 26H1u1 or uninstall | support.broadcom.com (free account required) | Yes | Maybe | about 0.5 GB [E] |
| 10 | Wireshark | Packet capture and protocol analysis | **4.6.10** | No | **Install** | wireshark.org/download | Yes | No | 93 MB |
| 11 | Npcap | Windows capture driver for Wireshark | **1.90** | No | Install via the Wireshark installer | npcap.com | Yes | No | bundled |
| 12 | draw.io Desktop | Editable topology diagrams | **32.7.4** (2026-11-18) | No | **Install** (per-user `.exe` installer) | github.com/jgraph/drawio-desktop/releases | No | No | 137 MB |
| 13 | Visual Studio Code | Editing configs, YAML, Python | 1.148.0 installed | **Yes** | **Keep**; add Python, YAML, Ansible and WSL extensions in Phase 1 | code.visualstudio.com | No | No | none |
| 14 | Git | Version control | 2.53.0 installed | **Yes** | **Keep** | git-scm.com | No | No | none |
| 15 | Python 3 | Windows-side validation scripts | 3.14.4 installed | **Yes** | **Keep** | python.org | No | No | none |
| 16 | Ansible | Configuration generation and deployment | **ansible 15.0.0 / ansible-core 2.22.0**; requires Python ≥ 3.13 | No | **Install in a new WSL distro "CIB-Automation"** (DEC-005). Windows is not a supported control node [P, not re-fetched]. | pypi.org/project/ansible | No | No | about 0.1 GB |
| 17 | NetBox | Source of truth (later phase) | **4.7.6** (2026-11-24); netbox-docker 5.1.2 | No | **Defer to Phase 13** | github.com/netbox-community | No | No | about 1 GB of images [E] |
| 18 | Ubuntu LTS (WSL) | Base OS for "CIB-Automation" | Version and Python level to confirm with `wsl --list --online` [U] | No | Install in Phase 1 to `E:\WSL\CIB-Automation` | Microsoft WSL catalogue | No | No | about 0.5 GB [E] |

**Deliberately excluded.** None of these will be installed unless you approve them.

- **Docker Desktop.** Commercial-use licensing conditions apply, and it is not needed because Docker Engine already runs inside WSL.
- **Npcap OEM** (paid).
- **Cisco CML Personal / Enterprise** (paid).
- **EVE-NG Pro** (paid).
- **SecureCRT** (paid).
- **Cisco Catalyst 8000V, CSR1000v, NX-OSv and ASAv outside CML.** These require entitlement.
- **FortiGate or Palo Alto VM trials.** They are time- or feature-restricted and their licence terms do not suit a project repository.
- **Windows Hypervisor Platform**, unless you choose to keep VMware.

---

## D. Compatibility and licensing matrix

### D.1 Platform compatibility on this host (Option 1)

| Component | Coexists with VBS/HVCI | Needs nested VT-x | Works on this host | Notes | Tag |
|---|---|---|---|---|---|
| Hyper-V VMs | Native | Optional (`ExposeVirtualizationExtensions`) | Yes | Nested VMs need **static memory**. With nested virtualization on, memory cannot be resized while the VM runs. | [P] |
| WSL2 | Native | `nestedVirtualization=true` is the default on Windows 11 | Yes | `/dev/kvm` is absent until `kvm_intel` is loaded (test V-03) | [V] / [P] |
| VMware 26H1u1 (Host VBS mode) | Yes, via WHP | **Not available** | Partly: non-nested VMs only, slower | Do not use it for GNS3 VM or CML | [P] |
| GNS3 2.2.61 + GNS3 VM (Hyper-V) | Yes | Yes (inside the GNS3 VM) | Expected to work [U] | GNS3 documents Hyper-V as a supported GNS3 VM platform. GUI and VM versions must match. | [P] |
| Packet Tracer 9.0 | Yes | No | Yes (installed) | Simulator, not an emulator | [V] |
| CML-Free 2.11 | Officially only under VMware or bare metal | **Yes**: VT-x and EPT must reach the CML VM | **No** (Option 1); yes under Option 3 | Hyper-V exists only as a community guide. Needs 8 GB RAM, 4 cores and 32 GB or more of disk at minimum; the refplat ISO is over 10 GB. | [P] |
| Containerlab 0.83 | Yes (in WSL2) | Only for VM-based nodes | Yes (installed) | Must not share the 172.20.20.0/24 management subnet with the "mora" lab | [V] |
| Wireshark + Npcap | Yes | No | Expected to work | Capture inside WSL or containerlab is done remotely (sshdump / `tcpdump` piped). Method to be fixed in Phase 2. | [E] |

**Known conflicts and pitfalls on this host**

1. **VMware vs. Hyper-V nested virtualization.** This cannot be fixed while VBS is on. It is the basis of DEC-001.
2. **Two Docker daemons in two WSL distros.** WSL2 distros share one network namespace, so two `dockerd` instances would fight over bridges and subnets. The "CIB-Automation" distro therefore runs **no Docker** [I].
3. **The "mora" lab auto-starts** whenever the Containerlab distro boots. It consumes RAM and holds 172.20.20.0/24.
4. **The GNS3 all-in-one installer bundles optional extras** (an older Wireshark/Npcap and third-party tools). Deselect them and install Wireshark separately from wireshark.org.
5. **Wi-Fi is the only uplink.** A Hyper-V *external* switch bridged to Wi-Fi is unreliable. Use NAT (Default Switch) or an internal switch for the GNS3 VM [P/E].
6. **WSL swap lands on C:** by default (`%TEMP%\swap.vhdx`). C: has no space for it. Move it to E:.
7. **Sparse VHD.** WSL has flagged sparse VHD conversion as a data-corruption risk in recent releases [U for 3.0.5], so it is not recommended here.

### D.2 Licensing

| Software | Licence | Cost | Restrictions relevant to this project | Tag |
|---|---|---|---|---|
| Hyper-V, WSL | Included with Windows 11 Pro | Free | None | [P] |
| VMware Workstation Pro 26H1u1 | Broadcom EULA | Free for personal, educational and commercial use | Download needs a free Broadcom account, which **you** create; I will not | [P] |
| GNS3 GUI / server / VM | GPL v3 | Free | Ships **no** vendor images. You must hold legitimate rights to any image you add. | [P] |
| Cisco Packet Tracer | Cisco EULA | Free with a Skills for All / NetAcad account | Use only the official download | [P] |
| CML-Free | Cisco EULA | Free, no time limit | 5 network + 5 auxiliary running nodes. **IOL, IOL-L2 and ASAv images are licensed only inside CML**: no export to GNS3 or Containerlab. **Telemetry is always on and cannot be disabled.** Needs a fully completed Cisco.com profile. | [P] |
| Containerlab | BSD-3-Clause | Free | None | [P] |
| FRRouting | GPL v2+ | Free | None | [P] |
| Docker Engine (Moby) inside WSL | Apache 2.0 | Free | Docker **Desktop** is not used | [P] |
| Wireshark | GPL v2 | Free | None | [P] |
| Npcap (free edition) | Npcap License | Free | 5 installs. Copies used **solely with Wireshark** do not count. Redistribution, silent install, or more than 5 systems requires the paid **OEM** licence. One local install is compliant. | [P] |
| draw.io Desktop | Apache 2.0 | Free | None | [P] |
| VS Code | Microsoft software licence | Free | None for this use | [P] |
| Git / Python | GPL v2 / PSF | Free | None | [P] |
| Ansible / ansible-core | GPL v3 | Free | None | [P] |
| NetBox | Apache 2.0 | Free | None | [P] |
| OPNsense (Phase 11 candidate) | BSD-2-Clause | Free | None | [P] |
| Nokia SR Linux / Arista cEOS-lab (Phase 4 candidates) | Vendor EULAs | Free to obtain | **Licence terms will be read and recorded before use** [U] | [U] |

**Repository licensing control.** `.gitignore` blocks `*.qcow2`, `*.vmdk`, `*.vhdx`, `*.iso`, `*.ova`, `*.img` and `*.bin`. No vendor image can be committed by accident.

---

## E. Disk and memory allocation plan

### E.1 Memory budget

| Consumer | Allocation | Tag |
|---|---|---|
| Physical RAM visible to Windows | 31.4 GB | [V] |
| Host reserve: Windows with VBS, Claude desktop, VS Code, one browser | **≈ 10 GB** | [E] (Claude alone was 2.6 GB [V]) |
| **Available to labs** | **≈ 21 GB**, but only after closing Chrome tabs, ChatGPT, Discord and Grammarly (about 6 to 7 GB at inspection) | [E] |

**Lab runtime profiles.** These are mutually exclusive unless the table says otherwise.

| Profile | Used by | Allocation | Can run with |
|---|---|---|---|
| **P1 Container labs** | LAB 2, 3, 4, 6 | WSL ceiling **14 GB** (`.wslconfig`). Nodes: FRR about 50 to 150 MB each; SR Linux or cEOS about 1.5 to 2 GB each [E] | P3 |
| **P2 GNS3 appliance labs** | LAB 5 | GNS3 VM **8 GB static, 4 vCPU**; WSL shut down (`wsl --shutdown`) | P3 |
| **P3 Packet Tracer** | LAB 1 | about 0.6 to 1 GB [V] | P1 or P2 |
| **P5 Integration (tight)** | LAB 6 if GNS3 is needed | WSL 10 GB + GNS3 VM 8 GB + host 10 GB = 28 GB | nothing else |
| **P4 CML-Free (deferred)** | Cisco-native checks | 12 GB VM (1 GB idle + 5 × IOL 1 GB + ASAv 2 GB + hosts) [P/E] | **nothing else**, and only under Option 3 |

**Rules**

1. Fixed VM memory + WSL working set + host reserve must stay at or below 29 GB.
2. Never run P2 and P4 together.
3. Run every lab on mains power with Windows power mode set to *Best performance* [E].

**Proposed `.wslconfig`** (not applied). The file is `14_Automation/host/proposed/wslconfig.proposed`. It sets `memory=14GB`, `processors=10`, `swap=8GB` and `swapFile=E:\\WSL\\swap.vhdx`.

**Page file.** The 2.6 GB page file on C: gives a commit limit of only 34 GB. Hyper-V VM memory and the WSL VM both draw on commit charge, and a system-managed page file cannot grow while C: is nearly full. After C: is cleaned, keep the page file system-managed. Optionally add a system-managed page file on E: (admin, reboot) [E].

### E.2 Disk placement

**Hard rule.** Keep at least 10 GB free on every volume that hosts a dynamically expanding VHDX. A full volume pauses Hyper-V VMs and can corrupt the ext4 filesystem inside a WSL disk.

| Item | Volume | Budget | Remaining free afterwards |
|---|---|---|---|
| Program installs (GNS3, Wireshark/Npcap, draw.io, VMware upgrade) | C: | about 2 GB | **Requires cleanup first.** Target ≥ 25 GB free on C: |
| WSL Containerlab VHDX growth (FRR, Linux and NOS images) | E: `\WSL\Containerlab` | +20 GB | |
| WSL swap file | E: `\WSL\swap.vhdx` | 8 GB | |
| "CIB-Automation" WSL distro | E: `\WSL\CIB-Automation` | 5 GB | E: ≈ 14 GB (tight but above the floor) |
| GNS3 VM VHDX + appliance images (OPNsense, Linux) | G: `\Hyper-V\GNS3-VM` | 20 GB | |
| GNS3 projects | G: `\GNS3\projects` | 5 GB | G: ≈ 14 GB |
| Project repository, Wireshark captures, evidence | D: `\CIB-Banking-Network` | 10 GB | |
| Verified installers (deleted after install) and the WSL backup export | D: `\Lab-Downloads`, `D:\Lab-Backups` | 3 GB + 3.5 GB | D: ≈ 14 GB |
| CML-Free (deferred) | needs **45 to 50 GB** on one volume | none available | Impossible without cleanup |

**C: cleanup options.** All are your decision; I will not delete or move anything without approval.

1. Move the two VMware VMs out of the OneDrive work Documents folder: arian747 (20.6 GB) and Windows 7 x64 (8.3 GB), 28.9 GB in total. This frees space on C: and stops personal VMs syncing into a work tenant. **Moving them out of OneDrive removes them from that OneDrive cloud copy**, so confirm you have another copy first. The only volumes with room are E: or G:, and that eats into the budgets above.
2. Run Windows Disk Cleanup ("Clean up system files") for update leftovers.
3. Run a read-only "largest folders on C:" scan. I can run it and report back, without deleting anything.

---

## F. Installation execution plan

**Ground rules**

- Every step names its consequence, approval category, verification and rollback.
- **I do not click UAC prompts or licence agreements.** You do that yourself.
- I will not pass `--accept-package-agreements` / `--accept-source-agreements` to winget unless you explicitly approve it.
- Every installer is checked against its published SHA-256 and its Authenticode signer before it runs.

### F.0 Entry criteria for Phase 1

| ID | Criterion | Owner |
|---|---|---|
| EC-1 | DEC-001 (architecture) approved, or another option chosen | You |
| EC-2 | DEC-004 (VMware: upgrade or uninstall) decided | You |
| EC-3 | C: has at least 25 GB free | You (with my help) |
| EC-4 | Backups taken (F.1) | Me, with your approval |

### F.1 Stage 1: backups and baseline (no system change)

| Step | Action | Approval | Verification | Rollback |
|---|---|---|---|---|
| 1.1 | Re-run `Get-LabHostInventory.ps1` and save it as the pre-change baseline | None (read-only) | Report saved | n/a |
| 1.2 | `wsl --export Containerlab D:\Lab-Backups\Containerlab_2026-11-27.tar` (about 3 GB). Stops the distro, including the mora lab. | **Yes**: touches your existing lab | Tar file exists, size about 3 GB | Delete the tar |
| 1.3 | System restore point: `Checkpoint-Computer -Description "CIB-Lab pre-Phase1" -RestorePointType MODIFY_SETTINGS` | **Yes**: admin. Requires System Protection on C: (state unknown [U]) | `Get-ComputerRestorePoint` (admin) | n/a |

### F.2 Stage 2: Windows platform (admin + reboot)

| Step | Command (elevated PowerShell) | Consequence | Verification | Rollback |
|---|---|---|---|---|
| 2.1 | `Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -All -NoRestart` | Adds the Hyper-V management stack and Default Switch. VBS posture unchanged. **Reboot required.** BitLocker is off, so there is no recovery-key prompt risk. | Feature = Enabled; `Get-VMHost` works | `Disable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V-All` |
| 2.2 | `Add-LocalGroupMember -SID 'S-1-5-32-578' -Member $env:USERNAME` | The GNS3 GUI can manage the GNS3 VM without elevation. Hyper-V Administrators have full control of VMs; you are already a local admin, so the added exposure is marginal. Takes effect at next sign-in. | `whoami /groups` shows S-1-5-32-578 | `Remove-LocalGroupMember -SID 'S-1-5-32-578' -Member $env:USERNAME` |
| 2.3 | **Do not** enable `HypervisorPlatform`, **do not** turn off Memory Integrity | n/a | Inventory shows VBS 2 / HVCI running | n/a |

### F.3 Stage 3: VMware (per DEC-004)

- **Option 3a: upgrade (recommended if you still use the Kali or Windows VMs).**
  1. You sign in to the Broadcom Support Portal and download **26H1u1**.
  2. I verify the hash and signature.
  3. You run the in-place upgrade. It will offer to enable the Windows Hypervisor Platform, which Host VBS mode needs.
  4. Verify: VMware *Help > About* shows 26H1u1, and one existing VM powers on in Host VBS mode.
- **Option 3b: uninstall** (via *Settings > Apps*). The VM files stay on disk; nothing is deleted.

### F.4 Stage 4: WSL tuning (no admin)

| Step | Action | Consequence | Verification | Rollback |
|---|---|---|---|---|
| 4.1 | Create `%USERPROFILE%\.wslconfig` from `wslconfig.proposed` (no file exists today) | Caps WSL at 14 GB / 10 threads; swap moves to E: | `wsl -d Containerlab -- free -m` shows about 14 GB | Delete the file |
| 4.2 | `wsl --shutdown` | **Stops every running distro**, including the mora lab | `wsl -l -v` shows all Stopped | n/a |

### F.5 Stage 5: applications

Each file is downloaded only after you say yes. The filename, source and size are listed here.

| Step | File | Source | Size | Install | Verify |
|---|---|---|---|---|---|
| 5.1 | `Wireshark-4.6.10-x64.exe` (includes Npcap 1.90) | wireshark.org/download | 93 MB | Admin. Leave Npcap's "restrict to Administrators" **unchecked**, so Wireshark never has to run elevated. That is the safer trade-off. | SHA-256 vs `SIGNATURES-4.6.10.txt`; signer "Wireshark Foundation"; launches; lists the Wi-Fi interface |
| 5.2 | `draw.io-32.7.4-windows-installer.exe` | GitHub jgraph/drawio-desktop | 137 MB | Per-user, no admin | GitHub asset SHA-256 digest; Authenticode signer; opens a `.drawio` file |
| 5.3 | `GNS3-2.2.61-all-in-one.exe` | GitHub GNS3/gns3-gui v2.2.61 | 104 MB | Admin. **Deselect** the bundled Wireshark, Npcap and third-party extras. | Matches `.sha256` asset; GUI launches; *Help > About* = 2.2.61 |
| 5.4 | `GNS3.VM.Hyper-V.2.2.61.zip` | same release | 876 MB | Extract to `G:\Hyper-V\GNS3-VM`. **I read the bundled import instructions or script before anything runs.** Then static 8 GB memory, 4 vCPUs and `Set-VMProcessor -VMName "GNS3 VM" -ExposeVirtualizationExtensions $true` (VM off, elevated). | Matches `GNS3.VM.checksums.sha256`; GNS3 VM console reports **KVM support available: True**; GUI connects |
| 5.5 | Ubuntu LTS WSL image → "CIB-Automation" | Microsoft WSL catalogue | about 0.5 GB [E] | `wsl --install <distro> --name CIB-Automation --location E:\WSL\CIB-Automation`. Flags to be confirmed with `wsl --help` first [U]. | Distro starts; Python ≥ 3.13 present |
| 5.6 | Ansible 15.0.0 in a Python venv inside CIB-Automation | PyPI | about 0.1 GB | No admin | `ansible --version` reports core 2.22.0 |

### F.6 What needs your approval (summary)

| Category | Steps |
|---|---|
| Administrator rights (UAC: **you** approve) | 1.3, 2.1, 2.2, 3a/3b, 5.1, 5.3, 5.4 |
| Reboot | 2.1, possibly 3a |
| Security-relevant | 2.2 (group membership). Nothing in this plan lowers VBS, HVCI, Defender or firewall settings. |
| Licence acceptance (**you** click) | Wireshark/Npcap, GNS3, VMware, Ubuntu, Cisco (Packet Tracer update) |
| Accounts you create yourself | Broadcom (VMware), Cisco.com (CML-Free, later), Arista (cEOS, later) |
| Changes to your existing work | 1.2 and 4.2 stop the mora lab; 4.1 caps WSL memory for every distro |
| Downloads | 5.1 to 5.6 (names and sizes above) |

### F.7 Phase 2 verification tests (preview)

| ID | Test | Pass criterion |
|---|---|---|
| V-01 | GNS3 GUI ↔ GNS3 VM | Connected; versions match |
| V-02 | KVM in GNS3 VM | "KVM support available: True"; an Alpine or OPNsense QEMU node boots |
| V-03 | KVM in WSL2 | After `modprobe kvm_intel` (approval needed; non-persistent), `/dev/kvm` exists |
| V-04 | Containerlab smoke test | 2-node FRR 10.7.1 lab on a **non-172.20.20.0/24** management subnet; OSPF FULL; BGP Established |
| V-05 | Packet capture | Wireshark decodes OSPF Hellos from a containerlab link |
| V-06 | draw.io | Opens and saves a `.drawio` file in the repository |
| V-07 | Ansible | `ansible --version` and a ping-module run against the V-04 nodes |
| V-08 | Packet Tracer | Launches; a 2-switch VLAN/trunk test works |
| V-09 | Capacity baseline | Host RAM, CPU and temperature with 10, 20 and 30 FRR nodes, and with the GNS3 VM loaded |
