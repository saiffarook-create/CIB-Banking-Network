# High-Level Design: Reference Bank Enterprise Network

| Field | Value |
|---|---|
| Document ID | CIB-NET-HLD-P04-001 |
| Version | 1.1 (2026-11-27): DEC-022 applied (dedicated ATM hub per DC; hub sizing corrected). v1.0 = baseline with DEC-012 to DEC-019. Changes go through the decision log. |
| Date | 2026-11-27 |
| Inputs | BRD v1.0 and TRD v1.0 (`02_Business_Requirements/`), DEC-001 to DEC-011, feasibility tests PF-00, PF-01, PF-01b (`15_Testing/phase4/`) |
| Diagram | `03_High_Level_Design/HLD_Overview.drawio` (editable) and `HLD_Overview.png` |

**Tags:**

- **[D]** a design decision (logged as DEC-0xx; DEC-012 to DEC-019 approved).
- **[A]** an engineering assumption.
- **[V]** a fact verified by a test on this platform.

Nothing in this document describes CIB's real network (BR-01). Addresses and ASNs are placeholders until the Phase 6 plan.

**Validation levels:** **EMU** emulated (FRR, Linux), **SIM** Packet Tracer, **DOC** documented only.

---

## 1. The design in one page

| Domain | Design | Decision | Evidence / risk |
|---|---|---|---|
| Head-office campus | Three tier; Layer 2 access in a loop-free topology (no VLAN spans two access switches); Layer 3 at the distribution pair with a first-hop redundancy protocol; OSPF multi-area | DEC-012 | Convergence ≤ 1 s to be measured in LAB 1 (PF-05) |
| Data centres (primary PDC, disaster recovery DRDC) | Spine-leaf fabric; eBGP underlay (RFC 7938); EVPN-VXLAN overlay with symmetric IRB and anycast gateway; BFD on every fabric session | DEC-014 | **[V] PF-01: 13/13 PASS; PF-01b: BFD 0.8 s vs hold timer 9.2 s** |
| WAN | Hybrid transports per branch tier; IPsec overlay on *every* transport (including MPLS); three hubs per DC (MPLS, Internet, ATM; DEC-022); eBGP with one private ASN per branch; VRFs carried as EVPN type-5 over the overlay | DEC-013 | IPsec + VXLAN/EVPN over the overlay: feasibility test PF-02 in Phase 8 |
| Segmentation | Nine VRFs (macro-segmentation); traffic between VRFs only through a firewall; no route-target leaking | DEC-015 | Policy matrix in Phase 11; tests T-03, T-19, T-20 |
| Routing domains | OSPF inside the campus only; BGP everywhere else; **no mutual redistribution anywhere**; summarise at every hierarchy boundary | DEC-016 | T-15, T-16 |
| Internet edge | Per DC: two ISPs, two edge routers, perimeter firewall pair, DMZ; public prefixes advertised from PDC, with DRDC as AS-path-prepended standby | DEC-017 | T-10 |
| Guest Wi-Fi | Local breakout from a guest/Internet VRF that has no route to any internal VRF; never carried on the overlay | DEC-018 | T-06 |
| Management, NOC/SOC, SWIFT | Out-of-band management at HQ and DCs; in-band MGMT VRF to branches; locally hosted SWIFT secure zone in both DCs | DEC-019 | T-14, T-20 |

## 2. Architecture principles

| # | Principle | Why (trace) |
|---|---|---|
| AP-1 | **Route, don't bridge.** Layer 2 never crosses a site boundary; inside a site it is confined to one access switch or one VNI. | Failure containment; TR-CAM-02, TR-DC-06 |
| AP-2 | **Segment with VRFs first, firewall between them.** A missing route is a stronger control than an ACL entry. | BR-14, BR-16, TR-DC-03 |
| AP-3 | **Encrypt every transport the bank does not own**, carrier MPLS included; one transport-independent overlay. | BR-17, TR-WAN-02, TR-SEC-12 |
| AP-4 | **Explicit routing policy on every boundary.** No eBGP session without import/export policy; prefix lists everywhere. | TR-WAN-03, TR-WAN-04 |
| AP-5 | **Summarise at every hierarchy boundary**: access block → campus → site → region. | TR-WAN-05, BR-03 |
| AP-6 | **Fail fast and fail predictably.** BFD on routing adjacencies ([V] PF-01b); deterministic primary/backup paths; no flapping. | BR-22, BR-24, DEC-011 |
| AP-7 | **Default deny** in every firewall policy; every allowed flow has an owner and a reason. | TR-SEC-03 |
| AP-8 | **Management is a separate network**: out-of-band where possible, MGMT VRF otherwise; administration only through jump hosts with MFA. | BR-15, TR-SEC-08/09 |
| AP-9 | **Templates over hand-crafting.** Every branch, leaf and hub comes from a template plus variables. | BR-03, TR-AUT-04 |
| AP-10 | **No claim without evidence.** Each function is EMU, SIM or DOC, and stated as such. | BR-26 |

