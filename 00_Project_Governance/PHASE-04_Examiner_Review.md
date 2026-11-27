# PHASE 4: Independent Examiner Review (High-Level Architecture)

| Field | Value |
|---|---|
| Document ID | CIB-NET-REV-P04-001 |
| Date | 2026-11-27 |
| Scope | `03_High_Level_Design/HLD.md`, `HLD_Overview.drawio/.png`, DEC-012 to DEC-019, feasibility tests PF-00, PF-01, PF-01b (`15_Testing/phase4/`, `13_Containerlab/pf01-evpn/`, evidence in `18_.../Phase04/`, captures in `16_Wireshark_Captures/PF-01_*`) |
| **Verdict** | **Approved with conditions** (section 4). The Phase 5 condition was met on 2026-11-27: DEC-012 to DEC-019 approved by the owner. The PF-02 to PF-05 and P4-04 conditions remain at their phases. |

## 1. Checklist from the brief (§15)

| Examiner challenge | Finding | Result |
|---|---|---|
| Incorrect routing architecture | One protocol per domain; eBGP with explicit policy on every boundary; per-branch ASN avoids `allowas-in`; EVPN route targets set explicitly (auto-RTs differ per leaf AS) | Pass |
| Unnecessary Layer 2 extension | VLANs confined to one access switch; routed DCI; no Layer 2 stretch between DCs; L2VNIs only inside one DC | Pass |
| Single points of failure | Dual transports, dual hubs per DC, dual DCs, dual ISPs, dual edge routers. **But each DC has one hub per transport** (see P4-06). | Pass with observation |
| Incorrect subnetting | Not in scope (Phase 6). Placeholder ASNs use correct ranges (RFC 6996, RFC 5398). | n/a |
| Unjustified redistribution | None. One-way origination at the HQ border only. | Pass |
| Security-zone overlap | VRF model separates restricted zones; zones within USER rely on firewall policy (Phase 11 matrix) | Pass |
| Missing routing policies | Required on every eBGP session (RFC 8212 behaviour proven in Phase 2 and PF-01) | Pass |
| Incomplete failure recovery | Failure table in HLD §12 covers every element. DR activation has a split-brain risk (P4-04). | Pass with condition |
| Incompatible network images | FRR 10.7.1 only for EMU; Packet Tracer for SIM; no unlicensed image | Pass |
| Unsupported simulation features | EVPN-VXLAN **proven** (PF-01). IPsec + EVPN WAN, firewall HA, EVPN multihoming and VRRP timing **not yet proven**; each has a named test and fallback (HLD §15). | Pass with conditions |
| Inaccurate CLI commands | PF-01 configs loaded and ran on the stated platform; all checks passed | Pass |
| Missing testing evidence | PF-00 (2 runs), PF-01 (13/13), PF-01b (4/4), pcaps kept | Pass |

## 2. Evidence reviewed

| Test | Result | What it proves |
|---|---|---|
| PF-00 preflight | Run 1: 9/10 (**harness error**: `vtysh` has no `--version`). Run 2: **10/10** after fixing the check (both kept). | The WSL kernel supports VRF, VXLAN and bridges; the FRR image has full iproute2 and is FRR 10.7.1 |
| PF-01 EVPN-VXLAN | **13/13 PASS** | eBGP underlay with 2-path ECMP; type-3 IMET, type-2 MAC/IP, type-5 prefix routes; L2VNI bridging; symmetric IRB (l1 has no VNI 10020 yet routes to it); VNI 10010 and 50001 visible on the wire; clean link failure with 0 probe loss at 0.2 s resolution |
| PF-01b silent failure | **4/4 PASS** | Gray failure costs **9.2 s** with BGP timers (fails the ≤ 1 s target) and **0.8 s** with BFD 300 ms × 3 (meets it) |

## 3. Findings

| ID | Sev. | Finding | Disposition |
|---|---|---|---|
| P4-01 | Obs | PF-01's clean-failure result (0 loss) only shows carrier-loss handling. Without PF-01b it would have overstated resilience. The Wireshark decode (`PF-01_capture_decode.txt`) confirms that the failed link (s1:eth1) carried the live request direction (all l1→l2 traffic used s1; all replies used s2), so the 0-loss result is genuine. | PF-01b added; BFD made mandatory (DEC-014, AP-6). Closed. |
| P4-10 | Minor | The PF-01 captures show ARP broadcasts carried across the fabric in VNI 10010: ARP suppression was not configured. At DC scale, flooding wastes fabric capacity and leaks host discovery between leaves. | ARP/ND suppression made a design requirement (HLD §6); kernel support proven (PF-00). Verify in LAB 4. |
| P4-02 | **Major** | The WAN overlay (route-based IPsec + VXLAN + EVPN type-5, BFD, `bgp listen range`) is **not yet proven** on this platform. DEC-013 depends on it. | **Condition:** PF-02 before the Phase 8 WAN design is finalised. Fallback recorded: per-VRF tunnels in the lab; production design unchanged and labelled DOC where not emulated. |
| P4-03 | Minor | EVPN on branch routers is less common in banks than DMVPN or vendor SD-WAN; engineers reading the design may expect those. | HLD §7.2 states SD-WAN *concepts* honestly. The Phase 8 LLD adds an equivalence note (EVPN type-5 overlay ↔ SD-WAN VPN segmentation ↔ DMVPN per-VRF), DOC level. |
| P4-04 | **Major** | Same-IP DR activation can create split brain: both DCs advertising the same service subnets. | **Condition for Phase 10:** activation procedure requires PDC withdrawal (or proven PDC loss) and an automated pre-check; T-21 must include a "PDC still alive" negative test. |
| P4-05 | Obs | Campus ≤ 1 s failover depends on FHRP timers, which are not yet measured. | PF-05 in Phase 7; report the measured value against the target, never relax it silently. |
| P4-06 | Minor | One hub router per transport per DC: the loss of one hub is covered by the other transport or the other DC, but that changes the path (MPLS → Internet, or PDC → DRDC). | Accepted for the reference design (4 hubs = 3 alternates). Production note in the LLD: hub pairs per transport for large estates. |
| P4-07 | Obs | Stateful firewalls need symmetric flows; ECMP across hubs and DCs could make flows asymmetric. | The design keeps symmetry by preferring PDC in both directions. LAB 6 includes T-17 (asymmetric traffic investigation) to prove it. |
| P4-08 | Obs | Overlay overhead (IPsec + VXLAN, about 110 bytes) will fragment traffic unless the tunnel MTU and TCP MSS are set. | Phase 8 requirement. |
| P4-09 | Obs | The brief names HSRP. The design keeps HSRP in Cisco syntax (Packet Tracer, SIM) and uses VRRP in emulation (FRR has no HSRP). | Recorded in DEC-012 and the lab mapping. Closed. |

## 4. Gate decision

Phase 4 is **approved with conditions**:

1. ~~**Before Phase 5:** owner approves, amends or rejects DEC-012 to DEC-019.~~ **Met 2026-11-27**: all eight approved as proposed.
2. **Before Phase 8 design is final:** PF-02 (IPsec + EVPN WAN overlay).
3. **Phase 10:** split-brain-safe DR activation (P4-04) and PF-04 (EVPN multihoming).
4. **Phase 7 / 11:** PF-05 (FHRP timing) and PF-03 (firewall HA).
