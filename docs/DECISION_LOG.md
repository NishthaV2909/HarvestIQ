# HarvestIQ Phase 1 — Decision Log

Project: HarvestIQ Phase 1 — Data Foundation and Market Analytics
Release: 1.0 | Team: 14 | Organisation: LogicVeda Technologies
Client: Tapi Valley Banana Growers Cooperative Society Ltd.
Prepared by: Hasibur Rahman | Role: Single Point of Contact
Date: 18 December 2026 | Version: 1.4 Draft | Approval: Pending client approval (withheld at review)

## Source authority and status legend

The supplied Week 1 brief and paraphrased client clarifications are evidence for this draft; the original BRD is unavailable in this checkout; twelve monthly CSV registers are available privately to the team but absent here. [CLIENT_QUESTIONS.md](CLIENT_QUESTIONS.md) is preserved as existing team evidence. Conflicts remain open, rather than being silently superseded. Earlier client response date is 17 December 2026. The earlier five mandatory corrections were recorded on 18 December 2026, 1:28 AM; overall design approval was withheld. The latest client clarification is dated 18 December 2026, 3:27 PM and supersedes earlier wording on comparison timing and the rejection denominator. All team proposals are dated 18 December 2026. Only the five specifically requested client instructions are quoted; unrelated private correspondence is excluded.

- **Client confirmed:** recorded client instruction; does not imply approval of this design.
- **Client-directed assumption:** client requested assumption status.
- **Team-proposed assumption:** requires review before operational use.
- **Pending clarification:** conflicting or insufficient evidence blocks affected implementation.
- **Project requirement:** stated in supplied project brief.
- **Confirmed BRD requirement:** independently verified against the original BRD; no original-BRD verification is claimed for DL-001.
- **Client-confirmed assumption:** assumption explicitly confirmed by the client; distinct from a team proposal.
- **Outstanding verification item:** evidence or source mapping remains unverified; not permission to guess.

## Decision summary

| ID     | Title                                           | Status                                               |
| ------ | ----------------------------------------------- | ---------------------------------------------------- |
| DL-001 | Recorded BRD rate interpretation                | Pending clarification                                |
| DL-002 | Carton conversion                               | Team-proposed assumption                             |
| DL-003 | Quintal conversion                              | Team-proposed assumption                             |
| DL-004 | Packhouse applicability                         | Client-directed assumption                           |
| DL-005 | Export rejection recovery                       | Project requirement                                  |
| DL-006 | Missing Local B price                           | Team-proposed assumption                             |
| DL-007 | Primary benchmark                               | Client confirmed                                     |
| DL-008 | Same-day fallback                               | Client confirmed                                     |
| DL-009 | Both benchmarks missing                         | Team-proposed assumption                             |
| DL-010 | Permitted expenses                              | Client confirmed                                     |
| DL-011 | Unresolved transaction quarantine               | Client-directed assumption                           |
| DL-012 | Historical limitation                           | Client confirmed                                     |
| DL-013 | Duplicate and test records                      | Project requirement                                  |
| DL-014 | Farmer identity protection                      | Project requirement                                  |
| DL-015 | Ambiguous market varieties                      | Team-proposed assumption                             |
| DL-016 | Profitability terminology                       | Team-proposed assumption                             |
| DL-017 | Rejection encoding and gross-lot denominator    | Client instruction and client-confirmed assumption   |
| DL-018 | Export benchmark statistic                      | Client confirmed                                     |
| DL-019 | Design review gate                              | Project requirement                                  |
| DL-020 | Variety cleaning                                | Client confirmed                                     |
| DL-021 | Complete reconciliation and assumption register | Client confirmed                                     |
| DL-022 | Direct export variance formula                  | Team-proposed assumption                             |
| DL-023 | Provisional architecture and mappings           | Team-proposed assumption                             |
| DL-024 | Channel-specific procurement benchmark          | Confirmed in current review                          |
| DL-025 | Team data and development setup                 | Reported team context                                |
| DL-026 | Missing export Raver maximum                    | Team-proposed assumption                             |
| DL-027 | Primary bought-kg export reporting              | Client confirmation reported in Task 3 brief         |
| DL-028 | Week 3 analytical adapter review slice          | Implementation assumption; production review pending |