## 3. Enterprise topology

![HLD overview](HLD_Overview.png)

| Site / domain | Role | Connectivity [A] | Lab |
|---|---|---|---|
| Head office (HQ) | Corporate users, executive, corporate banking, NOC and SOC (primary) | Dual metro Ethernet links: one to PDC, one to DRDC (encrypted) | LAB 1, 6 |
| Primary data centre (PDC) | Active site for Tier-1 services; WAN hubs; Internet edge; partner edge; SWIFT secure zone; CDE | Two ISPs; MPLS carrier; Internet hubs; DCI to DRDC; metro link to HQ | LAB 4, 5, 6 |
| DR data centre (DRDC) | Warm standby for Tier-1 services; second set of WAN hubs; second Internet edge; NOC/SOC secondary consoles | Same as PDC | LAB 4, 6 |
| Large branch (20 → 40) | Retail, corporate desk, wealth; 2–4 ATMs | MPLS + Internet DIA; **two routers** | LAB 3, 6 |
| Standard branch (130 → 250) | Retail; 1–3 ATMs | MPLS + Internet broadband; one router (second optional) | LAB 3 |
| Small branch / unit (60 → 110) | Retail; 0–1 ATM | Internet broadband + LTE/5G; one router | LAB 3, 6 |
| Off-site ATM (580 → 1,200) | One ATM | LTE/5G + broadband (two operators); small router; ATM VRF only | LAB 3 |
| Partners | EBC national rails (ACH, IPN/InstaPay, Meeza, 123), card networks, SWIFT network, service providers | Dedicated circuits into the partner edge in each DC | LAB 5, 6 |

## 4. Segmentation architecture (DEC-015)

### 4.1 VRFs (macro-segmentation)

| VRF | Contents | Present at | On the WAN overlay? |
|---|---|---|---|
| **USER** | Staff, tellers, corporate banking users, printers, IP phones (each a separate subnet and zone) | HQ, branches | Yes |
| **ATM** | ATMs (branch and off-site) | Branches, off-site ATMs, DCs (ATM host zone) | Yes |
| **CDE** | Card data environment: card systems in the DCs; payment terminals in branches | DCs, branches (terminal segment only) | Yes |
| **IOT** | CCTV, access control, building systems | HQ, branches, DCs (recorders and management) | Yes |
| **PROD** | Internal application servers (core banking, channels back end) | DCs | DC-to-DC only |
| **DMZ** | Internet-facing presentation tier, proxies | DCs | No |
| **PARTNER** | External-party connections (one firewall zone per partner) | DCs | No |
| **SWIFT** | SWIFT secure zone | DCs | No (DC-to-DC replication only) |
| **MGMT** | Device management, AAA, NTP, logging, NMS, jump hosts | Everywhere | Yes |
| *GUEST / INET* (front-door) | Guest Wi-Fi and the Internet underlay that carries IPsec | Branches, HQ | **Never**: local only (DEC-018) |

### 4.2 Rules

1. **Traffic between VRFs passes only through a firewall.** In the DCs this is the DC firewall cluster on the service leaves; in branches it is the branch router's stateful firewall. There is no route-target import between VRFs.
2. **The CDE is minimised.** Branch payment terminals sit in their own CDE subnet. The branch CDE segment is in PCI scope by design, and nothing else in the branch is.
3. **SWIFT is never reachable from the WAN.** Operators reach it only through the SWIFT jump servers (section 10).
4. Zones *inside* a VRF (for example teller vs staff in USER) are enforced by the branch or DC firewall policy (Phase 11 matrix).

