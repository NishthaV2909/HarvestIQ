# Analytical data dictionary

Version week3-v1 · synthetic-reviewed contract, not a discovered client clean schema.

## Actual source evidence and mapping boundary

`validation.py` documents the raw columns:
`TXN_NO, TXN_DATE, TYPE, PARTY_CODE, PARTY_NAME, MOBILE, VILLAGE, VARIETY,
GRADE, QTY, UNIT, RATE, AMOUNT, MARKET, PAY_DATE, REMARKS, REJECT_KG, CONTAINER`.
`raw_load.py` stores them as VARCHAR; validation parses dates/numerics for checks.
No validated typed Parquet schema or raw records were available for fresh profiling.

| Observed raw field | Analytical input / treatment |
|---|---|
| TXN_DATE | Same spelling; adapter must supply reviewed ISO YYYY-MM-DD |
| QTY, UNIT | Same spellings; raw numeric quantity and source unit; converted once |
| RATE | Same spelling; raw numeric rate; never use UNIT as an inferred rate unit |
| VARIETY | Same spelling; reviewed G-9/Jain G-9 slice, original preserved |
| REJECT_KG | Same spelling; decimal or trailing `%`; gross lot and explicit unit extensions required where applicable |
| PAY_DATE | Same spelling; adapter normalises to ISO, not a substitute due date |
| TYPE, GRADE | Source mapping pending; adapter must explicitly supply activity/channel and certify comparable market grade |
| PARTY_CODE | Verified private mapping through FarmerCodes → farmer_code; raw code never accepted |
| TXN_NO | Not accepted; not globally unique and not duplicate evidence by itself |
| AMOUNT | Not accepted as invoice or allocated cost without source evidence; computed gross value is distinct |
| MARKET | Not trusted as an export comparison source; benchmark selection is SQL-controlled |
| PARTY_NAME, MOBILE, VILLAGE, REMARKS, CONTAINER | Excluded; unknown input columns cause explicit build rejection |

Lower-case extensions below are an explicit **proposed adapter contract** under
DL-023/028. They must not be relabelled as verified register columns.
Only JSON lists or Parquet are accepted. Null/empty optional cells become SQL NULL.
Unknown headers, unreviewed categories and arbitrary text reject the build.
Numeric lexical inputs are plain signed decimal strings/numbers, not currency text,
commas, scientific notation, NaN or infinity. See precision limits in the measures
reference. No raw client CSV is loaded by this runner.

## Transaction input fields

`TRANSACTION_COLUMNS` in `build_analytics.py` is the executable column allowlist.
All staging fields are VARCHAR except `record_no INTEGER`. Original lexical numeric
values remain strings for traceability and TRY_CAST validation.

| Fields | Requiredness / domain / meaning |
|---|---|
| register, file_id, record_no | Required on every outcome including quarantine. R01–R12, 64 lowercase hex immutable source SHA-256, positive integer logical record position before filtering |
| state, reason | Upstream final decision. state unchanged/corrected/quarantined. reason as_received/validated or duplicate/test_row/invalid_value/unresolved/missing_required. Corrected details and all original rule references remain in private upstream Outcome audit |
| duplicate_key | Opaque D +1–12 digits; required for loading; upstream full-raw-row equivalence class including singleton classes. All unresolved eligible repeated groups held; upstream-quarantined copies do not block a reviewed original. Group assignment must be stable within one snapshot; no public raw-row hash |
| farmer_code | Required for loading: existing FarmerCodes F_ +64 lowercase hex. No names or raw PARTY_CODE |
| activity | procurement, export_sale or local_sale, explicitly reviewed mapping; required for loading |
| channel | Export, Local A or Local B; export_sale must be Export, local_sale must be local channel |
| TXN_DATE, QTY, UNIT, VARIETY | Required for loading; ISO date, positive quantity, documented units, reviewed G-9 variety slice |
| RATE, rate_unit | Optional price, explicit rate-unit evidence kg/carton/quintal. Null rate retained with missing-rate flag; null unit invokes recorded Q1 threshold interpretation |
| REJECT_KG, rejection_unit | Optional raw rejection; unit kg/%/percent/carton/quintal. Null unit permits confirmed threshold or explicit percent suffix. Contradictory percent suffix/unit held |
| lot_allocation_id | Optional L +1–12 digits, unique per verified disjoint export lot allocation. Required for financial realisation/packhouse/salvage; not needed for original-rate benchmark |
| gross_quantity_kg | Gross received kg for that exact lot; positive when rejection exists; percentage denominator |
| bought_quantity_kg | Independently verified input kg bought for that allocation, primary financial ratio denominator; zero gives unavailable ratio |
| processed_quantity_kg | Verified packhouse processed kg, nonnegative and ≤ supplied gross; never silently replace with bought or accepted kg |
| local_b_rate_kg | Valid same-day, same-grade Local B recovery price; positive if supplied; supports only estimated otherwise unrecorded recovery |
| allocated_procurement_cost | Documented INR procurement cost of the entire allocated input, including rejection; no same-date inferred purchase join |
| other_documented_cost | Documented INR additional export cost; explicit evidenced zero allowed, absent stays NULL |
| due_date | Optional contractual ISO due date from verified source evidence, no inferred credit terms |
| PAY_DATE | Optional ISO settlement date; null is unknown, not confirmed unpaid |
| invoice_amount, paid_amount | Optional documented INR invoice and cumulative payment allocations on unique invoice grain; nonnegative components, signed balance may show credit |