## Detailed decisions

### DL-001 — Recorded BRD rate interpretation

- **Status:** Pending original-BRD verification; thresholds recorded in existing team clarification.
- **Context:** CLIENT_QUESTIONS Q1 explicitly attributes thresholds to the BRD. The original BRD has not been located in this checkout. Earlier INR/kg-default-only treatment is superseded for unitless rates.
- **Treatment:** Explicit valid units take precedence. Otherwise: below INR 50 is per kg; INR 50 through INR 600 inclusive is per 13 kg carton; above INR 600 is per quintal. Do not invent other thresholds.
- **Source and dates:** CLIENT_QUESTIONS Q1, 17 December 2026; current review requirements recorded 18 December 2026.
- **Rationale:** Preserve the team's actual recorded boundaries while distinguishing the secondary record from independent BRD verification.
- **Implementation impact:** BR-001; retain source rate, unit evidence and conversion; unresolved contradictory rates remain set aside.
- **Acceptance:** T-003 checks below, at and above each boundary and explicit-unit precedence.
- **Outstanding dependency:** Review the actual Tapi Valley BRD to independently confirm these exact thresholds before final approval.

### DL-002 — Carton conversion

- **Status:** Team-proposed assumption.
- **Context:** The current review specifies 13 kg per carton.
- **Treatment:** One carton equals 13 kg under the current review. Contradictory explicit weights remain unresolved.
- **Rationale:** Use the specified conversion consistently while retaining contradictory source evidence.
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
- **Outstanding dependency:** Twelve monthly CSV registers are available privately to the team per current review; secure access from this checkout and schema verification remain outstanding.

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

### DL-017 — Rejection encoding and gross-lot denominator

- **Status:** Unit interpretation is a confirmed client instruction; gross-lot denominator is a client-confirmed assumption.
- **Source/date:** Prashant Mahajan's client message dated 18 December 2026, 3:27 PM, as recorded in the revision brief.
- **Treatment:** Explicit valid units take precedence. Without a unit, values up to and including 20 are percentages; above 20 are kg. Rejected quantity in kg = (rejection percentage / 100) × gross quantity received in kg for that lot.
- **Rationale:** The client has confirmed the source quantity base; processed quantity must not be silently substituted.
- **Implementation impact:** BR-005 and BR-020 use the gross lot base; packhouse cost continues to use verified processed kg. Preserve original values, gross-lot reference and interpreted units.
- **Acceptance:** T-019 and T-020: for a 1,000 kg gross lot, unitless 20 means 200 kg and unitless 21 means 21 kg. Negative values, rejection above gross quantity and contradictory records fail validation.
- **Outstanding verification:** Source-to-lot and gross-quantity field mappings require register inspection. The denominator definition is confirmed and is not an open question.
- **History:** Revision 1.3's unresolved denominator status is superseded by the 3:27 PM client message.

### DL-018 — Export benchmark — Raver maximum only

- **Status:** Client confirmed.
- **Context and source:** Client design revision recorded in the review brief, 18 December 2026, 1:28 AM; overall approval withheld.
- **Treatment:** Export sale is compared with the Raver maximum price only, before any rejection step. Export sale must not be compared with the local market at any stage. If valid same-day comparable Raver maximum is absent, propose comparison unavailable under DL-026. No Jalgaon fallback or expense/recovery adjustment.
- **Rationale:** Direct sale-price benchmarking must remain separate from route profitability.
- **Dates:** initial client instruction 18 December 2026, 1:28 AM; DL-018 updated by 18 December 2026, 3:27 PM for explicit comparison sequence where applicable.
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
- **Context and source:** Client design revision recorded in the review brief, 18 December 2026, 1:28 AM; overall approval withheld.
- **Treatment:** Jain G-9 is treated as G-9 in the cleaning steps. Preserve original source value; store standardised variety separately.
- **Rationale:** Retain traceability while normalising known synonym.
- **Dates:** initial client evidence 18 December 2026, 1:28 AM; proposal recorded 18 December 2026.
- **Implementation impact:** BR-021; cleaning correction audit.
- **Acceptance:** T-021.
- **Outstanding dependency:** Verify register field mapping; do not overwrite source files.