## 5. Routing architecture (DEC-016)

### 5.1 Protocol per domain

| Domain | Protocol | Notes |
|---|---|---|
| HQ campus | **OSPF, multi-area**: area 0 = core and core-distribution links; one area per distribution block (totally stubby: default + summary only) | VRF-lite at core and distribution for USER, IOT and MGMT; one OSPF instance per VRF |
| HQ ↔ DCs | eBGP per VRF over the encrypted metro links | HQ behaves as a "super-branch" on the overlay |
| DC fabric | eBGP underlay (RFC 7938) + BGP EVPN overlay | [V] PF-01 |
| WAN overlay | eBGP between each branch (its own private ASN) and the hubs; EVPN type-5 per VRF | PF-02 in Phase 8 |
| Internet edge | eBGP to two ISPs; iBGP between the two edge routers in a DC | Public AS and prefixes are documentation values |
| Partners | eBGP where the partner supports it, otherwise static routes with tracking | NAT at the partner edge for overlapping partner space |

### 5.2 Autonomous systems (placeholders until Phase 6) [D]

| AS | Used by |
|---|---|
| 65000 | WAN hubs (all six, iBGP across both DCs; route reflectors at scale, Phase 8) |
| 65110 / 65210 | PDC / DRDC spines; leaves 65111–65199 / 65211–65299 |
| 65300 | HQ border |
| 4200000000 + site-id | One per branch or off-site ATM router (RFC 6996 4-byte private): about 94 million values, so 400 branches plus 3,000 ATMs fit with no reuse and no `allowas-in` |
| 64496 (documentation, RFC 5398) | The bank's public AS at the Internet edge; ISPs are 64497 and 64498 |

### 5.3 Redistribution and summarisation

- **No mutual redistribution anywhere.** At the HQ border, BGP is *not* redistributed into OSPF. The border originates a default route and the DC/branch aggregates into OSPF, and advertises the HQ aggregate into BGP with an `aggregate-address`/`network` statement. One-way origination cannot create a routing loop (TR-WAN-05, T-15).
- **Branch → hubs:** one aggregate per VRF per branch. **Hubs → branch:** a default route per VRF plus the DC aggregates only. A branch can never become transit (TR-WAN-03; outbound prefix list = own aggregates only).
- **Black-hole safety:** every aggregate is backed by a discard route (`Null0` / blackhole) at its origin, and an aggregate is advertised only while at least one component exists (T-15).

## 6. Data centre and DR (DEC-014)

| Element | Design |
|---|---|
| Fabric (per DC) | 2 spines; leaves in pairs: **border leaves** (WAN hubs, Internet edge, partner edge, DCI), **service leaves** (DC firewall cluster), **server leaves**. Representative lab: 2 spines + 4 leaves per DC. |
| Underlay | eBGP, one AS for the spines and one per leaf pair; loopbacks only advertised; **BFD 300 ms × 3** on every session ([V] PF-01b: 0.8 s vs 9.2 s without). |
| Overlay | BGP EVPN; one **L3VNI per VRF** (symmetric IRB: a leaf needs only the subnets it serves, [V] PF-01 C7); L2VNIs only where a subnet spans leaves inside one DC; **distributed anycast gateway** (same IP and MAC on every leaf). Route targets set explicitly (auto-derived RTs differ per leaf AS in eBGP EVPN). **ARP/ND suppression on every L2VNI**: PF-01 ran without it, and its captures show ARP flooded across the fabric; the kernel support was proven in PF-00. |
| Server attachment | Dual-homed. EVPN multihoming (ESI) is the target, **subject to PF-04 in Phase 10**; fallback is an active/standby bond. |
| Inter-VRF | Each VRF has a default route towards the DC firewall cluster, which routes between VRFs (AP-2). |
| DCI | **Routed**: EVPN type-5 between the border leaves of PDC and DRDC over encrypted DCI links. **No Layer 2 stretch** (TR-DC-06). |
| DR model | Tier-1 services are active in PDC and warm in DRDC. The DRDC fabric holds the same service subnets but **does not advertise them** until DR activation; activation is an automated, audited route-policy change. The network part is targeted at ≤ 5 min (DEC-011). Application failover and data replication are BCP concerns (DOC). |
| Replication | Dedicated replication path between DCs, separate from user traffic (TR-DC-08, DOC). |

