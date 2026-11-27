# Technical Requirements

| Field | Value |
|---|---|
| Document ID | CIB-NET-TRD-P03-001 |
| Version | 1.0 (baseline; derived from approved BRD 1.0) |
| Date | 2026-11-27 |
| Derived from | `Business_Requirements.md` (BR-01 to BR-26) |
| Traceability | `Requirements_Traceability_Matrix.csv`, generated and checked by `14_Automation/requirements/build_rtm.py` |

## 0. Conventions

**These are requirements, not designs.** Where a requirement says "selected in Phase 4", the choice belongs to the High-Level Design and must be argued there with alternatives (brief §6).

**Standard references:**

- `CSF:` NIST CSF 2.0 category.
- `PCI:` PCI DSS v4.0.1 requirement.
- `CSCF:` SWIFT CSCF v2026 control.
- `EGF:` EG-FinCSF v2.0 guideline topic.
- PCI and CSCF numbers are **[K]**: engineer's knowledge, to be re-checked against the standard text before Phase 11 (finding P3-07). EG-FinCSF **control** numbers are not cited, because the v2.0 text has not yet been read (P3-02).

**Expected validation level** (final level confirmed per lab):

- **EMU**: emulated, meaning a real protocol implementation such as FRR, Linux or Open vSwitch.
- **SIM**: simulated in Cisco Packet Tracer.
- **DOC**: documented only, with no running implementation.

**Test IDs:**

- T-01 to T-18 are the brief's §12 test matrix, in its order.
- T-19 to T-27 are added by this document (section 9).
- **REVIEW** means the requirement is verified by the phase's examiner review, not by a lab test.

## 1. General engineering

| ID | Requirement | Traces to | Standards | Verified by | Lab | Level |
|---|---|---|---|---|---|---|
| TR-GEN-01 | Every device configuration file names the device, role, platform or image, OS version and validation level in its header | BR-26, BR-01 | brief §8 | T-27 | ALL | n/a |
| TR-GEN-02 | Configurations contain only commands valid for the named platform and version, proven by loading them on that platform; otherwise the file is labelled DOC | BR-26 | brief §8 | T-27 | ALL | n/a |
| TR-GEN-03 | A naming convention for sites, devices, interfaces, VLANs and VRFs is defined before Phase 6 and enforced by a validation script | BR-03, BR-21 | CSF:ID.AM | T-27 | ALL | n/a |
| TR-GEN-04 | The HLD defines every site type (head office, PDC, DRDC, three branch tiers, off-site ATM, NOC, SOC) with its role, connectivity and representative lab instance | BR-02, BR-03 | brief §5 | REVIEW, T-01 | ALL | n/a |
| TR-GEN-05 | Every security control in the security architecture (Phase 11) maps to at least one EG-FinCSF v2.0 control and one NIST CSF 2.0 category, with gaps listed | BR-11 | EGF; CSF | REVIEW | DOC | DOC |

## 2. IP addressing

| ID | Requirement | Traces to | Standards | Verified by | Lab | Level |
|---|---|---|---|---|---|---|
| TR-IP-01 | Internal addressing uses RFC 1918 space only, allocated hierarchically by region, site and function, so that each site and each region is one summary | BR-03 | RFC 1918 | T-23 | ALL | n/a |
| TR-IP-02 | No prefix overlaps or duplicates anywhere in the plan; an automated check enforces this before any change | BR-03, BR-21 | CSF:ID.AM | T-23 | ALL | n/a |
| TR-IP-03 | Lab address space must not overlap the existing lab subnets on this host (172.20.20.0/24 mora; 172.31.254.0/24 and 172.31.255.0/24 test labs) or active WSL/Hyper-V NAT ranges | BR-25 | DEC-006 | T-23 | ALL | n/a |
| TR-IP-04 | Simulated "public" addresses use RFC 5737 documentation ranges; external ASNs use RFC 5398; internal ASNs use RFC 6996 private ranges | BR-01 | RFC 5737, 5398, 6996 | T-23 | ALL | n/a |
| TR-IP-05 | The plan is sized to design capacity: 400 branches, 3,000 ATMs, 5,000 head-office endpoints | BR-03 | DEC-009 | T-23 | DOC | DOC |