### DL-021 — Complete reconciliation and assumption register

- **Status:** Client confirmed.
- **Context and source:** Client design revision recorded in the review brief, 18 December 2026, 1:28 AM; overall approval withheld.
- **Treatment:** Every row of our files is accounted for in the design, and each assumption is listed in the decision log. Source rows = accepted unchanged rows + accepted corrected rows + quarantined rows; reconciliation difference = 0. Exactly one mutually exclusive final outcome per source row, for every monthly register and the combined twelve-month dataset; source filename, source row identifier, processing status, correction details and quarantine reason are retained. Every assumption receives a unique DL ID.
- **Rationale:** Prevent dropped or double-counted rows and undocumented assumptions.
- **Dates:** initial client evidence 18 December 2026, 1:28 AM; proposal recorded 18 December 2026.
- **Implementation impact:** BR-015; block acceptance if row difference is non-zero or an assumption is unregistered.
- **Acceptance:** T-010, T-024 and T-025.
- **Outstanding dependency:** Verify source-row ingestion boundary and register inventory.

### DL-022 — Direct export variance formula

- **Status:** Team-proposed assumption.
- **Context and source:** Client design revision recorded in the review brief, 18 December 2026, 1:28 AM; overall approval withheld.
- **Treatment:** Export price variance = normalised original export sale price per kg − same-day Raver maximum price per kg, evaluated before any rejection step. Then process rejection and financial realisation separately. Mathematical interpretation pending verification against the original BRD.
- **Rationale:** Express the confirmed Raver-only instruction as a direct comparable price difference.
- **Dates:** initial client evidence 18 December 2026, 1:28 AM; proposal recorded 18 December 2026.
- **Implementation impact:** BR-022; same-day comparable prices in INR/kg; no cost, rejection, recovery, Local B or Jalgaon inputs.
- **Acceptance:** T-022 expects INR 5/kg from 35 −30; T-023 expects unavailable without Raver.
- **Outstanding dependency:** Original BRD verification; the formula is proposed, not separately client-approved.

## Outstanding questions

1. Verify the thresholds recorded in DL-001 against the correct Tapi Valley BRD; do not import another client's wheat or paddy rules.
2. Confirm source keys, transaction-to-channel mapping (Export, Local A, Local B), grade mapping, processing eligibility, gross-quantity field mapping and recovery matching.
3. Confirm contractual due dates, partial-payment allocation, expense coverage, channel mapping and comparable market varieties.
4. Access the twelve monthly CSV registers already available privately to the team, and verify the correct report template and source period securely. CLIENT_QUESTIONS Q14 describes a Monthly Board Summary; verify the original template and units before reproducing it.
5. Agree how board decisions will use coverage and uncertainty; no numerical return threshold is confirmed.

## Assumption review procedure

Every assumption, including provisional design choices, must have a unique decision-log ID. The assumption index is DL-002, DL-003 (conversions), DL-004 (packhouse), DL-006 (missing recovery), DL-009 (missing procurement benchmark), DL-011 (quarantine), DL-015 (variety comparability), DL-016 (margin terminology), DL-022 (export formula), DL-023 (provisional architecture) and DL-026 (missing export benchmark). Original-BRD verification under DL-001 does not authorise guessed values. DL-017 confirms the gross-lot denominator; source field mapping still requires inspection.

