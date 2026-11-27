# Business Requirements

| Field | Value |
|---|---|
| Document ID | CIB-NET-BRD-P03-001 |
| Version | 1.0 (baseline) |
| Date | 2026-11-27 |
| Inputs | `01_Research/PHASE-03_Research_Findings.md` (facts), project brief, Phase 2 capacity results |
| Approval | **Approved by the project owner on 2026-11-27** (DEC-009, DEC-010, DEC-011). Changes from here on go through the decision log. |

Tags follow the research document: **[V]** verified, **[P\*]** published (read via extract), **[C]** secondary, **[A]** engineering assumption, **[D]** proposed decision.

## 1. The organisation being designed for

The design target is a **fictional "Reference Bank"** whose *business scale* follows CIB's public figures. Its network is entirely an engineering construct.

- No statement in this repository describes CIB's real network, providers, sites or policies (brief §5).
- Site names, carriers, addresses and ASNs are invented. Where "public" addressing is needed, it comes from documentation ranges: RFC 5737 addresses, RFC 5398 ASNs, and RFC 6996 private ASNs internally.

## 2. Scale model (approved: DEC-009)

| Parameter | Public figure | Design baseline | Design capacity (no redesign) | Basis |
|---|---|---|---|---|
| Branches (including units) | 204 + 10 units, or 214 (sources conflict) | **210** | **400** | [P\*] figure; about 2x headroom [D] |
| Large branches | not public | 20 | 40 | [A] about 10 % |
| Standard branches | not public | 130 | 250 | [A] about 60 % |
| Small branches and units | 10 units public | 60 | 110 | [A] about 30 % |
| ATMs | 1,434 | **1,450** | **3,000** | [P\*] figure; about 2x headroom [D] |
| ATMs at branches / off-site | not public | 870 / 580 | 1,800 / 1,200 | [A] 60 / 40 split |
| Customers | 2.5 million | n/a (application concern) | n/a | [P\*] |
| Digital banking users | more than 2.0 million | sizes the Internet edge and DMZ | n/a | [P\*] |
| Head office | not public | 1 campus, 2 buildings, about 3,000 endpoints | 5,000 endpoints | [A] |
| Data centres | not public | 2: primary (PDC) and disaster recovery (DRDC) | 2 + cloud/colo extension | brief §5 |

**Why headroom matters.** The scale model sizes the IP plan, summarisation boundaries and hub capacity (Phase 6). Designing to *capacity*, not *baseline*, means the address plan never needs renumbering as the bank grows.

### Site archetypes [A]

| Archetype | Staff | ATMs | Services on site | WAN |
|---|---|---|---|---|
| Large branch | 40–80 | 2–4 | Teller, retail, corporate banking desk, wealth, IP voice, CCTV, corporate and guest Wi-Fi, printers | Dual transport, dual routers |
| Standard branch | 15–30 | 1–3 | Teller, retail, IP voice, CCTV, corporate and guest Wi-Fi, printers | Dual transport, single router (dual router optional) |
| Small branch / unit | 4–10 | 0–1 | Teller, retail, CCTV, corporate Wi-Fi | Dual transport (one may be cellular), single router |
| Off-site ATM | n/a | 1 | ATM only | Two independent transports, one of them cellular |

## 3. Business requirements

Priority uses MoSCoW: **M** must, **S** should, **C** could.

### 3.1 Scope, sites and scale

| ID | Requirement | Driver | Pri | Acceptance criterion |
|---|---|---|---|---|
| BR-01 | The architecture is a reference design inspired by CIB; it contains no CIB confidential information and separates facts, assumptions and decisions | brief §5 | M | Every design document carries the tag legend; examiner review finds no untagged claim about CIB |
| BR-02 | The network serves a head office, a primary data centre, a disaster-recovery data centre, three branch tiers, off-site ATMs, a NOC and a SOC | brief §5 | M | All site types appear in the HLD with a defined role and connectivity |
| BR-03 | The design supports 400 branches and 3,000 ATMs without redesign or renumbering; labs use one representative site per tier | DEC-009 [D]; brief §5 | M | Address plan and WAN hub sizing hold at capacity; config generation produces any branch from its template |

