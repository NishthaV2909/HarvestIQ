# HarvestIQ Phase 1 — Business Rules

Release 1.0 | Team 14 | Hasibur Rahman, Single Point of Contact
18 December 2026 | Version 1.4 Draft | Approval pending client approval (withheld at review)

## Purpose, terminology and scope

This is the authoritative calculation specification for the proposed descriptive and comparative analytics. It implements no pipeline or dashboard. Decisions and their evidence are maintained in the [decision log](DECISION_LOG.md); proposed operation is described in the [design](DESIGN_DOCUMENT.md). Procurement means purchases from members; processed quantity means produce verified as passing through the packhouse; acceptance and rejection describe the allocation of that processed input. Local B recovery means proceeds from rejected export produce, not an additional independent export sale.

Amounts are INR, quantities kg and analytical rates INR/kg. Source names below describe logical inputs, not verified register column names. Decisions remain subject to the explicit review statuses in the log.

## Mandatory client instructions — updated 18 December 2026, 3:27 PM

> Export sale is compared with the Raver maximum price only, before any rejection step. Export sale must not be compared with the local market at any stage.

> Reference market: Raver for purchases, Jalgaon only on a day when Raver has no data.

> Rejection without a unit: up to 20 is per cent, above 20 is kg.

> Jain G-9 is treated as G-9 in the cleaning steps.

> Every row of our files is accounted for in the design, and each assumption is listed in the decision log.

## Calculation conventions

Every rule below specifies required inputs, output and aggregation. Missing required inputs produce unavailable results with reason and affected quantity/count; never silently replace them with zero. A ratio with zero denominator is unavailable, even when its numerator is zero. Compute with retained source precision and documented decimal arithmetic; round only displayed currency to two decimal places. Sum components before ratios; never average row percentages or unweighted prices. Reconcile at source precision; any tolerance requires explicit approval rather than an invented threshold. Apply formulas only to eligible, non-duplicated, reliably linked records.