Lot extensions are supported only on export_sale allocations in this slice.
Split/many-to-many processing, sale or payment relationships must be resolved in a
reviewed upstream adapter, with independent mass/value controls. No arbitrary join
from dates or farmer code can establish these relationships. If full actual salvage
sales exist, withhold the estimate and route margin pending an approved actual
allocation adapter; no source fields to prove that linkage were available here.

## Independent source manifest

Manifest JSON object, example entirely synthetic:

```json
{"R01":{"file_id":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb","rows":1}}
```

`rows` is the independently checked logical source row count, not the count after
filtering. Every integer position 1..rows must occur exactly once with that digest.
Include every received register, including explicit zero-row registers; twelve-file
acceptance requires all twelve independently verified entries. File names and
source-to-register mapping remain private upstream.

## Market input contract

No Agmarknet schema was supplied. These names are an adapter output, **not a claim
about a downloaded provider schema**. Map a genuine authorised acquisition into
this contract only after inspecting its actual fields, variety/grade grain and units.

| Fields | Domain and meaning |
|---|---|
| observation_id | Required unique opaque M +1–12 digits; duplicate identifier rejects whole build |
| price_date | ISO daily observation date, not acquisition date |
| market | Raver or Jalgaon; original provider spelling/mapping audit retained upstream |
| variety | G-9 or Jain G-9 only in current reviewed slice; canonical G-9; grade comparability certified upstream |
| commodity, state | Banana, Maharashtra; missing values produce market quarantine |
| minimum, modal, maximum | Original positive numeric prices, minimum≤modal≤maximum; source values retained |
| price_unit | Explicit kg or quintal; no rate-threshold inference for market prices |
| source | Agmarknet, CEDA, data.gov.in or synthetic (tests only); original download URL/filter/checksum retained privately upstream |
| acquired_date | ISO acquisition date; required provenance, distinct from observation date |

Market staging fields are all VARCHAR. Key duplicate detection uses observation
date/market/canonical variety/commodity/state, independent of source/provider.
Multiple sources cannot silently create competing benchmarks. Date strings must
be canonical ISO; comparable multiple grades need an approved grain extension.
No arrivals data is invented or converted from price units.

## Relations, grains and keys

| Relation | Grain / key / use |
|---|---|
| input_transactions | Every reviewed source outcome; selected lexical inputs only; private staging |
| input_markets | Every supplied observation; private original price staging |
| source_manifest | One register; PK register; file digest and expected rows |
| build_metadata | One snapshot; rule_version and combined SQL sha256 |
| transaction_outcomes | One source row including quarantines, raw selected fields, derived conversions, exclusive final state and quarantine reason |
| market_outcomes | One market observation including invalid/duplicate records; original and normalised prices plus quarantine reason |
| fact_transaction | One analytically loaded source event; PK transaction_id = register:file_id:record_no. No business TXN_NO inference |
| fact_market_daily | One unambiguous valid daily market/variety; PK market_date,market,variety (Banana/Maharashtra fixed by contract) |
| dim_farmer | One coded farmer; PK farmer_code; no mapping or identifying attributes |
| dim_date | One calendar day between min/max supplied event, market, due and payment dates; PK date_key; includes intervening days |
| dim_market | One permitted benchmark market; PK market |
| dim_variety | One canonical transaction variety; PK variety; review slice currently G-9 |
| dim_channel | One of Export/Local A/Local B; PK channel |
| v_transaction_benchmarks | Exactly one row per fact_transaction; all fact columns plus selected benchmarks/market/statistic provenance and missing flags |
| v_procurement | Procurement subset plus canonical purchase gap |
| v_procurement_daily | Date/channel/variety aggregate with eligible kg, values, weighted price/gap and coverage |
| v_export | Export-sale subset plus original-rate comparison, separate realisation/salvage/margin and availability reason |
| v_export_daily | Date/variety aggregate; canonical bought-kg primary reporting with covered numerator/denominator |
| v_export_carton_secondary | Export transaction/date/channel, accepted revenue, standard cartons sold and labelled secondary carton price |
| v_payment | One loaded event, unique invoice allocation precondition; actual due/paid dates, amount allocations, delay and missing flags |
| v_data_quality | Private source identity, upstream state/reason, final outcome/reason and missing rate/due-date indicators |
| v_market_quality | Observation identity and market quarantine reason |
| v_reconciliation | One manifest register/version, outcome and readback counts plus two required-zero differences |