### 3.2 Banking services and channels

| ID | Requirement | Driver | Pri | Acceptance criterion |
|---|---|---|---|---|
| BR-04 | Branches deliver teller and retail banking services to data-centre-hosted applications | brief §5 | M | Teller-to-DC application flow works end to end in LAB 6 |
| BR-05 | Corporate banking users (head office and large branches) reach corporate banking platforms with separation from retail staff traffic | brief §5 | S | Corporate and retail staff sit in separate segments with an explicit policy between them |
| BR-06 | Internet banking and mobile banking are delivered from the data centres through a resilient Internet edge and DMZ | [P\*] digital channels carry EGP 5.3 trillion; brief §5 | M | Internet-facing service survives the loss of one ISP and one edge device |
| BR-07 | ATMs (branch and off-site) reach only the ATM switching and authorisation services they need | brief §5, §12 test 5 | M | ATM isolation test passes: ATM segment reaches the ATM host and nothing else |
| BR-08 | The bank connects to national payment infrastructure (instant payments, ACH, domestic card scheme, shared ATM network) operated by a third party | [C] EBC rails | M | Dedicated partner zone per external rail, firewalled, documented |
| BR-09 | The bank connects to SWIFT through a SWIFT secure zone | brief §5; CSCF v2026 | M | Secure zone exists with the controls in BR-13 |
| BR-10 | Card issuing and POS acquiring are in scope as a card data environment (CDE) | brief §5 ("POS where in scope"); DEC-010 [D] | S | CDE boundary defined and segmentation tested |

### 3.3 Security and compliance

| ID | Requirement | Driver | Pri | Acceptance criterion |
|---|---|---|---|---|
| BR-11 | Security design aligns to EG-FinCSF v2.0 (primary local framework) and uses NIST CSF 2.0 as the organising taxonomy | [V] S-025; [P\*] S-033 | M | Security architecture maps each control area to EG-FinCSF topic and CSF 2.0 category |
| BR-12 | The CDE is isolated per PCI DSS v4.0.1; isolation is proven by segmentation testing | [P\*] S-034 | M (if BR-10) | Segmentation test from every non-CDE zone fails to reach the CDE except approved flows |
| BR-13 | The SWIFT environment is isolated in a secure zone with a jump-server entry point, no Internet access, MFA, and back-office data-flow protection, per CSCF v2026 | [P\*] S-035, [C] S-036 | M | Secure-zone tests: no Internet path, access only via jump server, admin and user paths separated |
| BR-14 | Branch populations are separated into zones (teller, staff, ATM, POS, guest, voice, CCTV/IoT, printers, management) with explicit rules between them; guest traffic is Internet-only | brief §7D | M | Inter-zone matrix exists and unauthorised inter-VLAN tests fail as designed |
| BR-15 | Network administration uses dedicated privileged paths: AAA, MFA, jump hosts, encrypted protocols, no administration from user zones | EG-FinCSF guideline *Remote Access Security* [V]; brief §7E | M | Unauthorised management access test fails from every non-management zone |
| BR-16 | The design applies Zero Trust principles: identity-based access, least privilege, no implicit trust between zones | EG-FinCSF guideline *Zero-Trust Principles* [V] | S | Each permitted flow names a source identity or zone, a destination and a business reason |
| BR-17 | Personal and customer data is protected in transit over any untrusted network, under CBE rules | [C] PDPL Art. 3 carve-out to CBE; [V] CBE framework | M | All WAN and Internet transport carrying bank traffic is encrypted |
| BR-18 | External parties (payment rails, SWIFT, card networks, service providers, vendor remote support) terminate in dedicated, firewalled partner zones | brief §5; EG-FinCSF *Remote Access Security* [V] | M | No third-party connection lands in an internal zone |