Hasibur coordinates clarification through the agreed team and client review process. Record evidence date, reviewer, outcome and affected IDs. Update proposals only after review, retaining prior rationale in change history. Revalidate affected calculations and first-slice acceptance before scaling beyond the design gate (DL-019).

### DL-023 — Provisional architecture and mappings

- **Status:** Team-proposed assumption.
- **Context and source:** Client design revision recorded in the review brief, 18 December 2026, 1:28 AM; overall approval withheld.
- **Treatment:** The proposed modules, table grains, allocations, same-day variety matching, rounding convention, reporting layouts, tooling and deployment choices are design proposals pending team/client review.
- **Rationale:** Document design assumptions without implying verified source schemas or assigned implementation ownership.
- **Dates:** initial client evidence 18 December 2026, 1:28 AM; proposal recorded 18 December 2026.
- **Implementation impact:** DESIGN_DOCUMENT sections 11–29 and BUSINESS_RULES conventions; retain private raw values and verify keys before joins.
- **Acceptance:** Team review of AC-001–AC-009 and T-025; no proposal becomes an approved source fact without evidence.
- **Outstanding dependency:** Correct BRD, registers, report formats, compatible environment and hosting decision.

## Change history

| Version   | Date             | Change                                                                                                                               | Approval                                   |
| --------- | ---------------- | ------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------ |
| 1.0 Draft | 18 December 2026 | Populated previously empty document with initial document preparation; recorded evidence and conflicts                               | Pending team, mentor and client review     |
| 1.1 Draft | 18 December 2026 | Applied client review at 1:28 AM; previous DL-018 Jalgaon export fallback is superseded and prohibited; rejection encoding confirmed | Pending client approval; approval withheld |
| 1.2 Draft | 18 December 2026 | Preserved recovered local content; documented superseded interpretations and publication diagnosis                                   | Pending client approval                    |
| 1.3 Draft | 18 December 2026 | Applied current review: sourced rate thresholds, channel benchmarks and team context                                                 | Pending client approval                    |
| 1.4 Draft | 18 December 2026 | Applied 3:27 PM client clarification; denominator confirmed and original-rate sequence explicit                                      | Pending client approval                    |

## Superseded interpretations

The earlier DL-018 permission to use Jalgaon for export comparisons is superseded by the 18 December 2026, 1:28 AM client correction. It is prohibited in the active rules. Export benchmarking is solely the direct Raver-maximum price comparison; rejection recovery and recorded-cost profitability are separate analyses. Earlier uncertainty about unitless rejection encoding is resolved by DL-017; the percentage-to-kg denominator is confirmed as gross quantity received for the lot by the 3:27 PM client clarification. Historical versions remain in Git for audit purposes.

## Publication recovery history

Revision 1.2 preserves the populated local documentation from commits 64e393b and b9f1a38. Inspection found the original 0cf0f98 document blobs empty, while the completed text initially existed only in subsequent local commits. Revision 1.2 was published on the documentation branch; PR #2 was subsequently merged into main as 44a3107. Revision 1.4 starts from that merged main; its new PR still requires review and merge. This establishes an unpublished-content problem rather than missing local work. Publication and remote content checks must be reported from actual results; no design approval follows from publication.

## Additional review decisions — 18 December 2026

### DL-024 — Channel-specific procurement benchmark

- **Status:** Confirmed in current review; design approval pending.
- **Source/date:** Current documentation review requirements, 18 December 2026. No additional review timestamp is asserted.
- **Treatment:** Export procurement uses Raver modal, Local A procurement uses Raver modal, Local B procurement uses Raver minimum. Only if Raver has no data that day, use the same channel statistic from Jalgaon. Export sales remain Raver maximum only under DL-018.
- **Rationale:** A single proposed procurement statistic does not meet the channel-specific requirement.
- **Implementation impact:** BR-012/BR-013; require verified channel mappings and like-for-like units and varieties.
- **Acceptance:** T-026 and T-005; never average markets or choose the favourable statistic.
- **Outstanding dependency:** Source-to-channel mappings and original source validation.

