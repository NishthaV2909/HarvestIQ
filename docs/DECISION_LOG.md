# HarvestIQ Phase 1 — Decision Log

Project: HarvestIQ Phase 1 — Data Foundation and Market Analytics
Release: 1.0 | Team: 14 | Organisation: LogicVeda Technologies
Client: Tapi Valley Banana Growers Cooperative Society Ltd.
Prepared by: Hasibur Rahman | Role: Single Point of Contact
Date: 18 December 2026 | Version: 1.0 Draft | Approval: Pending review

## Source authority and status legend

The user-supplied Week 1 brief and paraphrased client clarifications are evidence for this draft; the original BRD and registers are unavailable. [CLIENT_QUESTIONS.md](CLIENT_QUESTIONS.md) is preserved as existing team evidence. Conflicts remain open, rather than being silently superseded. Client response date is 17 December 2026; all team proposals below are dated 18 December 2026. No private correspondence is reproduced.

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
| DL-017 | Register-specific rejection encoding | Pending clarification |
| DL-018 | Export benchmark statistic | Client confirmed |
| DL-019 | Design review gate | Project requirement |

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
- **Treatment:** Use valid same-day Raver APMC prices for comparable banana variety.
- **Rationale:** Preserve client benchmark preference.
- **Source:** 17 December clarification 4; CLIENT_QUESTIONS Q4.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Verify market and variety mapping.

### DL-008 — Same-day fallback

- **Status:** Client confirmed.
- **Context:** Raver can have missing observations.
- **Treatment:** Use valid same-day Jalgaon only when Raver is invalid or absent; retain source and fallback flag.
- **Rationale:** Avoid concealed temporal substitution.
- **Source:** 17 December clarification 4; CLIENT_QUESTIONS Q4.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Agree comparable variety selection.

### DL-009 — Both benchmarks missing

- **Status:** Team-proposed assumption.
- **Context:** Neither market may have a valid comparable price.
- **Treatment:** Leave comparison unavailable and disclose missing-date coverage.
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
- **Outstanding dependency:** Validate Jain G-9 to G-9 mapping and cross-market equivalence.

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

### DL-017 — Register-specific rejection encoding

- **Status:** Pending clarification.
- **Context:** CLIENT_QUESTIONS Q6/D04 says REJECT_KG <=20 is percent and >20 is kg. Registers are absent.
- **Treatment:** Preserve this recorded rule as evidence; verify field semantics and percentage denominator before implementation, especially boundary 20.
- **Rationale:** A misleading field name must not cause silent conversion.
- **Source:** CLIENT_QUESTIONS Q6/D04.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Inspect correct Tapi Valley BRD and register examples.

### DL-018 — Export benchmark statistic

- **Status:** Client confirmed.
- **Context:** CLIENT_QUESTIONS Q5 specifies the maximum price.
- **Treatment:** Compare export selling rate with same-day Raver maximum, or Jalgaon maximum under DL-008. Procurement benchmark statistic remains proposed modal pending approval.
- **Rationale:** Keep sale and procurement comparisons distinct.
- **Source:** CLIENT_QUESTIONS Q5/D06.
- **Dates:** client evidence 17 December 2026 where applicable; draft treatment recorded/proposed 18 December 2026.
- **Implementation impact:** apply through the corresponding [business rules](BUSINESS_RULES.md); retain provenance and affected coverage.
- **Acceptance:** verify the linked rule and planned test in BUSINESS_RULES before operational use; unresolved dependencies prevent final approval.
- **Outstanding dependency:** Approve procurement statistic and fallback comparability.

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

## Outstanding questions

1. Resolve DL-001 against the correct Tapi Valley BRD; do not import another client's wheat or paddy rules.
2. Confirm source keys, transaction-to-channel mapping (Export, Local A, Local B), grade mapping, processing eligibility, rejection denominator and recovery matching.
3. Confirm contractual due dates, partial-payment allocation, expense coverage, procurement benchmark statistic and comparable market varieties.
4. Obtain the twelve monthly registers, correct report template and source period securely. CLIENT_QUESTIONS Q14 describes a Monthly Board Summary; verify the original template and units before reproducing it.
5. Agree how board decisions will use coverage and uncertainty; no numerical return threshold is confirmed.

## Assumption review procedure

Hasibur coordinates clarification with the team and client; this document does not authorise contacting them automatically. Record evidence date, reviewer, outcome and affected IDs. Update proposals only after review, retaining prior rationale in change history. Revalidate affected calculations and first-slice acceptance before scaling beyond the design gate (DL-019).

## Change history

| Version | Date | Change | Approval |
|---|---|---|---|
| 1.0 Draft | 18 December 2026 | Populated previously empty document with user authorisation; recorded evidence and conflicts | Pending team, mentor and client review |