| Rule | Definition, required inputs and formula | Unit and aggregation | Exceptions, interpretation and decisions |
|---|---|---|---|
| BR-001 | Standard price = recorded rate / unit weight. Explicit valid units take precedence; otherwise recorded BRD thresholds are rate <50: kg, 50≤rate≤600: 13 kg carton, rate >600: quintal | INR/kg; quantity-weighted for groups | Explicit units override defaults; unknown/contradictory units unresolved. Thresholds are transcribed from CLIENT_QUESTIONS Q1, not invented or independently verified against the original BRD. Reject non-positive prices; hold contradictory records for review. DL-001 records original-BRD verification pending. DL-001–DL-003 |
| BR-002 | Standard quantity = recorded quantity × unit weight; kg=1, carton=13, quintal=100 | kg; sum eligible quantities | One carton equals 13 kg per current review; contradictory explicit weights are unresolved. Negative/invalid quantities flagged; returns require verified separate semantics. DL-002, DL-003, DL-011 |
| BR-003 | Procurement cost = Σ(purchased kg × purchase INR/kg), using matched eligible purchase lines | INR; additive at purchase-line grain | Investigate disagreement with recorded amounts; do not count the same purchase again after a sales join. DL-010, DL-013 |
| BR-004 | Weighted purchase price = Σ(quantity × price) / Σ(quantity) on the same complete-price subset | INR/kg; recompute numerator/denominator per group | Report priced kg versus total kg; missing-rate purchases are excluded only from the priced subset. DL-001, DL-016 |
| BR-005 | Lot rejection rate = rejected kg / gross received kg ×100; lot acceptance rate = accepted kg / gross received kg ×100 | %; ratio of summed matched batch quantities | Require non-negative quantities and reconcile gross received kg to accepted + rejected kg plus any explicitly documented other disposition. Rejected kg above gross received kg fails validation. Do not equate gross received quantity with packhouse-processed quantity unless verified. DL-017 confirms the source percentage denominator; packhouse cost still uses processed kg under BR-006. DL-011, DL-017 |
| BR-006 | Packhouse cost = verified processed kg ×3 | INR; sum once per processing batch | Includes accepted and rejected kg. Missing processing eligibility makes cost unavailable, not zero. DL-004 |
| BR-007 | Estimated recovery = rejected kg × valid same-day matching Local B INR/kg; prefer reliably matched actual recovery once | INR; sum disjoint recovery allocations | Zero rejected kg → INR 0 without needing a price. Otherwise absent actual recovery and absent Local B → unavailable. Partially matched recovery requires disjoint kg allocations; unmatched/unallocatable records stay unresolved. Mark actual versus estimated; never include matched Local B sale twice. DL-005, DL-006 |
| BR-008 | Local revenue = Σ(local sold kg × local sale INR/kg); export revenue = Σ(accepted exported kg × export sale INR/kg) | INR; sum unique sale allocations | Respect verified Export/Local A/Local B mapping. Recovery sales included in export-route analysis cannot also be added as independent local-route proceeds in combined totals. DL-005, DL-013, DL-016 |
| BR-009 | Export route margin = export revenue + recovery − applicable procurement cost − packhouse cost − other documented export costs | INR; sum comparable matched route cohorts | Cost covers the entire processed input, including rejections. Missing required components make complete cohort margin unavailable; a covered-subset subtotal must show excluded kg. Recorded-cost margin, not complete net profit. DL-004–DL-006, DL-010, DL-016 |
| BR-010 | Local route margin = local sales revenue − applicable procurement cost − other documented local costs | INR; sum comparable cohorts | Actual processed local produce still incurs documented processing cost in applicable costs. A hypothetical unprocessed alternative may omit packhouse cost only when explicitly labelled. DL-004, DL-010, DL-016 |
| BR-011 | Incremental export margin = export route margin − alternative local route margin; margin/kg = applicable margin / comparable input kg | INR or INR/kg; ratio of summed margins and inputs | Use same input kg, dates, grade and cost boundary; label local alternative counterfactual. Unmatched procurement/sales cannot support a route margin. No expansion threshold invented. DL-016 |
| BR-012 | Procurement only: select valid same-day comparable Raver; Jalgaon permitted only when Raver has no data that day; otherwise unavailable | Market selection per date/variety; no aggregation across candidates | Preserve source, original market name, canonical mapping, selected statistic, acquisition date and fallback flag. Ambiguous varieties unavailable. If Raver has data but it is invalid or incomparable, flag the purchase comparison unavailable; this does not authorise Jalgaon. Never average markets or select the more favourable price. Procurement benchmark statistic follows the verified channel: Export and Local A use modal; Local B uses minimum (DL-024). Export follows BR-022 separately. DL-007–DL-009, DL-015, DL-018 |
| BR-013 | Procurement variance = purchase INR/kg − benchmark INR/kg; variance % = difference / benchmark ×100 | INR/kg and %; group comparison uses matched kg weights | Require positive benchmark, same dates and comparable grades. Positive means purchase above benchmark, not automatically poor performance. Export sale variance follows BR-022 and never this fallback rule. Missing prices reduce reported comparison coverage. DL-007–DL-009, DL-018 |
| BR-014 | Signed payment difference = settlement date − contractual due date; settled days overdue = max(0, difference); unpaid overdue = max(0, reporting date − due date) | Calendar days; report distribution and outstanding amounts separately | Missing due date → unavailable; never invent terms. Missing payment date requires verified unpaid status, not assumed delinquency. Preserve negative signed differences for early payment. Partial settlements require verified allocations; do not duplicate invoice values. DL-011, DL-016 |
| BR-015 | Source rows = accepted unchanged rows + accepted corrected rows + quarantined rows; reconciliation difference = raw rows − (loaded unchanged + loaded with corrections + quarantined rows) = 0; loaded = unchanged + corrected; loading rate = loaded / raw ×100 | Rows and %; sum row outcomes then ratio | For every monthly register and the combined twelve-month dataset, every source row has exactly one mutually exclusive final outcome. Preserve source filename, source row identifier, processing status, correction details and quarantine reason; duplicate, invalid and test rows remain traceable. Accepted means analytically loaded, not export-grade acceptance. Every assumption has a unique decision-log ID (DL-021). Empty input yields unavailable rate. Corrections retain rule ID and before/after audit values privately. DL-011, DL-013 |
| BR-016 | Confirm duplicates using full-row comparison, provenance and business context; identify test records separately | Counts/known kg by exclusion reason | Repeated transaction ID alone insufficient. Confirmed duplicates and tests are quarantined with distinct reasons; no raw deletion. Unknown critical fields quarantined; optional missing fields flagged. DL-011, DL-013 |
| BR-017 | Farmer analysis uses anonymised party codes; reject public names, mobile numbers and reversible public identity mappings | Privacy acceptance is pass/fail after output review | Source references, corrections and quarantine detail remain access-controlled; public data quality note is aggregate. DL-014 |
| BR-018 | Public market checks: price >0, minimum ≤ modal ≤ maximum; unique date/market/commodity/variety observations | Validation counts and coverage; preserve source units | Banana, Maharashtra; map market names explicitly; no silent choice among conflicting duplicates. Verify price and arrivals units independently; arrivals must not be converted using price units. Preserve originals and missing dates. DL-007–DL-009, DL-015 |
| BR-019 | Reconcile purchases, batch inputs, sale allocations and payments at their own grains before joins | INR/kg/rows as appropriate; control totals before and after joins | Pre-aggregate child tables or use verified allocation bridges; prevent many-to-many multiplication. Unmatched quantities remain visible, with no invented foreign keys. Repeated runs on identical input/rules must reproduce outcomes and totals. DL-011, DL-013, DL-019 |
| BR-020 | Explicit valid rejection units take precedence. Unitless values 0 through 20 inclusive are percentages; above 20 are kg | % or kg as interpreted; Rejected quantity in kg = (rejection percentage / 100) × gross quantity received in kg for that lot; denominator is a client-confirmed assumption dated 18 December 2026, 3:27 PM | 0=0%; 5=5%; 19=19%; 20=20%; 20.01=20.01 kg; 21=21 kg; 50=50 kg. Missing, negative, contradictory or unsupported units are flagged and unresolved critical records quarantined. Explicit percentages >100 and kg above gross quantity received fail validation; missing gross quantity prevents conversion and flags the affected record. DL-017 |
| BR-021 | Preserve original variety and store standardised variety separately; map Jain G-9 to G-9 | Categorical; count corrections, never overwrite raw files | Missing/unknown varieties remain flagged and cannot be arbitrarily matched to a market grade. DL-020 |
| BR-022 | Export price variance = normalised original export sale price per kg − same-day Raver maximum price per kg | INR/kg; aggregate using matched export kg weights with coverage | Mathematical interpretation pending verification against original BRD (DL-022). Compare the original normalised export sale rate before any rejection step. Valid same-day comparable Raver maximum required; unavailable otherwise under proposed assumption DL-026. No Jalgaon, local market/Local B, rejection percentage, recovery, packhouse or procurement adjustments. Recovery and recorded-cost profitability remain separate. DL-018, DL-022 |