### 3.4 Operations, detection and response

| ID | Requirement | Driver | Pri | Acceptance criterion |
|---|---|---|---|---|
| BR-19 | A SOC receives security logs from all network and security devices; a NOC monitors health and performance | brief §5, §7E | M | Every device class sends logs to the SIEM and is monitored; verified in LAB 5/6 |
| BR-20 | The bank can supply incident evidence (logs, timelines, captures) to its regulator's CERT (EG-FinCIRT) | [V] S-025, S-027 | S | Time-synchronised logs and a capture procedure exist and are tested |
| BR-21 | Every network change is version-controlled, backed up, validated before deployment, and reversible | brief §8, §13 | M | Automated backup and validation run in Phase 13; Git history per device |

### 3.5 Resilience and recovery

| ID | Requirement | Driver | Pri | Acceptance criterion |
|---|---|---|---|---|
| BR-22 | Tier-1 services (digital channels, ATM authorisation, payments, SWIFT) have no network single point of failure | DEC-011 [D] | M | Failure tests for each redundant element keep Tier-1 flows working |
| BR-23 | Loss of the primary data centre is recovered at the DR data centre within the targets in section 4 | DEC-011 [D] | M | LAB 6 DR failover test meets the network targets |
| BR-24 | Branch service continues after the loss of any single WAN transport or Internet provider | brief §12 tests 9, 10 | M | WAN-link and ISP failure tests pass within target |

### 3.6 Constraints

| ID | Requirement | Driver | Pri | Acceptance criterion |
|---|---|---|---|---|
| BR-25 | The lab costs nothing and uses only legitimately licensed free software and images | brief §2, §3D | M | Compatibility and licensing matrix stays all-free; no unlicensed image in use |
| BR-26 | Every claim of function is backed by execution evidence, or labelled as documented-only | brief §12 | M | Every test row has evidence or an explicit DOCUMENTED label |

## 4. Service-level targets (approved: DEC-011; assumptions)

CIB's real targets are not public. These are **engineering assumptions** chosen to be realistic for a systemically important bank. They become testable numbers in Phase 14. **Approved by the owner on 2026-11-27.**

| Target | Value [A] | Applies to | How it is measured in the lab |
|---|---|---|---|
| Network availability, Tier-1 paths | 99.99 % per year (about 53 min) | DC core, Internet edge, WAN hubs | Design review (no SPOF) plus failure tests; cannot be measured statistically in a lab |
| Network availability, branch | 99.95 % (Large/Standard), 99.9 % (Small) | Branch WAN | Design review plus WAN failure tests |
| Convergence: link or node failure inside campus or DC | ≤ 1 s | Campus, DC fabric | Lost probes at 10 ms intervals during a failure |
| Convergence: branch WAN transport failure | ≤ 5 s | Branch WAN | Lost probes during transport failure |
| Convergence: ISP failure, outbound | ≤ 5 s | Internet edge | Lost probes during ISP failure |
| Convergence: ISP failure, inbound | ≤ 3 min | Internet edge | Internet BGP convergence is outside the bank's control; documented, not emulated at Internet scale |
| DC site failure: network re-routing after DR activation | ≤ 5 min | DCI, WAN, Internet edge | LAB 6 DR test |
| Application RTO / RPO, Tier-1 | 2 h / 15 min | Bank BCP (not network) | Documented: the network provides the replication path and capacity |

## 5. Out of scope

- CIB's real topology, vendors, providers, addressing and policies (brief §5).
- Application and storage design (core banking, database replication mechanics), except the network paths they need.
- Physical cabling plant and facilities.
- IPv6 implementation. The IPv4 plan leaves a structured place for it (Could, revisited in Phase 6).
- Internet-scale DDoS mitigation. An upstream scrubbing service is assumed and documented only.