## 7. WAN (DEC-013)

### 7.1 Transports and overlay

| Tier | Transport 1 | Transport 2 | Routers | Tunnels |
|---|---|---|---|---|
| Large branch | MPLS (carrier) | Internet DIA | 2 (one per transport) | 4: each transport to one hub in PDC and one in DRDC |
| Standard branch | MPLS | Internet broadband | 1 (2nd optional) | 4 |
| Small branch | Internet broadband | LTE/5G | 1 | 4 (Internet hubs only) |
| Off-site ATM | LTE/5G (operator A) | Broadband or LTE (operator B) | 1 small router | 4 (ATM hubs only, DEC-022); ATM and MGMT VRFs only |

- **Hubs:** each DC has an MPLS hub, an Internet hub for branches and a **dedicated ATM hub** (DEC-022), so there are 6 hubs. At DEC-009 capacity, per DC: **MPLS hub 290, Internet hub 510, ATM hub 2,400 tunnels** (`Physical_Topology.md` §5).
  - **Change history:** v1.0 had 4 hubs and estimated "about 400 + 1,200 tunnels" per Internet hub. That undercounted: small branches and off-site ATMs have two Internet-type transports each, so one Internet hub per DC would have carried 2,910 tunnels. Found in Phase 5 by computing from the source of truth; corrected in v1.1.
- **Overlay:** route-based IPsec (IKEv2, AES-GCM) on **every** transport, including MPLS (AP-3). VRFs are carried as EVPN type-5 inside VXLAN *inside* the IPsec tunnel, so there is one tunnel per path and not one per VRF (a 5x reduction).
- **Topology:** hub-and-spoke with dual hubs. Branch-to-branch traffic is small in a bank and flows through a hub, where it is inspected. Spoke-to-spoke tunnels are not built.
- **MTU:** IPsec plus VXLAN adds about 110 bytes. Tunnel MTU is set explicitly and TCP MSS is clamped (Phase 8 detail).

### 7.2 Path selection and failover

- **Preferred DC:** PDC hubs are preferred (higher local preference), and DRDC hubs are standby.
- **Preferred transport per traffic class:** ATM, card and teller transactions prefer MPLS; bulk prefers Internet.
- **Failure detection:** BFD on every overlay BGP session (1 s × 3), which meets the 5 s branch target (DEC-011). Traffic returns after a hold-down timer, which stops flapping (TR-WAN-09).
- **SD-WAN honesty (TR-WAN-08):** these are the *concepts* of SD-WAN (transport independence, segmentation, application-aware path selection, central policy via templates). They are built from open components. No vendor SD-WAN controller is emulated or claimed.

### 7.3 QoS model [A] (detail in Phase 8)

| Class | DSCP | Treatment on WAN egress |
|---|---|---|
| Voice | EF | Priority queue, policed at 10 % |
| Critical transactions (ATM, card, teller, payments) | AF31 | Guaranteed 30 % |
| Network control and management | CS6, CS2 | Guaranteed 5 % |
| Interactive business | AF21 | Guaranteed 25 % |
| Bulk (backup, updates) | AF11 | Guaranteed 10 % |
| Scavenger | CS1 | 1 %, dropped first |
| Default | 0 | Remaining |

Marking is done at the branch edge. The DSCP is copied to the outer IPsec header so that the carrier and the shaping queues can see it.

## 8. Branch design

| Element | Large | Standard | Small | Off-site ATM |
|---|---|---|---|---|
| Routers | 2 (iBGP between them, same branch AS) | 1 | 1 | 1 |
| LAN | Two access switches; first-hop redundancy on the two routers | One access switch | Router ports / one small switch | Router only |
| Zones (VLAN → VRF) | Teller, staff, corporate desk, voice, printers → USER; ATM → ATM; payment terminals → CDE; CCTV/IoT → IOT; corporate Wi-Fi (802.1X) → USER; guest Wi-Fi → GUEST; management → MGMT | Same, without corporate desk | Teller/staff, ATM (if any), CCTV, corporate Wi-Fi, MGMT | ATM, MGMT |
| Firewall | Stateful zone policy on the branch routers (default deny between zones) | Same | Same | Same |
| Guest | Local Internet breakout from GUEST (DEC-018) | Same | Same | n/a |