## Export comparison and financial sequence

1. Normalise the original export sale rate to INR/kg using BR-001.
2. Compare that rate with the same-day Raver maximum price under BR-022, before any rejection step. Missing Raver maximum yields unavailable under proposed assumption DL-026.
3. Interpret rejection under BR-020 using gross quantity received for the lot where a percentage is recorded; retain explicit valid units.
4. Calculate financial realisation, including accepted export revenue, actual or estimated salvage revenue at the day's Local B price, and documented costs under BR-006–BR-011.

Local B salvage is a financial calculation, never an export benchmark. The normalised original export sale rate is not net financial realisation.

## Hypothetical validation example — not client findings

This profitability example is separate from export market benchmarking and supplies no Raver benchmark.

For this hypothetical example only, gross received quantity and packhouse-processed input are both 1,000 kg. The batch has 900 kg accepted and 100 kg rejected, purchase rate INR 18/kg, export rate INR 35/kg and Local B recovery INR 15/kg. The hypothetical unprocessed local alternative sells all 1,000 kg at INR 25/kg. No other costs exist in this example only; this is not an assertion about the client's costs.

| Measure | Calculation | Expected result |
|---|---|---|
| Procurement cost | 1,000 ×18 | INR 18,000 |
| Export revenue | 900 ×35 | INR 31,500 |
| Recovery | 100 ×15 | INR 1,500 |
| Packhouse | 1,000 ×3 | INR 3,000 |
| Export route margin | 31,500 +1,500 −18,000 −3,000 | INR 12,000 |
| Alternative local margin | 1,000 ×25 −18,000 | INR 7,000 |
| Incremental export margin | 12,000 −7,000 | INR 5,000 |
| Rejection / acceptance | 100/1,000; 900/1,000 | 10%; 90% |
| Export margin per input kg | 12,000/1,000 | INR 12/kg |

