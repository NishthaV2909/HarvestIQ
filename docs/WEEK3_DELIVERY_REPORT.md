# Week 3 Task 3 delivery report

Hasibur Rahman · LogicVeda HarvestIQ · 30 December 2026.

**Delivery: synthetic-tested implementation ready for teammate review; full
real-data acceptance remains pending.** No client register, farmer mapping,
credential, generated database or virtual environment is included in this change.

## Repository and submission

- Repository: https://github.com/NishthaV2909/HarvestIQ
- Branch: `feature/hasibur-week3-analytics`, based on fetched main `3a5fdc0`.
- Original checkout and existing untracked work preserved. Implementation resides
  in a separate worktree; no reset, overwrite, force-push or merge is authorised.
- Requested commit message: `feat: implement Week 3 DuckDB analytical tables and canonical business measures`.
- PR title: `Week 3 Task 3 — DuckDB Analytical Tables and Canonical SQL Measures`.
- Exact commit/PR URL and push verification are supplied in the delivery response
  after submission. This report does not predict a commit hash or PR number.
- PR review is required; merging documentation or code is not client design approval.

## Files created and modified

Created:

- `build_analytics.py`: strict reviewed input contract, manifest identities,
  atomic snapshot runner, SQL inventory/checksum, storage/relationship/join checks.
- `sql/01_create_tables.sql`: canonical conversion macros, transaction ledger/fact,
  coded farmer, date, market, variety and channel dimensions.
- `sql/02_market_benchmarks.sql`: market ledger/fact and safeguarded selection.
- `sql/03_procurement_views.sql`: purchase price gap and weighted daily summaries.
- `sql/04_export_views.sql`: original-rate Raver comparison, financial realisation,
  secondary carton view and primary bought-kg daily reporting.
- `sql/05_payment_views.sql`: contractual delay and recorded outstanding balance.
- `sql/06_data_quality_views.sql`: private quality and source reconciliation.
- `tests/test_analytical_tables.py`: 96 synthetic test cases, including CLI/Parquet.
- `docs/WEEK3_ANALYTICAL_TABLES.md`: architecture, operation, quality and handoff.
- `docs/ANALYTICAL_DATA_DICTIONARY.md`: actual observed raw schema versus proposed
  adapter, fact/dimension/view grains, keys and catalog-derived core storage types.
- `docs/ANALYTICAL_MEASURES.md`: canonical SQL owners, formulas, units, signs,
  aggregation, numerators/denominators, missingness and rule references.
- `docs/WEEK3_DELIVERY_REPORT.md`: this report, mentor update and viva preparation.

Modified:

- `.gitignore`: local analytical DBs, temporary snapshots and private exports.
- `README.md`: links to the Week 3 implementation and evidence.
- `docs/BUSINESS_RULES.md`: narrow BR-023 reporting addendum.
- `docs/DECISION_LOG.md`: DL-027 evidence and DL-028 explicit implementation assumptions.
- `docs/DESIGN_DOCUMENT.md`: narrow Week 3 implementation/status addendum.

Existing Week 2 ingestion, validation, duplicate detection, standardisation,
reconciliation, fixtures, reports and dependency declarations remain unchanged.

## Implemented analytical entities and measures

Facts: `fact_transaction`, `fact_market_daily`. Dimensions: `dim_farmer`,
`dim_date`, `dim_market`, `dim_variety`, `dim_channel`. Supporting tables:
`input_transactions`, `input_markets`, `source_manifest`, `build_metadata`,
`transaction_outcomes`, `market_outcomes`.

Views: `v_transaction_benchmarks`, `v_procurement`, `v_procurement_daily`,
`v_export`, `v_export_daily`, `v_export_carton_secondary`, `v_payment`,
`v_data_quality`, `v_market_quality`, `v_reconciliation`.

Canonical measures include kg, INR/kg, gross transaction value, channel-specific
procurement reference/gap, original-rate export reference/gap, rejected/accepted
kg, accepted export revenue, primary revenue per bought kg, secondary revenue per
standard carton sold, processed-kg packhouse cost, estimated otherwise-unrecorded
salvage, recorded-cost export margin, signed contractual delay, settled days overdue,
recorded invoice balance and reconciliation differences. Definitions and coverage
are in [ANALYTICAL_MEASURES](ANALYTICAL_MEASURES.md); downstream dashboards must
consume those definitions, not reproduce formulas independently.

## Client-rule implementation

Export original rate compares only to same-day valid comparable Raver maximum,
before rejection; no procurement/Jalgaon comparison fields are populated on export
sale rows. Export benchmark is independent of salvage, rejection and processing
costs. Missing benchmarks are explicit NULL/flags.

Procurement Export/Local A use Raver modal; Local B uses Raver minimum. Same-day
Jalgaon preserves that statistic only if no Raver observation exists that day.
Invalid/duplicate/incomparable Raver data blocks fallback rather than authorising it.

Explicit rejection units precede the inclusive unitless ≤20% / >20kg rule.
Percentage denominator is gross received kg, confirmed 18 December at 3:27 PM.
Standard carton=13kg, quintal=100kg. Jain G-9→G-9 retains original spelling.
Packhouse=₹3×verified processed kg, never automatically bought or accepted kg.