## 9. Head-office campus (DEC-012)

- **Core:** two core switches, L3 point-to-point links with ECMP. OSPF area 0.
- **Distribution:** one distribution pair per building block, which is the L3 boundary. First-hop redundancy (HSRP in Cisco syntax, VRRP in the emulation) is aligned with the spanning-tree root.
- **Access:** dual-homed Layer 2 uplinks bundled with LACP. **Every VLAN is confined to one access switch**, so the topology is loop-free and spanning tree blocks nothing in normal operation. It is a safety net, with BPDU Guard on edge ports and Root Guard on distribution downlinks.
- **Port security:** 802.1X/MAB with dynamic VLAN assignment, plus DHCP snooping, Dynamic ARP Inspection and IP source guard.

## 10. Security architecture (overview; detail in Phase 11)

| Function | Placement |
|---|---|
| Perimeter firewalls | A pair per DC between the Internet edge and the DMZ |
| DC firewall cluster | Service leaves in each DC; all inter-VRF traffic |
| Branch firewall | Stateful zone policy on the branch router(s) |
| IDS/IPS | Internet edge, and the entrances to CDE, SWIFT and PARTNER |
| CDE | VRF CDE; segmentation tested from every other zone (T-19) |
| SWIFT secure zone | **Locally hosted** messaging and communication interfaces (A1/A2-style, the most demanding to segment) in VRF SWIFT in both DCs. Entry only via **separate operator and administrator jump servers** with MFA; no Internet route; back-office flows over a protected, logged path (CSCF 2.4) (DEC-019) |
| Partner edge | One firewall zone per external party; NAT for overlapping space; all flows logged |
| NAC and AAA | 802.1X/MAB with RADIUS for endpoints; TACACS+ for device administration; servers in MGMT at both DCs |
| DNS | Internal resolvers with response-policy filtering; outbound DNS only from the resolvers |

## 11. Management, NOC and SOC (DEC-019)

- **Out-of-band network:** dedicated OOB switches and console access in HQ and both DCs, reachable when production is down (TR-OPS-04).
- **Branches:** managed in-band through the MGMT VRF on the overlay. Large branches may add an LTE out-of-band link [A].
- **Services in MGMT, duplicated in both DCs:**
  - NTP: stratum-2 servers, authenticated.
  - AAA servers.
  - Syslog collector, then SIEM.
  - Network monitoring (SNMPv3 authPriv or telemetry).
  - Configuration backup to Git.
  - Jump hosts with MFA.
- **NOC and SOC:** primary at HQ; secondary consoles at DRDC.

## 12. Resilience: failure → mechanism → target → test

| Failure | Mechanism | Target (DEC-011) | Test |
|---|---|---|---|
| DC fabric link, clean (carrier loss) | ECMP; kernel removes the path immediately | ≤ 1 s | **[V] PF-01 C12: 0 loss** |
| DC fabric link, silent (gray) | BFD 300 ms × 3 tears down BGP | ≤ 1 s | **[V] PF-01b: 0.8 s** |
| Spine or leaf node | ECMP + BFD; dual-homed servers | ≤ 1 s | T-11, T-12 |
| Campus distribution switch | FHRP failover; LACP member loss | ≤ 1 s | T-11, T-12 (PF-05) |
| Branch WAN transport | BFD on overlay BGP (1 s × 3) → other transport | ≤ 5 s | T-09 |
| Branch router (large) | Second router; FHRP; iBGP | ≤ 5 s | T-11 |
| WAN hub | Second hub in the same DC transport, then the DRDC hub | ≤ 5 s | T-08 |
| ISP | Second ISP; outbound immediate, inbound via BGP | ≤ 5 s out / ≤ 3 min in | T-10 |
| Firewall node | Stateful HA pair | Session survival where supported | T-13 (PF-03) |
| Whole PDC | DR activation: DRDC advertises service subnets; hubs and Internet edge follow | ≤ 5 min after activation | T-21 |

## 13. Scaling model (BR-03)