## 3. Campus (head office)

| ID | Requirement | Traces to | Standards | Verified by | Lab | Level |
|---|---|---|---|---|---|---|
| TR-CAM-01 | Redundant core and redundant distribution: no single device or link failure isolates a building or access block | BR-22 | CSF:PR.IR | T-11, T-12 | LAB1 | EMU/SIM |
| TR-CAM-02 | The access model (routed access vs Layer 2 access with a first-hop redundancy protocol) is selected in Phase 4 by documented trade-off; a Layer 2 domain never spans more than one access block | BR-22 | CVD (S-037) | T-12 | LAB1 | EMU/SIM |
| TR-CAM-03 | Where Layer 2 access is used, gateways are redundant (HSRP on Cisco, VRRP on FRR/Linux) and the active gateway is aligned with the spanning-tree root | BR-22 | CSF:PR.IR | T-11 | LAB1 | SIM/EMU |
| TR-CAM-04 | Spanning tree (Rapid-PVST+ or MST, chosen in Phase 4) has deterministic root placement, BPDU Guard on edge ports and Root Guard on distribution downlinks | BR-22 | CSF:PR.IR | T-12 | LAB1 | SIM |
| TR-CAM-05 | Layer 2 uplinks are bundled with LACP; routed uplinks use equal-cost multipath | BR-22 | IEEE 802.1AX | T-12 | LAB1 | SIM/EMU |
| TR-CAM-06 | User ports enforce DHCP snooping, Dynamic ARP Inspection and port security or 802.1X/MAB; the native VLAN carries no user traffic; unused ports are shut down and parked | BR-14, BR-15 | CSF:PR.PS; PCI:1, 2 | T-03 | LAB1 | SIM |
| TR-CAM-07 | Wired and wireless network access control uses 802.1X with RADIUS; the corporate SSID uses 802.1X; the guest SSID maps to the guest zone | BR-14, BR-16 | CSF:PR.AA; EGF:Zero-Trust | T-06 | LAB3 | EMU/DOC |

## 4. WAN

| ID | Requirement | Traces to | Standards | Verified by | Lab | Level |
|---|---|---|---|---|---|---|
| TR-WAN-01 | Every branch has two independent WAN transports; large branches also have two routers | BR-24, BR-22 | CSF:PR.IR | T-09, T-11 | LAB2 | EMU |
| TR-WAN-02 | All bank traffic over Internet or cellular transport is encrypted with IPsec; whether to encrypt over carrier MPLS is decided in Phase 4 (encryption recommended) | BR-17 | PCI:4; CSF:PR.DS | T-18 | LAB2 | EMU |
| TR-WAN-03 | Branches advertise only their own site summary and receive only a default route and DC/HO summaries; a branch can never become transit | BR-22, BR-24 | CSF:PR.IR | T-16 | LAB2 | EMU |
| TR-WAN-04 | Every WAN and external routing boundary has explicit import and export policy (prefix lists and route maps); eBGP without policy exchanges nothing (RFC 8212) | BR-22 | RFC 8212 | T-16 | LAB2 | EMU |
| TR-WAN-05 | Routes are summarised at site and regional boundaries according to the Phase 6 plan; summaries cannot create black holes when a component prefix is lost | BR-03, BR-22 | CSF:PR.IR | T-15 | LAB2 | EMU |
| TR-WAN-06 | Failure detection is fast enough to meet the 5-second WAN target (BFD where supported, tuned timers elsewhere) | BR-24 | DEC-011 | T-08, T-09 | LAB2 | EMU |
| TR-WAN-07 | Traffic is classified and DSCP-marked at the branch edge and queued on WAN egress (at least voice, transactional/ATM, interactive, bulk, scavenger); ATM and payment traffic is protected under congestion | BR-04, BR-07 | CSF:PR.IR | T-26 | LAB2 | EMU/DOC |
| TR-WAN-08 | SD-WAN concepts (transport independence, application-aware path selection, central policy) are demonstrated with open components and documented against vendor SD-WAN; no vendor SD-WAN controller is emulated because none is free | BR-25, BR-24 | brief §7B | T-09 | LAB2 | EMU/DOC |
| TR-WAN-09 | Each traffic class has a preferred transport; traffic moves on failure and returns after a hold-down without flapping | BR-24 | DEC-011 | T-09 | LAB2 | EMU |
| TR-WAN-10 | Off-site ATMs use two independent transports (one cellular), always encrypted, reaching only the ATM host zone | BR-07, BR-17 | PCI:1, 4 | T-05 | LAB3 | EMU |

