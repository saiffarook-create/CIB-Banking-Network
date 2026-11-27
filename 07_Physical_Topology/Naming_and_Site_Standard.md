# Naming and Site-Identification Standard

| Field | Value |
|---|---|
| Document ID | CIB-NET-STD-P05-001 |
| Version | 1.0 (baseline; DEC-020 approved by the project owner on 2026-11-27) |
| Date | 2026-11-27 |
| Enforced by | `14_Automation/topology/validate_topology.py` rule R01 (regular expression below) |
| Satisfies | TR-GEN-03 (naming convention defined before Phase 6, enforced by a script) |

## 1. Why the name carries the site

The site code is the key that joins every artefact:

- the device name;
- the BGP ASN of a branch (`4200000000 + site-id`);
- the address block (Phase 6);
- the configuration file path (Phase 7 onwards).

One code links them all, so they can always be cross-checked by script.

## 2. Site codes

| Site type | Format | Example | Numeric site-id | Capacity |
|---|---|---|---|---|
| Head office | `hqNN` | `hq01` | 1 | 99 |
| Data centre | `dcNN` | `dc01` (PDC), `dc02` (DRDC) | 2, 3 | 99 |
| Branch (any tier) | `b` + region (1–4) + 3-digit sequence | `b1001` | 1001 | 999 per region, 3,996 total (DEC-009 capacity: 400) |
| Off-site ATM | `a` + region (1–4) + 5-digit sequence | `a100001` | 100001 | 99,999 per region (DEC-009 capacity: 1,200) |
| External party | `x-` + organisation code | `x-ispa`, `x-ebc` | none | fixed list |

- **Regions:** four abstract regions (1–4) [A]. They exist to give Phase 6 a summarisation boundary between site and enterprise, and they deliberately name no real city.
- **Tier is not in the name.** A branch can move between tiers without renaming; the tier lives in `sites.csv`.

## 3. Device names

Format: `<site>-<role><NN>`, all lower case (valid as a DNS label and Linux hostname). External parties use `x-<org>-<role><NN>`.

| Code | Role | Code | Role |
|---|---|---|---|
| `cs` | Core switch (L3, HQ border) | `pf` | Perimeter firewall |
| `ds` | Distribution switch | `df` | DC firewall cluster node |
| `as` | Access switch | `pe` | Partner edge router |
| `sp` | DC spine | `ob` | OOB switch / console server |
| `bl` | DC border leaf | `br` | Branch router |
| `sl` | DC service leaf | `sw` | Branch access switch (stack) |
| `lf` | DC server leaf | `ar` | Off-site ATM router |
| `hm` | WAN hub, MPLS | `sv` | Server / service endpoint |
| `hi` | WAN hub, Internet (branches) | `jh` | Jump host |
| `ha` | WAN hub, off-site ATMs (DEC-022) | `ep` | Endpoint (test client) |
| `er` | Internet edge router | `r` | External network router |

Organisation codes: `mpls`, `inet`, `lte`, `ispa`, `ispb`, `ebc`, `card`, `swnet`, `svcp`.

**Validation regular expression (R01):**

```
^(?:(hq\d{2}|dc\d{2}|b[1-4]\d{3}|a[1-4]\d{5})-(cs|ds|as|sp|bl|sl|lf|hm|hi|ha|er|pf|df|pe|ob|br|sw|ar|sv|jh|ep)\d{2}
  |x-(mpls|inet|lte|ispa|ispb|ebc|card|swnet|svcp)-(r|ep)\d{2})$
```

## 4. Derived identifiers

| Identifier | Rule | Example |
|---|---|---|
| Branch / ATM ASN | `4200000000 + site-id` (RFC 6996 4-byte private) | `b1001` → AS 4200001001; `a100001` → AS 4200100001 |
| DC ASNs | spines `65010 + 100·n`; border, service, server leaves, partner edge, DC firewalls, perimeter firewalls `+1` to `+6` | `dc01`: 65110 to 65116; `dc02`: 65210 to 65216 |
| HQ ASN | 65300 (core/border only; distribution and access run OSPF) | |
| Hubs | 65000 (all hubs, iBGP) | |
| Internet edge | 64496 (documentation ASN standing in for the bank's public AS) | |

## 5. Interfaces and links

- **Interface names** are the platform's own names. In the emulation that is `ethN`, allocated deterministically in template order (`eth0` is the lab management interface). Packet Tracer port mapping is documented per lab in Phase 7.
- **Link types** (`links.csv`):
  - `fabric`, `core`, `uplink-l3`, `dist-l3`, `access-uplink`, `dc-attach`, `fw-ha`, `edge`, `server`, `oob`, `lan`, `lan-uplink`, `branch-ha`;
  - `wan-mpls`, `wan-inet`, `wan-lte`, `isp`, `partner`, `metro`, `dci`, `transit`.
- **LACP bundles** carry a `bundle` identifier `<access>-<distribution>`. Members are listed individually.