### DL-025 — Team data and development setup

- **Status:** Reported team context; not independently reproduced in this checkout.
- **Source/date:** Current documentation review requirements, 18 December 2026.
- **Treatment:** Twelve monthly CSV registers are available to the team locally. Python 3.13.2 with a virtual environment is the documented team setup. No raw data is added to Git.
- **Rationale:** Separate team availability from the contents and interpreter of this checkout.
- **Implementation impact:** Verify private register inventory and reproduce the documented environment before implementation; no dependency or configuration changes here.
- **Acceptance:** Inspect twelve private files and environment versions in the approved team environment; no claim of completed inspection here.
- **Outstanding dependency:** Secure access and environment reproduction.

### DL-026 — Missing export Raver maximum

- **Status:** Team-proposed assumption; not recorded as client-approved missing-data treatment.
- **Source/date:** Revision brief following Prashant Mahajan's 18 December 2026, 3:27 PM clarification; proposal recorded 18 December 2026.
- **Treatment:** When a valid comparable same-day Raver maximum is unavailable, leave the export comparison unavailable with a reason and affected coverage. No Jalgaon, other date or local-price substitute.
- **Rationale:** Preserve the confirmed Raver-only constraint without inventing a benchmark.
- **Implementation impact:** BR-022, T-023; independent from procurement fallback under DL-008 and financial salvage under DL-005/006.
- **Acceptance:** Missing/invalid Raver maximum yields unavailable even when Jalgaon has data.
- **Outstanding review:** Client review of this proposed missing-data treatment; design approval remains pending.

## Week 3 addendum — recorded 30 December 2026

### DL-027 — Primary export reporting agreement

- **Evidence/status:** Task 3 brief reports Prashant Mahajan's final confirmation,
  22 December 2026, 12:53 AM. Original correspondence not independently available.
- **Treatment:** Per kilogram bought is primary; carton value is clearly secondary.
  Raver maximum pre-rejection comparison is unchanged. BR-023 records this scope.
- **Acceptance:** Synthetic tests separately verify bought versus accepted kg
  denominators and quantity-weighted aggregation. No approval of overall design
  or proposed AGM member-wise annual reporting follows from this agreement.

### DL-028 — Explicit adapter and financial review-slice assumptions

- **Status:** Implementation choices for the user-authorised Task 3 synthetic slice,
  pending source/interface and client review for production.
- **Evidence:** Current checkout defines 18 raw VARCHAR columns but no validated
  analytical export or market schema. No real registers/market files were available.
- **Treatment:** Use an allowlisted JSON/Parquet adapter contract with source manifest
  identities, coded farmers, reviewed activity/channel mappings and a G-9-only
  comparable variety/grade slice. Opaque duplicate classes derive from upstream full
  raw-row assessment, not repeated transaction IDs. Ambiguous groups are all held
  pending review. Input shapes and unknown categories reject the build explicitly.
- **Financial assumptions:** Unique, disjoint lot allocations; gross equals accepted
  plus rejected (no unexplained other disposition). Processed quantity independently
  verified. Primary numerator is accepted export revenue excluding salvage;
  secondary carton denominator is accepted kg /13. These numerator/carton-display
  interpretations require original-template review; only the primary bought-kg
  denominator and secondary status are reported client-confirmed under DL-027.
  Estimated recovery is used only where not already recorded as actual local sales.
  Actual or partial recovery links require another approved adapter; withhold
  estimate/margin rather than double count. Missing costs are not zero.
- **Technical choices:** Transactional atomic snapshot, canonical SQL macros/views,
  explicit relationship/readback checks, DECIMAL(24,8) input casts and DuckDB DOUBLE
  division. Financial precision approval remains outstanding; this is no accounting
  ledger. Unpaid ageing is unavailable without verified status and allocations.
