# HarvestIQ Phase 1 — Decision Log

Project: HarvestIQ Phase 1 — Data Foundation and Market Analytics
Release: 1.0 | Team: 14 | Organisation: LogicVeda Technologies
Client: Tapi Valley Banana Growers Cooperative Society Ltd.
Prepared by: Hasibur Rahman | Role: Single Point of Contact
Date: 18 December 2026 | Version: 1.2 Draft | Approval: Pending client approval (withheld at review)

## Source authority and status legend

The user-supplied Week 1 brief and paraphrased client clarifications are evidence for this draft; the original BRD and registers are unavailable. [CLIENT_QUESTIONS.md](CLIENT_QUESTIONS.md) is preserved as existing team evidence. Conflicts remain open, rather than being silently superseded. Earlier client response date is 17 December 2026. The five mandatory corrections supplied by the user are dated 18 December 2026, 1:28 AM and take precedence for those topics; overall design approval was withheld. All team proposals are dated 18 December 2026. No private correspondence is reproduced.

- **Client confirmed:** recorded client instruction; does not imply approval of this design.
- **Client-directed assumption:** client requested assumption status.
- **Team-proposed assumption:** requires review before operational use.
- **Pending clarification:** conflicting or insufficient evidence blocks affected implementation.
- **Project requirement:** stated in supplied project brief.

## Decision summary

| ID | Title | Status |
|---|---|---|
| DL-001 | Default transaction rate unit | Pending clarification |
| DL-002 | Carton conversion | Team-proposed assumption |
| DL-003 | Quintal conversion | Team-proposed assumption |
| DL-004 | Packhouse applicability | Client-directed assumption |
| DL-005 | Export rejection recovery | Project requirement |
| DL-006 | Missing Local B price | Team-proposed assumption |
| DL-007 | Primary benchmark | Client confirmed |
| DL-008 | Same-day fallback | Client confirmed |
| DL-009 | Both benchmarks missing | Team-proposed assumption |
| DL-010 | Permitted expenses | Client confirmed |
| DL-011 | Unresolved transaction quarantine | Client-directed assumption |
| DL-012 | Historical limitation | Client confirmed |
| DL-013 | Duplicate and test records | Project requirement |
| DL-014 | Farmer identity protection | Project requirement |
| DL-015 | Ambiguous market varieties | Team-proposed assumption |
| DL-016 | Profitability terminology | Team-proposed assumption |
| DL-017 | Unitless rejection encoding | Client confirmed |
| DL-018 | Export benchmark statistic | Client confirmed |
| DL-019 | Design review gate | Project requirement |
| DL-020 | Variety cleaning | Client confirmed |
| DL-021 | Complete reconciliation and assumption register | Client confirmed |
| DL-022 | Direct export variance formula | Team-proposed assumption |
| DL-023 | Provisional architecture and mappings | Team-proposed assumption |

## Detailed decisions

### DL-001 — Default transaction rate unit

- **Status:** Pending clarification.
- **Context:** The supplied 17 December clarification says unspecified rates are INR/kg; CLIENT_QUESTIONS Q1/D01 also describes value thresholds.
- **Treatment:** Propose INR/kg for unspecified rates; respect explicit units. Block ambiguous production conversions until the discrepancy is resolved.
- **Rationale:** Avoid interpreting price magnitude as proof of a unit.
- **Source:** 17 December clarification 1; CLIENT_QUESTIONS Q1/D01.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Confirm authoritative BRD interpretation, particularly INR 50 and INR 600.

### DL-002 — Carton conversion

- **Status:** Team-proposed assumption.
- **Context:** Carton weight is not independently established by the client.
- **Treatment:** Convert only an explicitly identified 13 kg carton using 13 kg; unknown cartons remain unresolved.
- **Rationale:** Cartons can have different weights.
- **Source:** 17 December clarification 1.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Verify carton descriptions in registers.

### DL-003 — Quintal conversion

- **Status:** Team-proposed assumption.
- **Context:** Client requested documented conversion methodology.
- **Treatment:** Use 100 kg per explicitly identified quintal.
- **Rationale:** Provide a reproducible analytical unit.
- **Source:** 17 December clarification 1.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Review mapping with team.

### DL-004 — Packhouse applicability

- **Status:** Client-directed assumption.
- **Context:** Client explicitly requested assumption status.
- **Treatment:** Apply INR 3/kg to all verified processed produce, accepted and rejected.
- **Rationale:** Rejection does not remove processing cost.
- **Source:** 17 December clarification 2; CLIENT_QUESTIONS Q2, section 5.4.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Confirm which records represent processed produce.

