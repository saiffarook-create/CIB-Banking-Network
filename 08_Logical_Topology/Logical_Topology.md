# Logical Topology

| Field | Value |
|---|---|
| Document ID | CIB-NET-LOG-P05-001 |
| Version | 1.0 (baseline with Phase 5; DEC-020 to DEC-022 approved 2026-11-27) |
| Date | 2026-11-27 |
| Source of truth | `adjacencies.csv` (142 routing/overlay adjacencies), generated with the physical inventory by `sot_build.py` |
| Generated views | `diagrams/LOG-wan-overlay`, `diagrams/LOG-hq-routing`, `AS_relationships.md` |
| Validation | R16 (overlay completeness), R17 (BGP ASN sanity), D01/D03 (diagram edges are real adjacencies) |

## 1. Adjacency inventory

| Type | Count | Where |
|---|---|---|
| `ebgp` | 53 | Hubs, partner edge and firewalls to border/service leaves; HQ metro; ISP, transit, partner and MPLS circuits |
| `ebgp+evpn` | 26 | DC fabric underlay + EVPN (24) and DCI type-5 (2) |
| `ibgp` | 17 | WAN hub mesh, AS 65000 (15); Internet edge pair, AS 64496 (2) |
| `ipsec+ebgp+evpn` | 16 | Branch/ATM overlay tunnels (representative sites) |
| `static-default` | 10 | Internet/LTE transport underlay ("front door") |
| `static` | 8 | Edge router ↔ perimeter firewall |
| `ospf` | 6 | HQ area 0 (5), area 1 (1) |
| `fw-ha` | 4 | Firewall state sync |
| `fhrp`, `ibgp+fhrp` | 2 | HQ distribution pair; large-branch router pair |

The hub iBGP mesh is 15 sessions across 6 hubs. At production scale, route reflectors replace the full mesh (Phase 8 LLD).

## 2. Routing domains

The autonomous systems and every BGP relationship are listed in **`AS_relationships.md`**, generated from the data, so it is always current. Summary:

| Domain | Protocol | ASNs (DEC-016 placeholders) |
|---|---|---|
| HQ campus | OSPF area 0 (core) + area 1 (block, totally stubby), one instance per VRF; FHRP at distribution | 65300 at the border |
| DC fabrics | eBGP underlay + EVPN; BFD 300 ms × 3 | dc01 65110–65116; dc02 65210–65216 |
| WAN | eBGP over IPsec, EVPN type-5; BFD | hubs 65000; branches/ATMs 4200000000 + site-id |
| Internet edge | eBGP to ISPs, iBGP pair | 64496 (public stand-in); ISPs 64497/64498 |
| Partners | eBGP (static where unsupported) | 64502–64505 |

## 3. WAN overlay (`LOG-wan-overlay`)

- **One IPsec tunnel per transport per DC.** Solid = PDC (preferred), dashed = DRDC (standby).
- **Transport → hub:**
  - MPLS → `hm01`;
  - branch Internet and LTE → `hi01`;
  - off-site ATM (both transports) → `ha01` (DEC-022).
- **VRFs over the overlay:** USER, ATM, CDE, IOT, MGMT for branches; ATM and MGMT only for off-site ATMs.

## 4. VRF presence by site type

| VRF | HQ | DC | Large | Standard | Small | ATM | On WAN |
|---|---|---|---|---|---|---|---|
| USER | ✓ | ✓ (via firewall) | ✓ | ✓ | ✓ | | ✓ |
| ATM | | ✓ (ATM host) | ✓ | ✓ | ✓ (if ATM) | ✓ | ✓ |
| CDE | | ✓ (card systems) | ✓ (terminals) | ✓ (if terminals) | | | ✓ |
| IOT | ✓ | ✓ (recorders) | ✓ | ✓ | ✓ | | ✓ |
| PROD | | ✓ | | | | | DC↔DC only |
| DMZ | | ✓ | | | | | no |
| PARTNER | | ✓ | | | | | no |
| SWIFT | | ✓ | | | | | DC↔DC only |
| MGMT | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| GUEST/INET (front door) | ✓ | | ✓ | ✓ | ✓ | (underlay) | **never** |

VLAN IDs, VNI numbers and the VRF-to-L3VNI mapping are allocated in Phase 6 (IP addressing, VLANs and VRFs).
