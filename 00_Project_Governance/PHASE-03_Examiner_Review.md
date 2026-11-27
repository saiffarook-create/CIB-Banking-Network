# PHASE 3: Independent Examiner Review (Research and Business Requirements)

| Field | Value |
|---|---|
| Document ID | CIB-NET-REV-P03-001 |
| Date | 2026-11-27 |
| Scope | `01_Research/PHASE-03_Research_Findings.md`, `01_Research/Source_Register.md` (S-025 to S-042), `02_Business_Requirements/*`, DEC-009 to DEC-011, `14_Automation/requirements/*` |
| **Verdict** | **Approved with conditions** (section 4). The Phase 4 condition was met on 2026-11-27: DEC-009, DEC-010 and DEC-011 approved by the owner. The Phase 11 conditions remain. |

## 1. What was checked, and how

| Check | Method | Result |
|---|---|---|
| Facts about CIB are public, tagged and not over-stated | Read every row of research §1 against its source entry | **Pass.** No network, site, vendor or provider claim about CIB. Figures read via extract are tagged [P\*], not [V]. |
| No private information invented | Searched the requirement documents for vendor, carrier, site or address claims attributed to CIB | **Pass.** All such items are fictional or documentation ranges (RFC 5737/5398/6996). |
| Requirements are testable | Every BR has an acceptance criterion; every TR names a test or REVIEW | **Pass** |
| Traceability is complete | `build_rtm.py` (automated) | **First run FAIL**: 4 BRs (BR-02, BR-09, BR-10, BR-11) had no TR, plus a checker bug on `n/a`. Fixed; **second run PASS**: 26/26 BRs covered, 67 TRs, 96 links (`18_.../Phase03/RTM_check_first-run.txt`, `RTM_check_after-fix.txt`) |
| Standards are current | Versions checked against publisher pages | **Pass**: CSF 2.0 (2024-02-26), PCI DSS v4.0.1 (2024-06-11), CSCF v2026 attested now / v2027 tracked, EG-FinCSF v2.0 |
| Copyright and publisher terms respected | EG-FinCSF permissions decoded (`/P=0xFFFFF0C0`: view only) | **Pass.** No text extracted. The extractor now refuses restricted PDFs (tested). No standard's text is in the repository. |

## 2. Findings

| ID | Sev. | Finding | Disposition |
|---|---|---|---|
| P3-01 | Major | CIB's primary documents (FY25 release, AR25) could not be opened: Imperva CAPTCHA. All CIB figures are [P\*]. | Accepted for Phase 3: the figures only size the model, which carries about 2x headroom. **Owner option:** save both PDFs from your own browser; I re-read them and upgrade the tags. Open, non-blocking. |
| P3-02 | Major | EG-FinCSF v2.0 is obtained (S-026) but **view-only**, so no control-level mapping exists yet. Requirements cite the framework and its guideline topics only. | TR-GEN-05 requires the mapping, done by reading the PDF in a viewer and citing control IDs only. **Condition: complete before Phase 11.** |
| P3-03 | Minor | Branch count conflict: 204 + 10 units (FY25 release) vs 214 (AR25). | No design impact (baseline 210, capacity 400). Recorded. Closed. |
| P3-04 | Obs | CSCF version timing: v2026 is the attested version for the current cycle; v2027 (published July 2026) applies from the 2027 cycle and brings the Secrets and Keys Vault into scope. | Design to v2026; review the v2027 delta in Phase 11 (DEC-010). |
| P3-05 | Obs | The PDPL Article 3 carve-out is a legal interpretation, taken from secondaries. | BR-17 is phrased as an engineering control (encrypt in transit, follow CBE rules), not a legal conclusion. Closed. |
| P3-06 | **Major** | All availability, convergence and RTO/RPO targets are assumptions. | DEC-011 **approved by the owner 2026-11-27**; the targets are now the Phase 14 pass/fail thresholds. Closed. |
| P3-07 | Minor | PCI DSS and CSCF clause numbers in the TR document are [K] (engineer's knowledge); neither text was read in this phase (licence gate, HTTP 403). | Re-check every cited clause against the standard texts before Phase 11. |
| P3-08 | Obs | P1-06 (GNS3 telemetry): `gns3_server.ini` has `report_errors = True`, so crash reports are sent. Ubuntu Insights consent in CIB-Automation is still on. | Owner privacy decisions; no engineering impact. Carried in the progress report. |
| P3-09 | Obs | HCL-013: a user-level venv (`~/venvs/cib-tools`, pypdf 6.21.4, cryptography 50.0.2) was added to CIB-Automation. No root; Ansible venv untouched. | Recorded in the change history. Closed. |

## 3. Challenges raised for Phase 4 (from the requirements, not yet decisions)

These are places where the brief's wording and the free platform meet. They must be argued in the HLD, not discovered in Phase 7.

1. **HSRP and Rapid-PVST+ exist only at SIM level** (Packet Tracer) unless licensed Cisco images become available (EX-03, CML deferred). The routed-access option (TR-CAM-02) reduces the dependency on Layer 2 features and should be evaluated seriously, not just for the lab.
2. **SD-WAN cannot be emulated as a vendor product** at zero cost. TR-WAN-08 commits to demonstrating the *concepts* (overlay, policy, path selection) honestly with open components, not to claim an SD-WAN.
3. **Firewall failover (T-13) depends on a free firewall that supports state synchronisation.** The platform must be proven in a smoke test before LAB 5 depends on it.
4. **EVPN-VXLAN on FRR with Linux VXLAN** (TR-DC-04) must be smoke-tested before the DC design commits to it (brief §7C: "do not implement complex data center features without confirming platform and image compatibility").
5. **Guest Wi-Fi breakout and MPLS encryption** are open choices (TR-BRN-03, TR-WAN-02) with real cost and security trade-offs.

## 4. Gate decision

Phase 3 is **approved with conditions**:

1. ~~**Before Phase 4:** the owner approves, amends or rejects DEC-009, DEC-010 and DEC-011.~~ **Met 2026-11-27**: all three approved as proposed.
2. **Before Phase 11:** EG-FinCSF control mapping (P3-02) and re-check of [K] clause references (P3-07).
3. Open, non-blocking: P3-01 (CIB PDFs via owner's browser), DEC-008 (before Phase 7).