## Planned test matrix

These are acceptance specifications, not executed implementation tests. Each expected result is a pass condition when code is later available.

| Test | Input or condition | Expected result / acceptance | Rules |
|---|---|---|---|
| T-001 | 10 explicitly identified 13 kg cartons; 5 quintals | 130 kg; 500 kg | BR-002 |
| T-002 | INR 650/13 kg carton; INR 2,500/quintal | INR 50/kg; INR 25/kg | BR-001 |
| T-003 | Unitless INR 30, 49.99, 50, 600, 600.01; explicit INR 650/kg | Respectively divide by 1, 1, 13, 13, 100; explicit 650/kg stays 650/kg. Original-BRD verification remains pending | BR-001 |
| T-004 | 1,000 kg processed including 100 kg rejected | INR 3,000 packhouse | BR-006 |
| T-005 | Procurement: both markets valid; Raver has no data; neither has data; Raver present but invalid | Raver; same-day Jalgaon with flag; unavailable; unavailable without fallback | BR-012 |
| T-006 | Positive rejection, no Local B and no actual recovery | Recovery and complete margin unavailable, affected kg disclosed | BR-007, BR-009 |
| T-007 | Zero rejected kg, no Local B | INR 0 recovery; zero processed kg ratios unavailable | BR-005, BR-007 |
| T-008 | Negative quantity, unknown carton, rejection above input | Flag and quarantine affected critical record; retain provenance | BR-002, BR-005, BR-016 |
| T-009 | Unresolvable row; duplicate; test; repeated genuine ID | Quarantine with distinct reasons; genuine repeated ID retained | BR-015, BR-016 |
| T-010 | N source rows across all twelve delivered registers | Exactly N exclusive outcomes; unchanged originals | BR-015 |
| T-011 | Same files and rule version rerun | Identical row outcomes, totals and no appended duplicates | BR-019 |
| T-012 | Personal name/phone in source | Absent from public outputs, logs and screenshots | BR-017 |
| T-013 | Purchase with multiple sales and payments | Pre/post-join procurement and sale control totals equal | BR-019 |
| T-014 | 10 kg at INR 10/kg; 90 kg at INR 20/kg | Weighted price INR 19/kg; not INR 15/kg | BR-004 |
| T-015 | Two market varieties, no verified match; invalid price ordering | Comparison unavailable; invalid market record flagged | BR-012, BR-018 |
| T-016 | Due 10 Dec, paid 8 Dec; unpaid as of 18 Dec | Signed −2, overdue 0; unpaid overdue 8 days; missing due date unavailable | BR-014 |
| T-017 | Verified actual recovery also present as Local B sale | Count once; disclose actual recovery and matched kg | BR-007, BR-008 |
| T-018 | Full hypothetical example above | All stated amounts and percentages reproduced | BR-003–BR-011 |
| T-019 | Unitless 0, 5, 19, 20, 20.01, 21, 50 | 0%, 5%, 19%, 20%, 20.01 kg, 21 kg, 50 kg; on a hypothetical 1,000 kg gross lot, 20 means 200 kg rejected; 21 means 21 kg rejected, not 21% | BR-020 |
| T-020 | Gross lot 100 kg: explicit 5 kg, explicit 21%, unitless −1, explicit 101 kg, missing gross or contradictory units | 5 kg; 21 kg; flag negative and excess rejection; missing gross prevents percentage conversion; quarantine unresolved critical records | BR-020 |
| T-021 | Jain G-9 source variety | Original remains Jain G-9; standardised value G-9; correction logged | BR-021 |
| T-022 | Export INR 35/kg, Raver maximum INR 30/kg; vary recovery and costs | Export variance INR 5/kg unchanged by rejection, recovery, packhouse, procurement or local prices | BR-022 |
| T-023 | Export Raver maximum missing/invalid, Jalgaon valid | Export comparison unavailable; Jalgaon never substituted | BR-022 |
| T-024 | 100 raw rows: 70 unchanged, 20 corrected, 10 quarantined; then 11 quarantined | Difference 0 passes; difference −1 fails; duplicate outcome assignment also fails | BR-015 |
| T-026 | Export purchase and Local A purchase; Local B purchase; authorised Jalgaon fallback | Select modal, modal and minimum respectively from Raver; same channel statistic from Jalgaon only if Raver has no data | BR-012, BR-013 |
| T-025 | Assumption register and all documented proposals | Each assumption maps to a unique DL ID; no unregistered assumption passes review | BR-015 |

