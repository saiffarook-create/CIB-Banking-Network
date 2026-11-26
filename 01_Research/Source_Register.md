# Research Source Register

All sources were accessed on **2026-11-27** unless stated otherwise.

**Reliability ratings**

- **A**: official vendor or standards body
- **B**: vendor community or knowledge base
- **C**: reputable secondary source
- **D**: unverified secondary source. Never relied on alone.

Phase 3 will add the CIB, CBE, NIST, PCI DSS and SWIFT CSCF sources.

| ID | Title / what it supports | URL | Published | Rating | Used in |
|---|---|---|---|---|---|
| S-001 | VMware blog: "Announcing VMware Workstation and Fusion 26H1" | https://blogs.vmware.com/cloud-foundation/2026/05/14/announcing-vmware-workstation-and-fusion-26h1/ | 2026-05-14 | A | DEC-004 |
| S-002 | Neowin: VMware Workstation Pro 25H2u1 / 26H1u1 release coverage (26H1u1 = 2026-09-03, VMSA-2026-0007; 25H2u1 = VMSA-2026-0002; free for all use, Broadcom account needed) | https://www.neowin.net/software/vmware-workstation-pro-25h2u1/ | 2026-02-27 | C | DEC-004 |
| S-003 | Broadcom KB 389469: "Virtualized Intel VT-x/EPT is not supported on this platform" | https://knowledge.broadcom.com/external/article/389469/virtualized-intel-vtxept-is-not-supporte.html | not shown | B | DEC-001 |
| S-004 | VMware blog: "VMware Workstation now supports Hyper-V mode" (WHP-based Host VBS mode) | https://blogs.vmware.com/workstation/2020/05/vmware-workstation-now-supports-hyper-v-mode.html | 2020-05 | A | DEC-001 |
| S-005 | Broadcom VMSA-2025-0013 (CVE-2025-41236 to -41239; Workstation fixed in 17.6.4) | https://support.broadcom.com/web/ecx/support-content-notification/-/external/content/SecurityAdvisories/0/35877 | 2025-07-15 | A | DEC-004 |
| S-006 | GNS3 GUI releases (v2.2.61 latest = 2026-07-30; v3.0.6 = 2026-01-28; v3.1.0a7 prerelease = 2026-10-21; Hyper-V VM asset 876 MB) | https://github.com/GNS3/gns3-gui/releases | see dates | A | Matrix C |
| S-007 | GNS3 documentation 3.1: GNS3 VM usage (Hyper-V listed as a supported VM platform) | https://docs.gns3.com/docs-3.1-en/gns3-vm/gns3-vm-usage | not shown | A | DEC-001, D.1 |
| S-008 | Cisco DevNet: Cisco Modeling Labs Free (v2.11: 5 network + 5 auxiliary nodes; IOL/IOL-L2/ASAv; images licensed only within CML; telemetry always on) | https://developer.cisco.com/docs/modeling-labs/cml-free/ | v2.11 docs | A | DEC-003 |
| S-009 | Cisco DevNet: CML System Requirements (VMware WS 17+, Player 17+, Fusion 13+, ESXi 7+, bare metal; VT-x + EPT; 8 GB / 4 cores / 32 GB minimum) | https://developer.cisco.com/docs/modeling-labs/system-requirements/ | v2.11 docs | A | DEC-003 |
| S-010 | Cisco DevNet: CML FAQ (per-node defaults: IOL 1 GB, IOL-L2 1 GB, ASAv 2 GB; refplat over 10 GB) | https://developer.cisco.com/docs/modeling-labs/faq/ | v2.11 docs | A | E.1 |
| S-011 | Containerlab releases (v0.83.0 = 2026-11-07) | https://github.com/srl-labs/containerlab/releases | 2026-11-07 | A | Matrix C, DEC-006 |
| S-012 | WSL-Containerlab releases (0.83.0-1.0 = 2026-11-08, 1,113 MB) | https://github.com/srl-labs/WSL-Containerlab/releases | 2026-11-08 | A | Matrix C |
| S-013 | FRRouting releases (frr-10.7.1 marked latest = 2026-08-31) | https://github.com/FRRouting/frr/releases | 2026-08-31 | A | Matrix C |
| S-014 | Wireshark download page (stable 4.6.10; old stable 4.4.20) | https://www.wireshark.org/download.html | accessed | A | Matrix C |
| S-015 | Npcap licence and OEM page (5-install limit; Wireshark-only copies exempt; OEM for redistribution / silent install) | https://github.com/nmap/npcap/blob/master/LICENSE ; https://npcap.com/oem/ | accessed | A | D.2 |
| S-016 | draw.io Desktop releases (v32.7.4 = 2026-11-18) | https://github.com/jgraph/drawio-desktop/releases | 2026-11-18 | A | Matrix C |
| S-017 | NetBox releases (v4.7.6 = 2026-11-24); netbox-docker (5.1.2 = 2026-11-13) | https://github.com/netbox-community/netbox/releases | 2026-11-24 | A | Matrix C |
| S-018 | PyPI: ansible 15.0.0, ansible-core 2.22.0 (Requires-Python ≥ 3.13); netmiko 4.8.0; napalm 5.2.0; nornir 3.6.1 | https://pypi.org/project/ansible-core/ | accessed | A | DEC-005 |
| S-019 | Ansible installation guide: control node requirements (Windows not supported). **Not re-fetched in Phase 0.** | https://docs.ansible.com/ansible/latest/installation_guide/intro_installation.html | n/a | A | DEC-005 |
| S-020 | Microsoft Learn: Advanced settings configuration in WSL (`memory` 50 %, `processors` all, `swap` 25 %, `swapFile` `%Temp%\swap.vhdx`, `nestedVirtualization` true on Windows 11) | https://learn.microsoft.com/en-us/windows/wsl/wsl-config | ms.date 2026-10-16 | A | E.1, wslconfig.proposed |
| S-021 | Microsoft Learn: Nested virtualization for Hyper-V (memory cannot be resized at runtime with nested on; non-Microsoft hypervisors in Hyper-V VMs unsupported) | https://learn.microsoft.com/en-us/windows-server/virtualization/hyper-v/nested-virtualization | 2025-06-10 | A | D.1, F.5 |
| S-022 | Intel ARK: Core i7-1265U specifications | https://www.intel.com/content/www/us/en/products/sku/226258/intel-core-i71265u-processor-12m-cache-up-to-4-80-ghz/specifications.html | n/a | A | A.1 |
| S-023 | Notebookcheck: i7-1265U (2P + 8E, 12 threads, P 1.8 to 4.8 GHz, E 1.3 to 3.6 GHz, 15 W) | https://www.notebookcheck.net/Intel-Core-i7-1265U-Processor-Benchmarks-and-Specs.589621.0.html | n/a | C | A.1 |
| S-024 | Cisco Community: Packet Tracer 9.0 new features (9.0.0 build 810) | https://community.cisco.com/t5/online-tools-and-resources/cisco-packet-tracer-9-0-new-features/td-p/5285503 | n/a | B | Matrix C |

**Rejected sources.** These were found during research and excluded:

- Third-party "pre-activated" or "unlocked" Packet Tracer download pages (for example on hackmd.io). These are untrusted and possibly malicious.
- A blog claiming GNS3 2.2.61. It was superseded by the official GitHub release data (S-006), which confirms 2.2.61.