## 5. Branch

| ID | Requirement | Traces to | Standards | Verified by | Lab | Level |
|---|---|---|---|---|---|---|
| TR-BRN-01 | One configuration template per branch tier; any branch is generated from its template plus site variables | BR-03, BR-21 | CVD (S-037) | T-27 | LAB3 | EMU |
| TR-BRN-02 | Branch zones (teller, staff, ATM, POS, voice, CCTV/IoT, printers, guest, management) are separate segments with default-deny policy between them | BR-14, BR-16 | CSF:PR.IR; EGF:Zero-Trust | T-02, T-03, T-05 | LAB3 | EMU |
| TR-BRN-03 | Guest wireless reaches the Internet only (local breakout through a firewall, or tunnelled to the DMZ; chosen in Phase 4) and never reaches an internal zone | BR-14 | CSF:PR.IR | T-06 | LAB3 | EMU |
| TR-BRN-04 | CCTV and IoT devices reach only their recorder or management platform | BR-14 | CSF:PR.IR | T-03 | LAB3 | EMU |
| TR-BRN-05 | Branch devices are managed only through the management zone or out-of-band path | BR-15 | CSF:PR.AA | T-14 | LAB3 | EMU |
| TR-BRN-06 | Teller and staff endpoints reach data-centre applications across the WAN with defined paths and QoS class | BR-04, BR-05 | CSF:PR.IR | T-01, T-04 | LAB6 | EMU |

## 6. Data centre and disaster recovery

| ID | Requirement | Traces to | Standards | Verified by | Lab | Level |
|---|---|---|---|---|---|---|
| TR-DC-01 | Spine-and-leaf fabric with a Layer 3 underlay and ECMP; no single spine or leaf failure isolates a dual-homed service | BR-22 | CSF:PR.IR | T-12 | LAB4 | EMU |
| TR-DC-02 | The underlay protocol (eBGP per RFC 7938, or OSPF) is selected in Phase 4 with documented trade-offs | BR-22 | RFC 7938 | T-07, T-08 | LAB4 | EMU |
| TR-DC-03 | Each security zone (production applications, CDE, SWIFT, partner, management) is its own VRF; traffic between VRFs passes only through a firewall | BR-09, BR-10, BR-12, BR-13, BR-14 | PCI:1; CSCF:1.1 | T-19, T-20 | LAB4 | EMU |
| TR-DC-04 | An EVPN-VXLAN overlay is used only if the emulation platform is proven to support it (FRR with Linux VXLAN, tested first); otherwise it is documented | BR-22 | RFC 7432, 8365 | T-01 | LAB4 | EMU/DOC |
| TR-DC-05 | Server gateways are redundant (distributed anycast gateway or FHRP); a leaf or gateway failure is transparent to dual-homed servers | BR-22 | CSF:PR.IR | T-11 | LAB4 | EMU |
| TR-DC-06 | The interconnect between the primary and DR data centres is routed; any Layer 2 stretch needs a documented application justification | BR-23 | CSF:PR.IR | T-21 | LAB6 | EMU |
| TR-DC-07 | After DR activation, service prefixes are advertised from the DR data centre and WAN and Internet paths follow within 5 minutes | BR-23 | DEC-011; CSF:RC.RP | T-21 | LAB6 | EMU |
| TR-DC-08 | The replication path between data centres is separated from user traffic and sized for the RPO target | BR-23 | DEC-011 | T-21 | DOC | DOC |