- **One template per tier.** Variables: site-id, ASN = 4200000000 + site-id, aggregates from the Phase 6 plan, transport addresses.
- **Hubs at capacity:**
  - Per DC: MPLS hub 290, Internet hub 510, ATM hub 2,400 tunnels (each with one eBGP and one BFD session).
  - BGP sessions per hub stay in the low thousands, and every branch sends one aggregate per VRF.
  - Route scale is **linear in sites, not hosts**.
- **Adding a branch touches only the branch.** No hub configuration changes, because hubs use dynamic neighbour ranges (`bgp listen range`) per transport. This needs confirming in PF-02.

## 14. Lab mapping (brief §9)

| Lab | Emulates | Platform | Level | Size estimate |
|---|---|---|---|---|
| LAB 1 Campus | HQ core, 1 distribution block, access; OSPF multi-area; FHRP; Layer 2 security | Packet Tracer 9.0 (Cisco syntax for VLAN/trunk/RPVST+/HSRP/EtherChannel/DHCP snooping/DAI/port security) **and** containerlab (OSPF, VRRP convergence measurement) | SIM + EMU | about 15 FRR nodes ≈ 0.3 GB |
| LAB 2 WAN | 3 hubs per DC, MPLS core, 2 ISPs, 1 branch per tier, IPsec, QoS | containerlab (FRR + Linux xfrm/IPsec + tc) | EMU | about 20 nodes ≈ 0.5 GB |
| LAB 3 Branch | Large and small branch with all zones, ATM, guest | containerlab (FRR + nftables) | EMU | about 20 nodes |
| LAB 4 DC | PDC and DRDC fabrics (2 spines + 4 leaves each), DCI | containerlab (FRR EVPN, [V] PF-01) | EMU | about 20 nodes |
| LAB 5 Security | Firewalls, IDS, AAA, logging, jump host, CDE/SWIFT boundaries | containerlab (nftables, Suricata, FreeRADIUS, tacacs, rsyslog) | EMU + DOC | heavier nodes; measure before building |
| LAB 6 Integration | HQ + large + small branch + ATM + both DCs + ISPs, end to end and DR | containerlab | EMU | about 60 nodes ≈ 1.3 GB (FRR) |

FRR nodes cost about 21 MiB ([V] V-09), so no lab is limited by host RAM. Security appliances (IDS, SIEM) will be measured before their labs are designed (TR-LAB-01).

## 15. Platform risks that are not yet proven

| ID | Feasibility test | Needed by | Fallback if it fails |
|---|---|---|---|
| PF-02 | IPsec (route-based) + VXLAN/EVPN type-5 inside it, with BFD and `bgp listen range` | Phase 8 | Per-VRF route-based tunnels in the lab (production design unchanged, documented) |
| PF-03 | Stateful firewall HA (nftables + conntrackd + keepalived) with session survival | Phase 11 | T-13 documented as "not supported on platform" (brief: "where supported") |
| PF-04 | EVPN multihoming (ESI) on FRR + Linux | Phase 10 | Active/standby bonds in the lab |
| PF-05 | VRRP (FRR) sub-second failover with tuned advertisement intervals | Phase 7 | Report measured value honestly against the ≤ 1 s target |

## 16. Traceability (TR → HLD section)

| TR group | HLD sections |
|---|---|
| TR-GEN-04 | 3 |
| TR-IP-01 to 05 | 5.2, 13 (detail in Phase 6) |
| TR-CAM-01 to 07 | 9, 12 |
| TR-WAN-01 to 10 | 7, 8, 12 |
| TR-BRN-01 to 06 | 8, 13 |
| TR-DC-01 to 08 | 6, 12 |
| TR-SEC-01 to 12 | 4, 10 |
| TR-OPS / TR-AUT | 11, 13 |
| TR-LAB-01 to 03 | 14, 15 |

## 17. Assumptions and limitations

- **[A]** Transport types per tier, the HQ metro links, and DC roles (active/warm) are design assumptions, not CIB facts.
- **[A]** QoS percentages are a starting model, to be tuned in Phase 8.
- **Not emulated:** wireless (controllers, RF), HSMs, load balancers, WAF, DDoS scrubbing, and vendor SD-WAN controllers. These are DOC with stated interfaces.
- **Emulation timing:** convergence numbers come from software forwarding in containers. They show mechanism and order of magnitude, not hardware line-rate behaviour.