Primary export realisation divides accepted export revenue by **bought kg**;
standard-carton sold value is secondary. The 22 December, 12:53 AM agreement is
recorded from the supplied Task 3 brief, without claiming independent inspection of
original correspondence. Excluding salvage from that numerator and the precise
secondary carton display are explicit review assumptions pending original-template
verification. Rate thresholds come from CLIENT_QUESTIONS Q1; original-BRD
verification is unavailable. No AGM annual statement is approved or implemented.

## Exact execution commands

From the branch's repository root, with an approved active virtual environment:

```sh
python -m pip install -r requirements.txt
python build_analytics.py --transactions /private/approved/transactions.parquet --markets /private/approved/markets.parquet --manifest /private/approved/manifest.json --output /private/approved/analytics.duckdb
python -m pytest -q -p no:cacheprovider
```

Replace example paths with reviewed private adapter exports; no such client exports
are supplied by this change. JSON row-list input is also supported. For this delivery,
the exact verification invocation used the existing environment:

```sh
/Users/hasiburrahman/HarvestIQ/.venv/bin/python -m pytest -q -p no:cacheprovider
```

## Automated evidence and requirement coverage

Final implementation suite: **161 passed, 0 failed** in **7.01 seconds**.
This comprises **65 existing regression cases +96 new analytical cases**.
Environment: Python **3.9.6**, DuckDB **1.4.5**. The requested Python 3.13.2
execution remains pending; no claim of target-environment validation is made.
The suite executes real temporary DuckDB files, real SQL and the Parquet/CLI path.

| Requested cases | Test evidence in test_analytical_tables.py |
|---|---|
| 1–2 Schema / valid ingestion | schema_and_valid_ingestion, relationship_keys_and_dense_dates |
| 3 Duplicate transactions | duplicate_transaction_groups_quarantine_all_and_preserve_review, missing_duplicate_assessment_held_for_review, equal_economics_are_not_automatically_duplicates |
| 4–5 Duplicate market / no row multiplication | duplicate_market_no_multiplication_or_fallback, distinct_market_days_never_multiply_transactions, duplicate_market_identity_fails_explicitly |
| 6–8 Raver modal/modal/minimum | channel_procurement_reference (3 channels) |
| 9 Jalgaon procurement fallback | procurement_jalgaon_fallback (same 3 statistics), raver_incomplete_variety_blocks_fallback |
| 10–12 Raver-only export / before rejection | export_no_fallback, export_benchmark_precedes_rejection, export_sale_never_exposes_procurement_comparison |
| 13–16 Inclusive 20 / >20 / explicit units / gross denominator | rejection_rules and invalid_records_remain_in_outcomes; gross1000 vs processed950 distinguishes denominator |
| 17–18 Carton/quintal | quantity_units and rate_thresholds_transcribed_not_brd_verified |
| 19–20 Bought-kg primary / carton secondary | export_financial_sequence_and_packhouse_basis, primary_export_aggregation_is_weighted_by_bought_quantity |
| 21 Packhouse | export_financial_sequence_and_packhouse_basis (950 processed×3=2850) |
| 22 Salvage without double-counting | export_financial_sequence_and_packhouse_basis, zero_rejection_needs_no_salvage_price, duplicate_lot_allocation_prevents_double_counting, unlinked_sale_keeps_benchmark_but_no_financial_realisation. Actual recovery source matching remains unsupported/pending |
| 23–24 Payments / absent dates | payment_due_date_not_transaction_date, missing_due_date_and_amount_not_zero |
| 25 Missing market | missing_invalid_market_prices, export_no_fallback |
| 26 Invalid quantities / zero denominators | invalid_records_remain_in_outcomes, missing_financial_fields_are_unavailable, processed_quantity_cannot_exceed_gross, excess_input_precision_is_not_silently_rounded |
| 27 Variety | variety_original_preserved |
| 28 Privacy | privacy_rejection_fixed_errors, no_raw_identity_columns_in_any_relation, output_permissions |
| 29 Reconciliation | exact_manifest_identity_not_just_counts, mixed_exclusive_row_outcomes, empty_manifest_declared_register |
| 30 Repeatability | twelve_synthetic_registers_and_repeatable_build, atomic_failed_build_preserves_previous_output |

Additional tests cover missing-cost NULLs, explicit rates overriding thresholds,
weighted prices with missing-price coverage, upstream test quarantine, actual
database types, SQL version metadata and private temporary-directory cleanup.

## Synthetic versus actual data and reconciliation

| Evidence | Result |
|---|---|
| Twelve synthetic register codes, one row each, two builds | 12 source =12 unchanged +0 corrected +0 quarantined; 12 loaded; all source and loaded differences zero; repeat relational outcomes identical |
| Mixed synthetic source | 3 source =1 unchanged +1 corrected +1 quarantined; 2 loaded; both differences zero |
| Two duplicate-candidate rows | Both retained in ledger and held; 0 loaded, no silent first-row selection |
| Ambiguous market observations | Every observation retained; comparison unavailable; no multiplied transactions |
| Join controls | Exact row/quantity/computed-value totals preserved before/after benchmark joins |
| Actual twelve monthly registers | Not available here; **not tested** by this contribution |
| Genuine Agmarknet observations | Not available here; **not acquired or tested** |
| Earlier Week 2 team reports | 3,691 raw rows/216 checks/117 review candidates are prior-team evidence only, not Task 3 analytical validation |