## 7. Security

| ID | Requirement | Traces to | Standards | Verified by | Lab | Level |
|---|---|---|---|---|---|---|
| TR-SEC-01 | The Internet edge has two ISPs, two edge routers, eBGP to both ISPs with inbound and outbound policy, and a firewall pair between the edge and the DMZ | BR-06, BR-24 | CSF:PR.IR | T-10, T-13 | LAB2 | EMU |
| TR-SEC-02 | The DMZ separates the Internet-facing presentation tier from the application tier; the Internet never reaches an internal zone directly | BR-06 | PCI:1; CSF:PR.IR | T-03 | LAB5 | EMU |
| TR-SEC-03 | Firewalls enforce zone-based, default-deny policy; every rule records its source, destination, service, owner and business reason in the policy matrix | BR-14, BR-16 | PCI:1; EGF:Zero-Trust | T-03 | LAB5 | EMU |
| TR-SEC-04 | Intrusion detection or prevention inspects the Internet edge and the entrances to restricted zones (open-source engine; platform confirmed in Phase 4) | BR-19 | PCI:11; CSF:DE.CM | T-24 | LAB5 | EMU/DOC |
| TR-SEC-05 | The CDE admits only approved flows; segmentation is tested from every other zone | BR-10, BR-12 | PCI:1, 11; CSF:PR.IR | T-19 | LAB5 | EMU |
| TR-SEC-06 | The SWIFT secure zone is a separate zone: entry via jump server only, no Internet access, MFA, administrator and operator paths separated, back-office data flows protected | BR-09, BR-13 | CSCF:1.1, 1.4, 2.1, 2.4, 4.2 | T-20 | LAB5 | EMU |
| TR-SEC-07 | Device administration uses TACACS+ (or RADIUS where TACACS+ is unsupported) with per-user accounts and command authorisation where supported; a local account is used only when AAA is unreachable | BR-15 | PCI:8; CSF:PR.AA | T-24 | LAB5 | EMU |
| TR-SEC-08 | Management plane: SSHv2 only (no Telnet or HTTP), SNMPv3 authPriv only, management ACLs, control-plane protection where the platform supports it | BR-15 | PCI:2; CSF:PR.PS | T-14 | LAB5 | EMU/SIM |
| TR-SEC-09 | Privileged access goes through jump hosts with MFA; administration protocols are denied from user and branch zones | BR-15, BR-16 | EGF:Remote Access Security; PCI:8 | T-14 | LAB5 | EMU |
| TR-SEC-10 | Each external party (payment rails, SWIFT, card networks, vendors) has its own firewalled partner zone; vendor remote access is brokered and recorded | BR-18, BR-08 | EGF:Remote Access Security; CSF:GV.SC | T-03 | LAB6 | EMU |
| TR-SEC-11 | Internal zones resolve DNS only through internal resolvers with malicious-domain filtering; direct outbound DNS is blocked | BR-16 | CSF:DE.CM | T-03 | LAB5 | EMU |
| TR-SEC-12 | Traffic on untrusted networks uses strong encryption (IPsec or TLS) with current algorithms only | BR-17 | PCI:4; CSF:PR.DS | T-18 | LAB2 | EMU |

## 8. Operations, automation and lab

