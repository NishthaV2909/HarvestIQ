# Canonical analytical measures

Version week3-v1 · 30 December 2026 · INR and kg unless stated otherwise.

Every formula has one SQL owner below. Downstream views select these columns;
summaries recombine their canonical numerators/denominators over the same eligible
subset. They never average row rates. `NULL` propagates through required arithmetic;
zero denominators return NULL through `nullif`. Missing inputs are never zero-filled.
All amount totals require a coverage label when any contributing row is missing.
Positive amounts are receipts/cost magnitudes except signed gaps, balances and margin.
The business authority remains [BUSINESS_RULES](BUSINESS_RULES.md).

| Measure / business meaning | Canonical SQL owner | Formula, numerator / denominator | Unit / sign | Aggregation | Missingness / rule |
|---|---|---|---|---|---|
| Standard quantity | 01: `kg_factor`, `transaction_outcomes.quantity_kg` | QTY × unit kg weight; numerator quantity×factor, denominator 1 | kg, positive | Sum eligible event quantities within activity | Missing/nonpositive → quarantine; original QTY/UNIT retained; BR-002 |
| Standard transaction price | 01: `price_kg`, `rate_inr_kg` | RATE / explicit kg weight, else recorded Q1 threshold weight | INR/kg, positive | Sum gross value / sum priced kg, same subset | Missing rate → NULL/coverage; invalid supplied rate → quarantine; BR-001, DL-001 pending BRD verification |
| Procurement benchmark | 02: `v_transaction_benchmarks.procurement_benchmark_price` | Selected modal for Export/Local A; minimum for Local B | INR/kg | Benchmark quantity-weighted on matched purchase kg only | Raver primary; authorised same-day Jalgaon only without any Raver data; NULL/flag otherwise; BR-012, DL-024 |
| Export benchmark | 02: `export_benchmark_price` | Same-day comparable Raver maximum / source price-unit kg weight | INR/kg | Compare matched original export rates with bought-kg weights | NULL/flag without valid Raver; no fallback; BR-018/022, DL-026 |
| Procurement price gap | 03: `v_procurement.procurement_price_gap` | Purchase rate − procurement benchmark; denominator 1 | INR/kg; positive = paid above reference | Sum(gap×matched kg)/sum(matched kg) | Either missing → NULL; BR-013 |
| Export price gap | 04: `v_export.export_price_gap` | Original export rate − Raver maximum; denominator 1 | INR/kg; positive = sale above reference | Sum(gap×matched bought kg)/sum(matched bought kg) | Never adjusted by rejection, local recovery, costs or procurement; NULL without either rate; BR-022, DL-022 formula verification pending |
| Gross transaction value | 01: `fact_transaction.gross_transaction_value` | Event quantity_kg × rate_inr_kg; denominator 1 | INR, positive | Sum unique rows within one activity | Missing rate → NULL. It is a computed control, not source AMOUNT or accepted export realisation; BR-003/019 |
| Rejected quantity | 01: `rejection_kg`, `rejected_kg` | Explicit units first; unitless ≤20 → (value/100)×gross received; >20 → kg | kg, nonnegative | Sum disjoint lot allocations | Missing rejection → NULL; impossible/contradictory → quarantine; BR-020, DL-017 gross-lot assumption confirmed |
| Accepted quantity | 01: `fact_transaction.accepted_kg` | Gross received kg − rejected kg; denominator 1 | kg, nonnegative | Sum disjoint lots | Missing operand → NULL; other dispositions unsupported; BR-005 |
| Accepted export revenue | 04: `v_export.accepted_export_revenue` | Accepted kg × original export rate; denominator 1 | INR, positive | Sum unique verified export lot allocations | Requires lot_allocation_id and both operands; excludes salvage; BR-008 |
| Primary export value per kg bought | 04: `export_value_per_kg_bought` | Numerator accepted export revenue; denominator bought kg | INR/kg bought, nonnegative | Sum covered accepted export revenue / sum same covered bought kg (`v_export_daily`) | Missing/zero bought kg or revenue → NULL. Never sold/accepted kg denominator. Salvage excluded and separately labelled; BR-023, DL-027 |
| Secondary export value per standard carton | 04: `secondary_export_value_per_standard_carton` | Numerator accepted export revenue; denominator accepted sale kg /13 | INR/13 kg standard carton sold | Sum covered revenue / sum same covered standard cartons; never row average | Missing/zero accepted kg or revenue → NULL; secondary view only; original physical carton counts/weights unverified; BR-023, DL-028 |
| Packhouse cost | 01: `fact_transaction.packhouse_cost` | Verified processed kg ×3; denominator 1 | INR, cost magnitude | Sum disjoint processing allocations once | Requires verified lot ID and processed kg; NULL not zero when unknown; includes rejected processed fruit; BR-006 |
| Estimated salvage revenue | 04: `v_export.salvage_revenue` | Rejected kg × valid same-day matching Local B INR/kg; denominator 1 | INR, nonnegative receipt | Sum unique unrecorded recovery allocations | Requires verified lot ID; zero rejected →0 without Local B; otherwise missing price →NULL; actual-recorded recovery unsupported here; BR-007, DL-006 |
| Recorded-cost export margin | 04: `v_export.recorded_cost_margin` | Accepted export revenue + estimated salvage − allocated procurement cost − packhouse − other documented cost | INR, positive surplus / negative deficit | Sum only complete, disjoint matched cohorts; disclose coverage | Any component missing →NULL. Not complete net profit; no invented costs or local counterfactual; BR-009, DL-016 |
| Signed payment delay | 05: `v_payment.payment_delay_days` | Settlement date − contractual due date | Calendar days, negative early / positive late | Distribution of unique allocated settlements; no sum as a KPI | Either date absent →NULL; transaction date never substituted; BR-014 |
| Settled days overdue | 05: `settled_days_overdue` | max(0,signed delay), only with both dates | Calendar days, nonnegative | Distribution over known settled dates | Missing PAY_DATE does not imply unpaid; BR-014 |
| Recorded outstanding balance | 05: `outstanding_payment_amount` | Invoice amount − allocated cumulative paid amount | INR, signed; negative is credit/overpayment | Sum unique reviewed invoice allocations only | Missing either amount →NULL. No inferred zero payment or unpaid status; BR-014/019 |
| Source/outcome reconciliation | 06: `v_reconciliation.difference` | Manifest source rows − exclusive outcome rows | Rows, 0 required | Sum across manifest registers | Missing identity aborts build, not imputed as empty; BR-015 |
| Loaded reconciliation | 06: `loaded_difference` | Readback loaded rows − unchanged − corrected | Rows, 0 required | Sum across registers plus exact identity check | Must be zero; corrected rows counted once; BR-015/019 |

