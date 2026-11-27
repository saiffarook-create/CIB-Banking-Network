# PHASE 3: Research Findings

| Field | Value |
|---|---|
| Document ID | CIB-NET-RES-P03-001 |
| Date | 2026-11-27 |
| Purpose | Establish the verified public facts, regulatory context and standards baseline that the business and technical requirements (`02_Business_Requirements/`) are derived from |
| Sources | `Source_Register.md`, S-025 to S-042 |

## 0. How to read this document

Every statement carries one tag, so the reader can always tell a fact from a choice.

| Tag | Meaning |
|---|---|
| **[V]** | **Verified**: read directly from the primary source during this phase |
| **[P\*]** | **Published, read via extract**: the primary source exists and is official, but it refused automated or browser access (CAPTCHA or HTTP 403). The figure comes from a search-engine extract of that document. Treat it as reliable but not yet re-read. |
| **[C]** | **Secondary**: reputable secondary source; never relied on alone for a design driver |
| **[K]** | **Engineer's knowledge** of a standard, not re-read in this phase; to be checked against the text before the phase that implements it |
| **[A]** | **Engineering assumption** made for this reference architecture |
| **[U]** | **Unverified**; recorded so nobody mistakes it for a fact |

**Access limitations in this phase.** These are recorded so the gaps are visible:

- `cibeg.com` sits behind an Imperva CAPTCHA. I do not complete CAPTCHAs, so CIB's PDFs were not opened.
- `cbe.org.eg` serves its pages to a browser, but it refused the EG-FinCSF v2.0 PDF to an automated download. The owner saved it from the browser; it is view-only (see 2.2).
- `swift.com` returned 403 for the CSCF PDF.
- PCI SSC documents require a licence acceptance.

None of these limitations changes a design driver, as section 5 explains.

## 1. CIB: public profile (scale parameters only)

The brief forbids inventing private information. This section therefore records only **public, business-level** facts. They are used to size the fictional reference bank, never to describe CIB's real network.

| # | Fact | Tag | Source |
|---|---|---|---|
| 1.1 | Legal name: Commercial International Bank (Egypt) S.A.E. | [P\*] | S-029 |
| 1.2 | CIB celebrated 50 years in 2025, which places its founding in 1975 | [P\*] (inferred from "50 years of CIB in 2025") | S-031 |
| 1.3 | Branch network at end-2025: **204 branches and 10 units** (FY25 earnings release). The 2025 annual report extract says **214 branches**. **The two sources conflict.** Q3 2025: 203 branches, 11 units. | [P\*], conflicting | S-029, S-030 |
| 1.4 | ATMs at end-2025: **1,434** (both sources agree) | [P\*] | S-029, S-030 |
| 1.5 | Customers at end-2025: **2.5 million**, after more than 393 thousand new-to-bank customers in 2025 | [P\*] | S-029 |
| 1.6 | Online banking digital platforms: **more than 2.0 million users** at end-2025 (+19 % year on year); transaction value across all digital channels **EGP 5.3 trillion** (+60 %) | [P\*] | S-029 |
| 1.7 | Channels named publicly: Internet Banking (launched for retail customers), Mobile Banking App, Business Banking Mobile App, CIB Smart Wallet (agent stores, bill payments, donations) | [P\*] | S-030, S-031 |
| 1.8 | CIB GDRs are listed in London (RNS issuer "Commercial International Bank (Egypt) SAE GDR (Reg S)", code CBKD); CIB also files disclosures with the Egyptian Exchange | [C] | S-032 |
| 1.9 | Employee count, data-centre locations, network vendors, carriers, IP addressing, routing protocols, security architecture | **Not public. Not researched, and not to be inferred.** | brief §5 |

**Rejected:** Investegate's on-page "AI summary" of the FY25 release (net income, deposits). It is model-generated text, not CIB's announcement, so it is excluded (see Source Register).

## 2. Egyptian regulatory and market context

| # | Finding | Tag | Source |
|---|---|---|---|
| 2.1 | The CBE "issued and circulated" Egypt's first **Financial Cybersecurity Framework**. The first edition was circulated to the sector, not published. | [V] | S-025 |
| 2.2 | The CBE has **launched the second edition, EG-FinCSF v2.0**. It has **388 cybersecurity controls**, is derived from **more than 38 international standards**, and uses a **three-phase, risk-based dynamic assessment methodology**. It is **publicly downloadable** (2026 PDF, 262 pages). The publisher's PDF permissions allow **viewing only**: copying, text extraction and printing are disabled. | [V] (page); PDF **obtained, not text-read** (view-only, respected) | S-025, S-026 |
| 2.3 | The CBE has published implementation guidelines alongside v2.0 on: Cyber Resilience, Exposure Risk Management, Container Security, Cloud Security, **Remote Access Security**, **Zero-Trust Principles**, AI/ML Security, Cybersecurity GRC | [V] | S-025 |
| 2.4 | The CBE established the **first sectoral computer emergency response centre** for the financial sector, **EG-FinCIRT**. It is a FIRST and OIC-CERT member, has CBE contact details and has an incident-reporting channel. Its mission: improve the sector's cybersecurity posture, coordinate information sharing, mitigate cyber risk. | [V] (CBE page) / [C] (EG-FinCIRT page hosted on azurewebsites.net, linked to egfincirt.org.eg) | S-025, S-027 |
| 2.5 | Personal Data Protection Law No. 151 of 2020, Article 3: the law does not apply to personal data held by the CBE and **entities under its control and supervision** (exceptions: money-transfer and exchange companies, which must observe CBE data rules). Banks' data obligations therefore flow through **CBE regulation**. Executive regulations: MCIT Decree 816 of 2025. | [C] (legal secondaries; the official Arabic text prevails) | S-038 |
| 2.6 | The **Egyptian Banks Company (EBC)**, affiliated with the CBE, operates national payment infrastructure: ACH, the Instant Payment Network and the InstaPay app, the **Meeza** domestic card scheme, and the shared ATM network "123" | [C] | S-039 |
| 2.7 | InstaPay (system-wide, not CIB): more than 16 million users and more than 1.1 billion transactions worth EGP 2.4 trillion as of June 2025 | [C] (CBE official quoted by press) | S-040 |
| 2.8 | A CBE internet-banking rule requiring two authentication factors for high-risk transactions | [U] (single low-grade source) | S-041 |