- **Acceptance/gates:** Synthetic coverage in tests/test_analytical_tables.py and
  [handoff](WEEK3_ANALYTICAL_TABLES.md). Private schema/identity/lot/grade/payment
  inspection, genuine market provenance, original-BRD thresholds, Python 3.13.2
  verification and design/first-slice approval remain required. No real-data or
  full Task 3 acceptance and no new AGM scope approval are implied.

### DL-029 — Public Market Data Availability and Coverage

- **Status:** Outstanding verification item; public-data limitations documented.
- **Date:** 1 January 2027.
- **Context:** The team investigated AGMARKNET, data.gov.in, e-NAM, MSAMB and CEDA to obtain daily Banana prices and arrivals for APMC Raver and Jalgaon APMC for 1 December 2025 to 30 November 2026.

- **Investigation findings:**
  1. AGMARKNET: Banana was unavailable in the tested commodity dropdown.
  2. data.gov.in: A CSV containing 299 Banana price records for Maharashtra, Jalgaon district was downloaded and inspected.
  3. e-NAM: Interactive dropdowns were not functioning during the investigation.
  4. MSAMB: APMC Raver was not found in the available APMC list.
  5. CEDA: Banana returned no results for Maharashtra under the tested filters.

- **Verified data.gov.in findings:**
  - 299 records across four market labels.
  - 216 distinct calendar dates.
  - 20 records labelled `Jalgaon APMC`, covering 1 December 2025 to 13 January 2026.
  - No records labelled `APMC Raver`.
  - 279 records under three unverified Yawal market-name variants.
  - No arrival quantity field.
  - Zero invalid dates, zero records outside the required period and zero duplicate market-date combinations.

- **Market identity limitation:** The three Yawal labels (`APMC Yawal`, `APMC  Yawal` and `Yawal APMC`) have not been verified as equivalent to one another or to either required market. They must not be mapped to Raver or Jalgaon without supporting evidence.

- **Client clarification:** On 30 December 2026, Prashant Mahajan confirmed that no additional historical daily arrival records for APMC Raver are available beyond those already supplied to the team. The team was instructed to work with available data, apply the established Jalgaon fallback when Raver has no data, and document remaining gaps with affected dates for Board visibility.

- **Decision and handling:**
  1. Preserve the downloaded public dataset without manual modification.
  2. Do not use unverified Yawal observations as Raver or Jalgaon benchmarks.
  3. Apply the existing DL-008 procurement fallback only when Raver has no data for the relevant day. If Raver data exists but is invalid or incomparable, do not automatically substitute Jalgaon.
  4. Keep price-data availability separate from arrival-data availability.
  5. Do not fabricate, interpolate or silently substitute missing prices or arrival quantities.
  6. Retain source provenance and fallback indicators for observations used in analysis.
  7. Make unresolved coverage limitations visible in data-quality documentation and Board-facing outputs.

- **Coverage interpretation:** The generated coverage report compares observations against calendar dates in the required period. Missing calendar dates are not confirmed missing trading days because market operating and reporting days have not been independently established.

- **Impact:** The investigated public dataset cannot independently satisfy the complete daily price and arrival requirement for APMC Raver and Jalgaon APMC. Raver observations and arrival quantities are unavailable in this dataset, and Jalgaon-labelled observations are limited to 20 dates.

- **Supporting evidence:**
  - `docs/MARKET_DATA_SOURCE_NOTE.md`
  - `reports/public_market_data_findings.md`
  - `reports/market_coverage_summary.csv`
  - `reports/market_missing_dates.csv`

- **Outstanding verification items:**
  1. Verify the identities of the three Yawal market labels.
  2. Reconcile public market observations with the client-provided dataset.
  3. Identify actual dates requiring Jalgaon fallback using the approved market data.
  4. Identify dates where neither required market has usable comparable price observations.
  5. Document arrival-data gaps separately from price-data gaps.

- **Related decisions:** DL-007, DL-008, DL-009, DL-012, DL-015, DL-018, DL-024, DL-026 and DL-028.