Fact farmer/date/channel/variety relationships are many-to-one. Unique dimension
keys and explicit relationship readback checks protect them; foreign-key constraints
are not declared on CTAS facts. Market/day keys are enforced in DuckDB, with
presence taken from all observations and selection from valid fact rows only.
Market variety-to-dim_variety is not enforced: market-only dates/varieties may
precede transaction coverage; current contract supports only canonical G-9.
Private audit and source-manifest tables must not be exposed as public reports.

## Actual core storage types

The table below is generated from a successful synthetic database's DuckDB catalog.
Original numeric/unit fields are VARCHAR, typed dates are DATE, conversions use the
SQL engine types shown. NULL in a measure retains unavailable meaning even when
its dimension/identity columns are populated. Primary-key columns are NOT NULL.

| Table | Column | Actual DuckDB type |
|---|---|---|
| build_metadata | rule_version | VARCHAR |
| build_metadata | sql_sha256 | VARCHAR |
| dim_channel | channel | VARCHAR |
| dim_date | date_key | DATE |
| dim_date | year | BIGINT |
| dim_date | month | BIGINT |
| dim_date | day | BIGINT |
| dim_farmer | farmer_code | VARCHAR |
| dim_market | market | VARCHAR |
| dim_variety | variety | VARCHAR |
| fact_market_daily | observation_id | VARCHAR |
| fact_market_daily | market_date | DATE |
| fact_market_daily | market | VARCHAR |
| fact_market_daily | variety | VARCHAR |
| fact_market_daily | minimum_kg | DOUBLE |
| fact_market_daily | modal_kg | DOUBLE |
| fact_market_daily | maximum_kg | DOUBLE |
| fact_market_daily | source | VARCHAR |
| fact_market_daily | acquired_date | DATE |
| fact_market_daily | original_minimum | VARCHAR |
| fact_market_daily | original_modal | VARCHAR |
| fact_market_daily | original_maximum | VARCHAR |
| fact_market_daily | original_price_unit | VARCHAR |
| fact_transaction | transaction_id | VARCHAR |
| fact_transaction | register | VARCHAR |
| fact_transaction | file_id | VARCHAR |
| fact_transaction | record_no | INTEGER |
| fact_transaction | farmer_code | VARCHAR |
| fact_transaction | transaction_date | DATE |
| fact_transaction | activity | VARCHAR |
| fact_transaction | channel | VARCHAR |
| fact_transaction | variety | VARCHAR |
| fact_transaction | lot_allocation_id | VARCHAR |
| fact_transaction | original_variety | VARCHAR |
| fact_transaction | original_quantity | VARCHAR |
| fact_transaction | original_unit | VARCHAR |
| fact_transaction | original_rate | VARCHAR |
| fact_transaction | rate_unit | VARCHAR |
| fact_transaction | original_rejection | VARCHAR |
| fact_transaction | rejection_unit | VARCHAR |
| fact_transaction | quantity_kg | DECIMAL(34,8) |
| fact_transaction | rate_inr_kg | DOUBLE |
| fact_transaction | gross_transaction_value | DOUBLE |
| fact_transaction | gross_quantity_kg | DECIMAL(24,8) |
| fact_transaction | bought_quantity_kg | DECIMAL(24,8) |
| fact_transaction | processed_quantity_kg | DECIMAL(24,8) |
| fact_transaction | rejected_kg | DOUBLE |
| fact_transaction | accepted_kg | DOUBLE |
| fact_transaction | packhouse_cost | DECIMAL(34,8) |
| fact_transaction | local_b_rate_kg | DECIMAL(24,8) |
| fact_transaction | allocated_procurement_cost | DECIMAL(24,8) |
| fact_transaction | other_documented_cost | DECIMAL(24,8) |
| fact_transaction | due_date | DATE |
| fact_transaction | payment_date | DATE |
| fact_transaction | invoice_amount | DECIMAL(24,8) |
| fact_transaction | paid_amount | DECIMAL(24,8) |
| source_manifest | register | VARCHAR |
| source_manifest | file_id | VARCHAR |
| source_manifest | source_rows | BIGINT |