## Privacy, hygiene and known dependencies

Analytical input/output schemas exclude names, telephone numbers, village,
source PARTY_CODE, TXN_NO, remarks and container fields. Only existing coded
farmer identifiers are accepted. Tests use synthetic hex codes and nonpersonal
sentinels. CLI emits aggregate counts/fixed errors only. Original selected
quantities/rates/units/variety are retained; private raw identity maps are not read.
Database snapshots remain confidential mode-0600 files and are ignored by Git.
Publication review must still consider private source provenance and small groups.

Dependencies blocking full acceptance: reviewed raw→adapter mapping, secure
register access and source profiling, all twelve independent manifest entries,
resolved duplicate/test review, farmer persistence verification, comparable grade
mapping, actual-recovery and payment allocation bridges, verified processing/lot
costs, genuine market provenance and coverage, original BRD thresholds/template,
financial precision review, target Python execution and client design/first-slice
approval. Current numeric contract permits at most eight input decimal places;
DuckDB division produces DOUBLE. This is not an exact accounting ledger.

Only estimated otherwise-unrecorded recovery is supported; no claim is made that
unlinked actual recovery can be detected without a reviewed upstream relationship.
Withhold estimates and complete margins if actual sales exist pending allocation.
No fabricated net profit, unpaid ageing, local counterfactual, arrivals, annual AGM
functionality or additional source fields are supplied.

## Task 4 / Week 4 handoff

Task 4 should supply/validate genuine market observations and any agreed adapter
integration under its assigned scope. Resolve source/channel/grade and lot/recovery
allocation evidence with the team before scaling. Confirm original Board template
and approved precision. Run the complete suite under Python 3.13.2, then separately
record real-data first-slice and twelve-register integration outcomes.

Week 4 dashboard work should open snapshots read-only, consume canonical views,
reopen after refresh, expose coverage/NULL reasons and fallback flags, and retain
bought-kg primary/secondary-carton labels. Select hosting/connector/access controls
through team review. Do not add forecasting or expand AGM scope without approval.

## Mentor update

I implemented the Week 3 Task 3 DuckDB review slice with documented SQL facts,
coded dimensions, canonical procurement/export/payment measures and reconciliation
views. All 161 automated tests pass, including 65 existing tests and 96 new
synthetic cases. Raver-only pre-rejection export benchmarking, channel-specific
procurement fallback and bought-kg primary reporting are covered. Real-register
and genuine-market integration remain pending because reviewed private inputs and
source mappings are unavailable in this checkout. I have documented these limits,
original-BRD/precision dependencies and the Week 4 integration contract for review.

## Ten technical presentation and viva questions

1. **What is the transaction fact grain?** One analytically loaded immutable source
   row, keyed by register/file digest/logical position. Business transaction numbers
   are not assumed globally unique; lot economics require separate reviewed allocations.
2. **Why not deduplicate by TXN_NO?** Repeated numbers can be legitimate. Upstream
   assesses all 18 raw fields and provenance, exports opaque equivalence classes,
   and this layer holds all ambiguous repeated groups for review.
3. **How do market joins avoid multiplying facts?** The valid market fact enforces
   one row per date/market/canonical variety. Presence is deduplicated separately;
   joins include all comparable keys and before/after totals must match exactly.
4. **When may Jalgaon be used?** Procurement only, same day, only with no Raver
   observation, retaining modal for Export/Local A or minimum for Local B. It is
   never an export-sale fallback, even if Raver is invalid or absent.
5. **Does rejection alter the export benchmark gap?** No. Gap is original normalised
   export sale rate minus Raver maximum. Rejection changes subsequent accepted
   revenue and realisation, with salvage/costs kept separate.
6. **What does a unitless rejection of 20 mean?** 20% of gross received lot kg;
   20.01 means 20.01kg. Explicit valid units win, and impossible values are held.
7. **Why divide export realisation by bought kg?** The reported 22 December
   agreement keeps all bought input in the primary denominator, including rejected
   input. Accepted/sold kg cannot replace it. Carton value remains secondary.
8. **Why are some measures NULL?** Required inputs or approved mappings are absent.
   Zero would assert a known value. Due dates cannot be invented from transaction
   dates, and absent processing eligibility cannot imply zero packhouse expense.
9. **How are SQL definitions kept consistent?** Conversion macros and one canonical
   owner per measure feed reusable views. Reports consume those columns and sum
   matched numerators/denominators; they do not average row or daily rates.
10. **What do the passing tests prove, and what remains open?** They prove synthetic
    rules, schema, SQL execution, privacy boundaries, reconciliation and repeatability
    under Python 3.9.6/DuckDB 1.4.5. They do not establish real twelve-register
    validation, genuine market coverage, original-BRD verification, target Python
    compatibility or client design approval.