## Analytical limitations and review

Twelve monthly CSV registers are available to the team locally, according to the current review. They are not present in this checkout and remain private. The original BRD, expense evidence and report templates are not present here. Historical coverage, keys, processing losses and payment allocations cannot yet be verified. Available client history is finite; no forecasting or invented records are permitted. Report matched quantities, missing benchmarks, excluded records and actual versus estimated recovery beside results. Approval of this specification and the first slice is required before wider implementation (DL-019).

## Revision history

| Revision | Date | Change | Approval |
|---|---|---|---|
| 1.1 Draft | 18 December 2026 | Applied five mandatory client instructions; separated export benchmark from procurement fallback and profitability | Pending client approval; withheld at 1:28 AM review |
| 1.2 Draft | 18 December 2026 | Preserved complete recovered rule specification for publication; no business formula changes | Pending client approval |
| 1.3 Draft | 18 December 2026 | Recorded BRD thresholds with source limitation; channel-specific procurement statistics; current team context | Pending client approval |
| 1.4 Draft | 18 December 2026 | Applied 3:27 PM client instructions: pre-rejection original-rate comparison, confirmed gross-lot denominator and complete audit fields | Pending client approval |

## Week 3 reporting addendum — 30 December 2026

### BR-023 — Export reporting denominator (DL-027)

The Task 3 brief records Prashant Mahajan's final confirmation of 22 December
2026, 12:53 AM: primary export reporting remains per kilogram bought; export
value per carton is a clearly labelled secondary view. This evidence is supplied
by the contributor's task brief; the original correspondence/template is not
independently available in this checkout. It does not imply overall design approval
or approval of a member-wise yearly AGM statement.

For the implemented review slice, primary export value per kg bought = accepted
export revenue / verified bought kg, with salvage separate. Never substitute
accepted/sold kg for bought kg. Sum revenue and its matched bought denominator
before division. Missing/nonpositive bought kg yields NULL. The secondary standard
carton sold measure uses accepted export revenue / (accepted kg /13). Its exact
Board-template mapping and the choice to exclude salvage from the primary export
revenue numerator are explicit review-slice interpretations under DL-028; no
independent original-BRD verification is claimed. Raver maximum original-rate
comparison under BR-022 remains unchanged and precedes rejection and realisation.

The synthetic-tested SQL implementation, coverage, field dependencies and remaining
gates are documented in [WEEK3_ANALYTICAL_TABLES](WEEK3_ANALYTICAL_TABLES.md) and
[ANALYTICAL_MEASURES](ANALYTICAL_MEASURES.md). Earlier Week 1 statements describe
that historical documentation contribution; this addendum does not certify
production data or supersede unresolved original-BRD/approval requirements.
