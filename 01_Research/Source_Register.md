# Research Source Register

All sources were accessed on **2026-11-27** unless stated otherwise.

**Reliability ratings**

- **A**: official vendor or standards body
- **B**: vendor community or knowledge base
- **C**: reputable secondary source
- **D**: unverified secondary source. Never relied on alone.

**How each Phase 3 source was read** (column "Read as"):

- **direct**: page read in full in the browser or by fetch.
- **extract**: only a search-engine extract was available, because the site blocked automated access (CAPTCHA, HTTP 403 or licence gate).
- **obtained**: the file is held but not text-read (see S-026).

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
| S-025 | CBE, Cybersecurity page: first Financial Cybersecurity Framework "issued and circulated"; **EG-FinCSF v2.0** launched (388 controls, more than 38 international standards, three-phase risk-based dynamic assessment); guideline list (incl. Remote Access Security, Zero-Trust Principles); first sectoral CERT. Read as: **direct** (built-in browser). | https://www.cbe.org.eg/en/cybersecurity | page updated 2026-11-23 | A | Research §2; BR-11, BR-15, BR-16 |
| S-026 | CBE, **EG-FinCSF v2.0** PDF. Obtained by the owner via browser (automated download refused). SHA-256 `09F32C067DF92F24A81E92166FBF683D8117BE3427F9D9522927679B462EB002`, 262 pages, AES-256 (V5/R6). **Publisher permissions: view only; copying, text extraction and printing disabled** (`/P=0xFFFFF0C0`). Read as: **obtained**; to be read in a viewer for Phase 11 mapping. | https://www.cbe.org.eg/-/media/project/cbe/page-content/rich-text/cybersecurity/cbe_eg-fincsf-v2,-d-,0_-2026.pdf | 2026 | A | TR-GEN-05, P3-02 |
| S-027 | EG-FinCIRT "About us": mission, CBE address and cbe.org.eg contact, FIRST and OIC-CERT membership, incident reporting via egfincirt.org.eg. Hosted on azurewebsites.net. Read as: **direct**. | https://egfincirt-wpn.azurewebsites.net/about-us/ | 2026 (copyright line) | B | Research §2.4; BR-20 |
| S-028 | CBE Financial Stability Report, March 2025 (EG-CSF being updated). Read as: **extract** (403 to automated client). | https://www.cbe.org.eg/-/media/project/cbe/page-content/rich-text/financial-stability/english/financial-stability-report-march-2025-eng.pdf | 2025-03 | A | Research §2 (context only) |
| S-029 | CIB FY2025 (4Q25) earnings release: 204 branches and 10 units; 1,434 ATMs; 2.5 million customers (more than 393 thousand new); more than 2.0 million online-banking users (+19 %); EGP 5.3 trillion digital transaction value (+60 %). Read as: **extract** (Imperva CAPTCHA). | https://www.cibeg.com/-/media/project/downloads/investor-relations/ir-library/earning-releases/2025/4q25-press-release.pdf | 2026 (FY25 results) | A | Research §1; DEC-009 |
| S-030 | CIB 2025 Annual Report "Banking Integrated into Everyday Life": 214 branches (**conflicts with S-029**), 1,434 ATMs, retail Internet Banking launch, Mobile Banking App, Business Banking Mobile App. Read as: **extract**. | https://www.cibeg.com/-/media/project/downloads/investor-relations/ir-library/annual-reports/2025/cib-ar25----final.pdf | 2026 | A | Research §1; P3-03 |
| S-031 | CIB 2024 Annual Report and Board of Directors report: "50 years of CIB in 2025"; Smart Wallet agent stores, bill payments, donations. Read as: **extract**. | https://annualreport24.cibeg.com/documents/CIB-AR24-Board-of-Directors-Report.pdf | 2025 | A | Research §1 |
| S-032 | Investegate RNS listing: "FY25 Earnings Release", Commercial International Bank (Egypt) SAE GDR (Reg S) (CBKD). Page carries only a site-generated AI summary, which is **rejected**; the issuer line is used. Read as: **direct**. | https://www.investegate.co.uk/announcement/rns/commercial-international-bank-egypt-sae-gdr-reg-s---cbkd/fy25-earnings-release-/9422490 | 2026 | C | Research §1.8 |
| S-033 | NIST CSWP 29, *The NIST Cybersecurity Framework (CSF) 2.0*, 2024-02-26; six functions GV/ID/PR/DE/RS/RC. Read as: **extract** (NIST FAQ and news release). | https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf | 2024-02-26 | A | BR-11; TR standards column |
| S-034 | PCI SSC blog: "Just Published: PCI DSS v4.0.1" (limited revision, 2024-06-11); v4.0 retired 2024-12-31 (secondaries). Read as: **extract**; the standard itself is licence-gated. | https://blog.pcisecuritystandards.org/just-published-pci-dss-v4-0-1 | 2024-06-11 | A | BR-10, BR-12 |
| S-035 | SWIFT CSCF v2026 (file dated 2025-07): secure-zone and jump-server wording (no Internet, separate admin access with MFA, operator PCs outside the zone). Read as: **extract** (HTTP 403). | https://www2.swift.com/knowledgecentre/rest/v1/publications/cscf_dd/70.0/CSCF_v2026_202507015.pdf | 2025-07 | A | BR-09, BR-13 |
| S-036 | SWIFT CSP 2026/2027 secondaries (Deloitte, BDO, Elevate Consult, usd AG, OPSWAT): 32 controls (26 mandatory, 6 advisory); 2.4 mandatory; attestation window from 2026-07-01; v2027 published 2026-07, SKV in scope. Read as: **extract**. | https://www.bdo.be/en-gb/insights/articles/2026/swift-customer-security-programme-v2026 ; https://www.usd.de/en/swift-cscfv2026-assessment-changes/ | 2025–2026 | C | Research §3 |
| S-037 | Cisco Design Zone (Campus and Branch); Campus LAN and WLAN Design Guide (2020); Cisco Unified Branch Design Guide; HA Campus Routed Access CVD. Located; **read in depth in Phase 4/7**. | https://www.cisco.com/c/en/us/solutions/design-zone/campus-branch.html | various | A | TR-CAM-02, TR-BRN-01 |
| S-038 | Egypt PDPL (Law 151 of 2020), Art. 3 carve-out for CBE-supervised entities; executive regulations MCIT Decree 816 of 2025. Read as: **extract** (legal secondaries; official Arabic text prevails). | https://www.loc.gov/item/global-legal-monitor/2020-10-29/egypt-countrys-first-law-on-protection-of-personal-data-enters-into-force/ ; https://chambers.com/practice-guides/guides/data-protection-privacy-2026/egypt/law-and-practice | 2020-10-29; 2026 | C | BR-17 |
| S-039 | Egyptian Banks Company (EBC): ACH, Instant Payment Network / InstaPay, Meeza, "123" shared network. Read as: **extract**. | https://newsroom.mastercard.com/news/eemea/en/newsroom/press-releases/en/2024/february/mastercard-and-the-egyptian-banks-company-join-forces-to-propel-egypt-s-economy-into-the-digital-age ; https://en.wikipedia.org/wiki/Egyptian_Banks_Company | 2024-02 | C | BR-08 |
| S-040 | Daily News Egypt quoting CBE Assistant Governor: InstaPay more than 16 million users, more than 1.1 billion transactions (June 2025). Read as: **extract**. | https://www.dailynewsegypt.com/2025/11/17/cbes-digital-transformation-push-lifts-financial-inclusion-to-76-3-in-june-2025-assistant-governor/ | 2025-11-17 | C | Research §2.7 |
| S-041 | Compliance-vendor page on CBE internet-banking authentication (two factors for high-risk transactions). **Single low-grade source; not relied on.** | https://fortanixor.com/compliance/egypt | n/a | D | Research §2.8 ([U]) |
| S-042 | Open Security Architecture mapping of the CBE framework v1 (5 functions, 23 domains). Superseded by v2.0; context only. | https://www.opensecurityarchitecture.org/frameworks/cbe-csf/ | 2022 | D | context only |

**Rejected sources.** These were found during research and excluded:

- Third-party "pre-activated" or "unlocked" Packet Tracer download pages (for example on hackmd.io). These are untrusted and possibly malicious.
- A blog claiming GNS3 2.2.61. It was superseded by the official GitHub release data (S-006), which confirms 2.2.61.
- Investegate's on-page "AI summary" of CIB's FY25 release (net income, deposits). It is model-generated text, not the issuer's announcement.
- A video transcript of an "Egypt Financial Cybersecurity Framework" (automate.video) and a news item on ghanamma.com. These are untraceable secondary copies, superseded by S-025.