### DL-005 — Export rejection recovery

- **Status:** Project requirement.
- **Context:** Rejected export fruit is sold locally.
- **Treatment:** Value at relevant same-day Local B price; use reliably matched actual recovery once when available.
- **Rationale:** Recover value without counting one sale twice.
- **Source:** Supplied project brief; CLIENT_QUESTIONS Q3.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Verify recovery transaction links and price grade.

### DL-006 — Missing Local B price

- **Status:** Team-proposed assumption.
- **Context:** Client delegated methodology; existing Q3 leaves approval pending.
- **Treatment:** If no valid same-day Local B price or verified actual recovery exists, mark recovery unavailable and disclose affected quantity. Zero rejected kg gives zero recovery.
- **Rationale:** Missing revenue is not zero revenue.
- **Source:** 17 December clarification 3; CLIENT_QUESTIONS Q3, section 5.1.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Team and client review; no alternate date or market substitution.

### DL-007 — Primary benchmark

- **Status:** Client confirmed.
- **Context:** Market comparisons require a consistent reference.
- **Treatment:** Procurement: use valid same-day Raver APMC prices for comparable banana variety. Export uses DL-018 exclusively.
- **Rationale:** Preserve client benchmark preference.
- **Source:** 17 December clarification 4; CLIENT_QUESTIONS Q4.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Verify market and variety mapping.

### DL-008 — Same-day procurement fallback

- **Status:** Client confirmed.
- **Context:** Raver can have missing observations.
- **Treatment:** Procurement only: Reference market: Raver for purchases, Jalgaon only on a day when Raver has no data. If Raver has data but is invalid or incomparable, comparison remains unavailable; no fallback is authorised. Retain source and fallback flag. Never average markets or choose the more favourable price.
- **Rationale:** Avoid concealed temporal substitution.
- **Source:** 17 December clarification 4; CLIENT_QUESTIONS Q4.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Agree comparable variety selection.

### DL-009 — Both benchmarks missing

- **Status:** Team-proposed assumption.
- **Context:** Neither procurement market may have a valid comparable price.
- **Treatment:** Leave procurement comparison unavailable and disclose missing-date coverage. Export requires Raver maximum under DL-018.
- **Rationale:** A stale price would distort daily comparisons.
- **Source:** 17 December clarification 4.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Approve missing-comparison presentation.

### DL-010 — Permitted expenses

- **Status:** Client confirmed.
- **Context:** Expense coverage may be incomplete.
- **Treatment:** Include only documented applicable expenses; never invent freight, labour or other charges.
- **Rationale:** Prevent unsupported profitability claims.
- **Source:** 17 December clarification 5; CLIENT_QUESTIONS Q8.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Obtain expense definitions and linkage.

### DL-011 — Unresolved transaction quarantine

- **Status:** Client-directed assumption.
- **Context:** Some records cannot be reliably reconciled.
- **Treatment:** Set aside with private source reference and reason; report exclusion counts and quantities.
- **Rationale:** Maintain auditability without guessing.
- **Source:** 17 December clarification 6; CLIENT_QUESTIONS Q10.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Agree resolution owner and first-slice review.

### DL-012 — Historical limitation

- **Status:** Client confirmed.
- **Context:** Supplied history is the complete available client history.
- **Treatment:** Use available documents only; report unavailable months and incomplete coverage.
- **Rationale:** Avoid fabricated records or implied additional history.
- **Source:** 17 December clarification 8; CLIENT_QUESTIONS Q9.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Twelve registers still need secure delivery and verification.

### DL-013 — Duplicate and test records

- **Status:** Project requirement.
- **Context:** Repeated identifiers are not conclusive duplicate evidence.
- **Treatment:** Investigate full rows and provenance; classify confirmed duplicates/test rows as set aside, with explicit reasons.
- **Rationale:** Prevent lost genuine transactions and double counting.
- **Source:** Supplied brief; CLIENT_QUESTIONS Q12.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Confirm test markers and duplicate policy.

### DL-014 — Farmer identity protection

- **Status:** Project requirement.
- **Context:** Source registers may contain personal information.
- **Treatment:** Use anonymised party codes; keep mapping private; exclude names and phone numbers from outputs and logs.
- **Rationale:** Enable analysis without public personal data.
- **Source:** Supplied brief; CLIENT_QUESTIONS section 6.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Review code stability and output privacy.

### DL-015 — Ambiguous market varieties