## 3. International standards baseline (versions current on 2026-11-27)

| Standard | Current version | Status | Tag | Source |
|---|---|---|---|---|
| NIST Cybersecurity Framework | **CSF 2.0** (NIST CSWP 29, **2024-02-26**). Six functions: **Govern, Identify, Protect, Detect, Respond, Recover**; Govern is new in 2.0. | Current | [P\*] | S-033 |
| PCI DSS | **v4.0.1**, published **2024-06-11** (limited revision). v4.0 retired 2024-12-31. | Current | [P\*] / [C] | S-034 |
| SWIFT Customer Security Controls Framework | **CSCF v2026**, published July 2025, is the version for the **attestation window open since 2026-07-01**. Secondaries report 32 controls (**26 mandatory, 6 advisory**); control **2.4 Back Office Data Flow Security** is now mandatory. The client connector comes into scope, so some Type B users become A4. **CSCF v2027** (published July 2026, applies from the 2027 cycle) adds no mandatory controls but brings the Secrets and Keys Vault into scope. | v2026 current; v2027 tracked | [P\*] (SWIFT PDF title/extract) / [C] | S-035, S-036 |
| SWIFT secure-zone design | Jump server as the secure-zone entry point, no Internet access, separate jump servers (or approved, recorded temporary access) for administrators, with MFA. General-purpose operator PCs stay outside the secure zone. | v2026 wording via extract | [P\*] | S-035 |
| Cisco Validated Designs | Design Zone Campus and Branch; Campus LAN and WLAN Design Guide (2020); Cisco Unified Branch Design Guide (small/medium/large branch archetypes); High-Availability Campus Routed Access CVD | Located; **read in depth in Phase 4/7** | [V] (existence) | S-037 |

## 4. What this means for the design (drivers carried into the requirements)

1. **The local framework is EG-FinCSF v2.0, and it is public.** It is the primary compliance driver. Two of its published guideline topics, *Remote Access Security* and *Zero-Trust Principles*, map directly onto network design: privileged access paths, identity-based segmentation, no implicit trust between zones. Control-level mapping waits for the PDF (finding P3-02).
2. **NIST CSF 2.0 is the organising taxonomy.** It is used to group requirements (GV/ID/PR/DE/RS/RC) because it is public, current and stable. It does **not** replace EG-FinCSF.
3. **Two restricted environments**, each with its own isolation case:
   - the **card data environment** (PCI DSS v4.0.1), for card issuing and POS acquiring, if in scope;
   - the **SWIFT secure zone** (CSCF v2026).
   Both require segmentation that is *demonstrated by test*, not asserted.
4. **The national payment rails** (EBC: IPN/InstaPay, ACH, Meeza, 123) and SWIFT are **external third-party connections**. Each needs a dedicated, firewalled partner zone in the data centres.
5. **Scale:** about 200 branches, about 1,400 ATMs, 2.5 million customers and more than 2 million digital users. That is far beyond what can be emulated, so the design must be **template-driven**: one representative site per tier, plus generated configurations and addressing for the rest (brief §5).
6. **Digital channels dominate transaction value** (EGP 5.3 trillion via digital channels). The Internet edge, the DMZ and DC-to-DR resilience are therefore business-critical paths, not peripheral ones.

## 5. Gaps and how they are handled

| Gap | Impact on requirements | Handling |
|---|---|---|
| CIB primary PDFs not opened (CAPTCHA) | Low. Figures only size the model, which carries about 2x headroom (DEC-009). | Owner may download AR25 and the FY25 release in their own browser; I then re-read them and upgrade [P\*] to [V]. |
| EG-FinCSF v2.0 control text not read | Medium. Requirements reference the framework and its guideline topics, not its controls. | PDF obtained by the owner (S-026). Its permissions forbid text extraction, so the control mapping (TR-GEN-05) is done **by reading it in a viewer before Phase 11**, citing control IDs only. |
| Branch count conflict (204 vs 214) | None. The design baseline is 210 and capacity is 400. | Recorded as conflicting (P3-03). |
| PCI/SWIFT clause references are [K] | Low for Phase 3 | Re-checked against the standards before Phase 11 (P3-07). |
| Availability and recovery targets are not public | High for Phase 4 | Proposed as assumptions in DEC-011; **owner approval needed**. |