## Coverage and aggregation

`v_procurement_daily` owns total_kg, priced_kg, purchase_value, weighted_rate_kg,
benchmark_matched_kg and weighted_gap_kg. `v_export_daily` owns total_bought_kg,
covered_bought_kg, covered_export_revenue, export_value_per_kg_bought,
comparison_bought_kg and weighted_export_gap_kg. Empty covered subsets produce NULL,
not a false zero. Display row counts and null/missing flags too: total_bought_kg
cannot count unknown bought kg, so row_count matters alongside that total.

For weekly/monthly summaries, sum daily canonical value and eligible-kg numerators
and denominators; benchmark gap numerators can be recovered as weighted_gap × its
matched denominator, with NULL coverage respected. Financial subtotals require
complete-component row coverage; no combined margin summary is supplied that could
silently turn partial coverage into complete profit.

## Precision and pending measures

Raw numeric strings are preserved. `number` uses DECIMAL(24,8) for input conversion;
more than eight input decimal places reject the build instead of silently rounding;
values outside the representable magnitude become invalid. DuckDB division returns
DOUBLE; normalised prices, rejections involving percentages, products using those
prices and derived ratios can therefore contain binary rounding. Display currency
rounded to 2 decimals only. Control reconciliation compares unchanged before/after
join sums exactly; no business reconciliation tolerance is introduced. Tests use
approximate comparisons for mathematically fractional results, not as an approved
client financial tolerance. Production financial precision/rounding must be agreed
and verified against raw source precision before acceptance. Do not treat this slice
as an exact-decimal accounting ledger.

Unavailable without further approved inputs/definitions: actual/partial recovery
allocations, contractual unpaid ageing, batch losses, local-route and incremental
margins, complete net profit, invoice/payment bridges, arrivals quantities, actual
carton counts, physical carton weights, combined all-route totals and AGM annual
statements. These are not fabricated from transaction dates, local benchmarks,
zero costs, accepted kg or repeated transaction numbers.