- **Status:** Team-proposed assumption.
- **Context:** Multiple prices can exist per market/date.
- **Treatment:** Require a verified variety/grade match; unresolved candidates yield unavailable benchmark, never arbitrary averaging.
- **Rationale:** Comparisons must be like for like.
- **Source:** Public market guide supplied in request; CLIENT_QUESTIONS Q7.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Apply confirmed cleaning in DL-020; validate cross-market equivalence separately.

### DL-016 — Profitability terminology

- **Status:** Team-proposed assumption.
- **Context:** Complete costs and return thresholds are not established.
- **Treatment:** Label results recorded-cost margin; show actual/estimated recovery and coverage. Do not assert net profit or an expansion recommendation solely from incomplete costs.
- **Rationale:** Board needs defensible comparisons.
- **Source:** 17 December clarifications 5 and 7.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Confirm expense completeness and decision criteria.

### DL-017 — Unitless rejection encoding

- **Status:** Client confirmed.
- **Context and source:** Client design revision supplied by user, 18 December 2026, 1:28 AM; overall approval withheld.
- **Treatment:** Rejection without a unit: up to 20 is per cent, above 20 is kg. Explicit valid units take precedence.
- **Rationale:** Resolve unitless values without price or field-name inference.
- **Dates:** client instruction 18 December 2026, 1:28 AM; documentation revision/proposal 18 December 2026.
- **Implementation impact:** BR-020; retain original value and interpreted unit. Percentage denominator still requires verification.
- **Acceptance:** T-019 and T-020: boundary examples, explicit units and invalid records.
- **Outstanding dependency:** Verify source mappings and processed-quantity denominator; encoding itself is confirmed.


### DL-018 — Export benchmark — Raver maximum only

- **Status:** Client confirmed.
- **Context and source:** Client design revision supplied by user, 18 December 2026, 1:28 AM; overall approval withheld.
- **Treatment:** Export sale is compared with the Raver maximum only. It must not be compared with the local market before rejection. If valid same-day comparable Raver maximum is absent, comparison is unavailable. No Jalgaon fallback or expense/recovery adjustment.
- **Rationale:** Direct sale-price benchmarking must remain separate from route profitability.
- **Dates:** client instruction 18 December 2026, 1:28 AM; documentation revision/proposal 18 December 2026.
- **Implementation impact:** BR-022; separate export path from procurement fallback.
- **Acceptance:** T-022 and T-023.
- **Outstanding dependency:** Verify original BRD and formula under DL-022.


### DL-019 — Design review gate

- **Status:** Project requirement.
- **Context:** Phase 1 requires approval before work beyond the first data slice.
- **Treatment:** Submit design and first-slice findings for recorded client review; no approval is implied by this draft.
- **Rationale:** Resolve mappings before scaling implementation.
- **Source:** Supplied Phase 1 brief.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Named reviewer, approval record and correct client templates.

### DL-020 — Variety cleaning

- **Status:** Client confirmed.
- **Context and source:** Client design revision supplied by user, 18 December 2026, 1:28 AM; overall approval withheld.
- **Treatment:** Jain G-9 is treated as G-9 in the cleaning steps. Preserve original source value; store standardised variety separately.
- **Rationale:** Retain traceability while normalising known synonym.
- **Dates:** client instruction 18 December 2026, 1:28 AM; documentation revision/proposal 18 December 2026.
- **Implementation impact:** BR-021; cleaning correction audit.
- **Acceptance:** T-021.
- **Outstanding dependency:** Verify register field mapping; do not overwrite source files.

### DL-021 — Complete reconciliation and assumption register

- **Status:** Client confirmed.
- **Context and source:** Client design revision supplied by user, 18 December 2026, 1:28 AM; overall approval withheld.
- **Treatment:** Every row of our files is accounted for in the design, and each assumption is listed in the decision log. Raw rows = loaded unchanged + loaded with corrections + quarantined rows; reconciliation difference = 0. Exactly one final outcome per source row. Every assumption receives a unique DL ID.
- **Rationale:** Prevent dropped or double-counted rows and undocumented assumptions.
- **Dates:** client instruction 18 December 2026, 1:28 AM; documentation revision/proposal 18 December 2026.
- **Implementation impact:** BR-015; block acceptance if row difference is non-zero or an assumption is unregistered.
- **Acceptance:** T-010, T-024 and T-025.
- **Outstanding dependency:** Verify source-row ingestion boundary and register inventory.

### DL-022 — Direct export variance formula