| ID | Requirement | Traces to | Standards | Verified by | Lab | Level |
|---|---|---|---|---|---|---|
| TR-OPS-01 | All devices send timestamped logs to a central SIEM; retention is at least 12 months, with 3 months immediately available | BR-19, BR-20 | PCI:10; CSF:DE.CM | T-24 | LAB5 | EMU |
| TR-OPS-02 | All devices synchronise to at least two internal NTP sources, authenticated where supported | BR-20 | PCI:10; CSF:DE.CM | T-25 | LAB5 | EMU |
| TR-OPS-03 | The NOC monitors interfaces, routing adjacencies and resources over SNMPv3 or streaming telemetry, with alarms | BR-19 | CSF:DE.CM | T-07 | LAB6 | EMU |
| TR-OPS-04 | An out-of-band management network stays reachable when the production network fails | BR-15, BR-22 | CSF:PR.IR | T-14 | LAB6 | EMU |
| TR-OPS-05 | Configuration backups are automated, versioned in Git and proven restorable | BR-21 | CSF:PR.DS, RC.RP | T-22 | LAB6 | EMU |
| TR-OPS-06 | Changes are validated before deployment: platform syntax, IP-plan conformance and policy checks | BR-21 | CSF:PR.PS | T-23, T-27 | ALL | EMU |
| TR-OPS-07 | Packet capture is available at key points to produce incident evidence | BR-20 | CSF:RS.AN | T-18 | ALL | EMU |
| TR-AUT-01 | An interface inventory is generated from the running devices | BR-21 | CSF:ID.AM | T-27 | LAB6 | EMU |
| TR-AUT-02 | Routing state (adjacencies, expected prefixes) is checked automatically | BR-21, BR-26 | CSF:DE.CM | T-07, T-08 | ALL | EMU |
| TR-AUT-03 | An automated connectivity test suite writes evidence files | BR-26 | brief §12 | T-01 | ALL | EMU |
| TR-AUT-04 | Configurations are generated from templates and a source of truth | BR-03, BR-21 | brief §8 | T-27 | ALL | EMU |
| TR-LAB-01 | Each lab fits the host budget: at most 10 GB of WSL memory, leaving at least 8 GB of host RAM free (Phase 2: about 21 MiB per FRR node) | BR-25 | V-09 | T-01 | ALL | n/a |
| TR-LAB-02 | Each lab states, per function, whether it is EMU, SIM or DOC | BR-26 | brief §9 | T-27 | ALL | n/a |
| TR-LAB-03 | Lab persistence follows DEC-008 | BR-26 | DEC-008 | T-01 | ALL | n/a |

## 9. Test catalogue

| Test | Name | Source |
|---|---|---|
| T-01 | Normal end-to-end connectivity | brief §12.1 |
| T-02 | Inter-VLAN communication | brief §12.2 |
| T-03 | Unauthorised inter-VLAN / inter-zone communication | brief §12.3 |
| T-04 | Branch-to-data-centre traffic | brief §12.4 |
| T-05 | ATM isolation | brief §12.5 |
| T-06 | Guest network isolation | brief §12.6 |
| T-07 | OSPF adjacency failure | brief §12.7 |
| T-08 | BGP peer failure | brief §12.8 |
| T-09 | WAN link failure | brief §12.9 |
| T-10 | Primary ISP failure | brief §12.10 |
| T-11 | Redundant router failure | brief §12.11 |
| T-12 | Core switching failure | brief §12.12 |
| T-13 | Firewall failover, where supported | brief §12.13 |
| T-14 | Unauthorised management access | brief §12.14 |
| T-15 | Routing black-hole investigation | brief §12.15 |
| T-16 | Incorrect route advertisement | brief §12.16 |
| T-17 | Asymmetric traffic investigation | brief §12.17 |
| T-18 | Packet capture and protocol analysis | brief §12.18 |
| T-19 | CDE segmentation test from every other zone | this document |
| T-20 | SWIFT secure-zone test (no Internet, jump-server-only entry, admin/operator separation) | this document |
| T-21 | Data-centre site failure and DR re-routing | this document |
| T-22 | Configuration backup and restore | this document |
| T-23 | IP plan overlap and duplicate validation | this document |
| T-24 | AAA, logging and IDS event verification | this document |
| T-25 | Time synchronisation verification | this document |
| T-26 | QoS under WAN congestion | this document |
| T-27 | Configuration generation and lint (header, platform syntax, naming) | this document |

T-17 (asymmetric traffic) has no TR of its own: it is a troubleshooting exercise run in LAB 6 across the stateful firewalls that TR-SEC-01 and TR-SEC-03 introduce.
