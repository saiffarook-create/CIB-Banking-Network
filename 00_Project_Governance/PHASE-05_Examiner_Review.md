# PHASE 5: Independent Examiner Review (Physical and Logical Topology)

| Field | Value |
|---|---|
| Document ID | CIB-NET-REV-P05-001 |
| Date | 2026-11-27 |
| Scope | `07_Physical_Topology/` (standard, document, inventory CSVs, 7 diagrams), `08_Logical_Topology/` (document, `adjacencies.csv`, `AS_relationships.md`, 2 diagrams), `14_Automation/topology/` (generator, validator, drawer, mutation tests), DEC-020 to DEC-022, HLD erratum |
| **Verdict** | **Approved with conditions** (section 4). The Phase 6 condition was met on 2026-11-27: DEC-020 to DEC-022 approved; HLD updated to v1.1 for DEC-022. |

## 1. Evidence

| Check | Result | Evidence |
|---|---|---|
| Topology rules R01–R18, diagram rules D01–D03 | **21/21 PASS** (run 1 and run 2) | `18_.../Phase05/TOPO_validate_run1.txt`, `run2.txt` |
| Validator mutation tests | Run 1: harness bug (test code). Run 2: **10/11**, mutation M01 exposed a **validator crash**. Run 3 after the fix: **11/11** | `TOPO_validator_mutation_tests_run2_M01-crash.txt`, `..._run3.txt` |
| Diagram consistency | 9 generated diagrams; every drawn device is in the inventory; every physical cable is drawn exactly once; every logical edge is a real adjacency | D01–D03 |
| Visual review | DC, HQ, branch and both logical views inspected after export; 5 readability defects found and fixed (P5-04) | PNGs in `07_.../diagrams`, `08_.../diagrams` |

## 2. Checklist from the brief (§15)

| Challenge | Finding |
|---|---|
| Single points of failure | Rules R05–R14 prove dual-homing and diversity across the whole inventory. **Exception noted:** one partner edge router per DC (P5-09). |
| Unnecessary Layer 2 extension | R15: no access-to-access or branch switch-to-switch links; L2 stays inside an access switch, stack or VNI. Pass. |
| Incorrect routing architecture | R17: every BGP adjacency has ASNs; eBGP joins different and iBGP equal ASNs. Found and fixed: firewalls had eBGP adjacencies but no ASN (P5-03). |
| Incompatible images | Every device has a stated lab platform (FRR 10.7.1, Packet Tracer 9.0, Linux host) and validation level. Pass. |
| Missing testing evidence | All results above are saved, failing runs included. Pass. |

## 3. Findings

| ID | Sev. | Finding | Disposition |
|---|---|---|---|
| P5-01 | **Major** (closed) | **HLD v1.0 hub sizing was wrong.** Computed from DEC-009, one Internet hub per DC would carry 2,910 tunnels, not "about 400 + 1,200". Small branches and off-site ATMs have two Internet-type transports each. | DEC-022 **approved**; HLD corrected to v1.1 (6 hubs: 290 / 510 / 2,400 tunnels per DC). Closed. |
| P5-02 | Minor | The validator **crashed** (KeyError in R15) on a link that referenced a renamed device, instead of reporting it. On real data, one typo would have hidden every other result. | Fixed: dangling references are reported by R03 and set aside; the harness now detects crashes. Re-proved by M01. Closed. |
| P5-03 | Minor | Firewalls (`pf`, `df`) had eBGP adjacencies but no ASN. | ASNs added (65115/65116, 65215/65216); R17 guards against recurrence. Closed. |
| P5-04 | Obs | Generated diagrams were correct but initially hard to read: lines through boxes in the DC, crossed branch circuits, hidden parallel tunnels, an unreadable AS graph. **A validator cannot judge readability.** | Layout engine improved (functional DC columns, neighbour-ordered remotes, U-routed same-row links, bowed parallel links); the AS view became a generated table. Visual review stays a manual step after every regeneration. |
| P5-05 | Obs | OOB (R10) is checked in the design data. In the labs, the containerlab management network (`eth0`) stands in for OOB. | Documented (DOC level for `ob01`). |
| P5-06 | Minor | The hub iBGP full mesh is 15 sessions with 6 hubs. | Route reflectors in the Phase 8 LLD. |
| P5-07 | Obs | HQ shows one distribution block; the campus scales by repeating blocks (one OSPF area each). | Documented; Phase 6 must reserve address space per block. |
| P5-08 | Obs | Link speeds, circuit bandwidths and hardware classes are assumptions [A]. | Tagged throughout. |
| P5-09 | Minor | One partner edge router per DC: a router fault in PDC moves partner traffic to DRDC, if the partner supports dual-site connectivity. | Accepted for the reference design; partner HA options reviewed in Phase 11. |
| P5-10 | Obs | The large-branch switch is a 2-member stack modelled as one node; stack-split behaviour is not emulated. | DOC limitation, recorded. |

## 4. Gate decision

Phase 5 is **approved with conditions**:

1. ~~**Before Phase 6:** owner approves, amends or rejects DEC-020, DEC-021 and DEC-022.~~ **Met 2026-11-27**: all three approved; DEC-022 applied to the HLD (v1.1).
2. After every regeneration of the topology, export and **visually review** the diagrams (P5-04).
3. Carried forward: PF-02 to PF-05 and P4-04 at their phases; DEC-008 before Phase 7.