- **Status:** Team-proposed assumption.
- **Context and source:** Client design revision supplied by user, 18 December 2026, 1:28 AM; overall approval withheld.
- **Treatment:** Export price variance = Export sale price per kg − Raver maximum price per kg. Mathematical interpretation pending verification against the original BRD.
- **Rationale:** Express the confirmed Raver-only instruction as a direct comparable price difference.
- **Dates:** client instruction 18 December 2026, 1:28 AM; documentation revision/proposal 18 December 2026.
- **Implementation impact:** BR-022; same-day comparable prices in INR/kg; no cost, rejection, recovery, Local B or Jalgaon inputs.
- **Acceptance:** T-022 expects INR 5/kg from 35 −30; T-023 expects unavailable without Raver.
- **Outstanding dependency:** Original BRD verification; the formula is proposed, not separately client-approved.

## Outstanding questions

1. Resolve DL-001 against the correct Tapi Valley BRD; do not import another client's wheat or paddy rules.
2. Confirm source keys, transaction-to-channel mapping (Export, Local A, Local B), grade mapping, processing eligibility, rejection denominator and recovery matching.
3. Confirm contractual due dates, partial-payment allocation, expense coverage, procurement benchmark statistic and comparable market varieties.
4. Obtain the twelve monthly registers, correct report template and source period securely. CLIENT_QUESTIONS Q14 describes a Monthly Board Summary; verify the original template and units before reproducing it.
5. Agree how board decisions will use coverage and uncertainty; no numerical return threshold is confirmed.

## Assumption review procedure

Every assumption, including provisional design choices, must have a unique decision-log ID. The assumption index is DL-002, DL-003 (conversions), DL-004 (packhouse), DL-006 (missing recovery), DL-009 (missing procurement benchmark), DL-011 (quarantine), DL-015 (variety comparability), DL-016 (margin terminology), DL-022 (export formula) and DL-023 (provisional architecture). Pending rate clarification DL-001 and the denominator dependency in DL-017 do not authorise guessed values.

Hasibur coordinates clarification with the team and client; this document does not authorise contacting them automatically. Record evidence date, reviewer, outcome and affected IDs. Update proposals only after review, retaining prior rationale in change history. Revalidate affected calculations and first-slice acceptance before scaling beyond the design gate (DL-019).

### DL-023 — Provisional architecture and mappings

- **Status:** Team-proposed assumption.
- **Context and source:** Client design revision supplied by user, 18 December 2026, 1:28 AM; overall approval withheld.
- **Treatment:** The proposed modules, table grains, allocations, same-day variety matching, procurement modal statistic, rounding convention, reporting layouts, tooling and deployment choices are design proposals pending team/client review.
- **Rationale:** Document design assumptions without implying verified source schemas or assigned implementation ownership.
- **Dates:** client instruction 18 December 2026, 1:28 AM; documentation revision/proposal 18 December 2026.
- **Implementation impact:** DESIGN_DOCUMENT sections 11–29 and BUSINESS_RULES conventions; retain private raw values and verify keys before joins.
- **Acceptance:** Team review of AC-001–AC-009 and T-025; no proposal becomes an approved source fact without evidence.
- **Outstanding dependency:** Correct BRD, registers, report formats, compatible environment and hosting decision.

## Change history

| Version | Date | Change | Approval |
|---|---|---|---|
| 1.0 Draft | 18 December 2026 | Populated previously empty document with user authorisation; recorded evidence and conflicts | Pending team, mentor and client review |
| 1.1 Draft | 18 December 2026 | Applied client review at 1:28 AM; previous DL-018 Jalgaon export fallback is superseded and prohibited; rejection encoding confirmed | Pending client approval; approval withheld |
| 1.2 Draft | 18 December 2026 | Preserved recovered local content; documented superseded interpretations and publication diagnosis | Pending client approval |

## Superseded interpretations

The earlier DL-018 permission to use Jalgaon for export comparisons is superseded by the 18 December 2026, 1:28 AM client correction. It is prohibited in the active rules. Export benchmarking is solely the direct Raver-maximum price comparison; rejection recovery and recorded-cost profitability are separate analyses. Earlier uncertainty about unitless rejection encoding is resolved by DL-017; the percentage-to-kg denominator still requires verification. Historical versions remain in Git for audit purposes.

## Publication recovery history

Revision 1.2 preserves the populated local documentation from commits 64e393b and b9f1a38. Inspection found the original 0cf0f98 document blobs empty, while the completed text existed only in subsequent local commits. This establishes an unpublished-content problem rather than missing local work. Publication and remote content checks must be reported from actual results; no design approval follows from publication.
