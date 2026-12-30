# Week 3 Task 3 — DuckDB analytical layer

Contributor: Hasibur Rahman · 30 December 2026 · Phase 1, LogicVeda HarvestIQ.

**Status: implemented and tested with synthetic fixtures; production acceptance pending.**
This contribution implements the authorised Task 3 review slice. It does not
establish client design approval, a real-data first-slice review, or approval of
an AGM member-wise yearly statement. No AGM report is implemented.

## Repository inspection and evidence

The branch starts at freshly fetched `origin/main` commit `3a5fdc0`. Week 2
reconciliation (`f548423`, merged through PR #4) and standardisation/privacy
(`b48794f`, merged through PR #5) are present. The original checkout's branch and
untracked fixtures were preserved using an isolated worktree. No teammate module
was changed. No earlier analytical SQL implementation was found.

Inspected: README, requirements, design, business rules, decision log, client
questions, source inventory, all Week 2 handoff documents, ingestion,
validation/rules, duplicate detection, reconciliation, standardisation and tests.
`validation.py` defines the actual 18 raw column names; `raw_load.py` stores them
as VARCHAR with source filename/logical record number. The new contract uses only
selected raw spellings and explicit adapter extensions; it does not claim these
extensions exist in the registers.

The team's committed Week 2 reports describe 12 registers, 3,691 raw rows,
216 passing column checks and 117 pending review candidates. Those are prior-team
results, **not fresh validation by this task**. No raw register, cleaned transaction
export, raw DuckDB database, verified Agmarknet dataset, original BRD or Board
Summary template was available in the inspected checkouts. No market download
or confidential register processing was performed.

## Architecture and data flow

```mermaid
flowchart LR
  R[Private immutable registers] --> W[Existing Week 2 validation and coding]
  W --> A[Reviewed adapter: mapping and disjoint allocations]
  M[Verified Agmarknet observations] --> A
  A --> I[Allowlisted JSON or Parquet plus independent manifest]
  I --> S[Private staging and exclusive row outcomes]
  S --> F[Transaction and daily market facts; dimensions]
  F --> V[Canonical SQL measures and coverage views]
  S --> Q[Private quality and reconciliation views]
  V --> D[Week 4 read-only dashboard integration]
```

The adapter is a required future integration dependency. There is deliberately no
reader for raw registers: names, telephone numbers, village, remarks, container,
source party code and business transaction numbers never enter this database.
Use `standardisation.FarmerCodes` upstream; do not publish its private mapping.

`build_analytics.py` validates the complete input contract and exact source
identities before creating staging tables in a mode-0700 temporary directory.
Six SQL scripts execute in filename order in one transaction. A complete new
snapshot replaces the destination atomically only after readback checks pass;
otherwise the previous snapshot survives. Successful database files are mode
0600. Run only one writer per destination; existing readers may retain the old
snapshot until reopened. Store the destination on controlled private local storage.

Identical inputs/rules reproduce relational results and totals, rather than a
promise of byte-identical DuckDB files. Source manifest includes immutable source
SHA-256 identifiers. `build_metadata` records rule version and combined SQL checksum;
retain the code commit and environment versions in private run records too.
No timestamp-dependent measure or append path is used.

## Installation and one-command rebuild

Use the team's approved virtual environment; Python 3.13.2 remains the target.
The available environment used for this delivery is Python 3.9.6, DuckDB 1.4.5.
Dependencies already declared in `requirements.txt` suffice; none were added.

```sh
python -m pip install -r requirements.txt
python build_analytics.py --transactions /private/approved/transactions.parquet --markets /private/approved/markets.parquet --manifest /private/approved/manifest.json --output /private/approved/analytics.duckdb
```

The second line is the single rebuild command after prerequisites are supplied.
Paths are examples to replace, not shipped files. Inputs may independently use
`.json` (a list of objects) or `.parquet`; the manifest is JSON. The CLI emits only
four aggregate row counts on success, a fixed message and exit 1 on failure.
It refuses an output path equal to an input path. Never enable traceback-local
capture around private API calls. Inputs and original files are not rewritten.

```sh
python -m pytest -q -p no:cacheprovider
```

All fixtures are generated in temporary directories from synthetic values. The
CLI/Parquet test exercises an actual database build, not a mocked SQL execution.
See [delivery report](WEEK3_DELIVERY_REPORT.md) for measured test results.

## SQL execution sequence and contracts

| Order | File | Responsibility |
|---|---|---|
| 1 | `sql/01_create_tables.sql` | Conversion macros, transaction outcomes, dimensions, transaction fact and canonical base measures |
| 2 | `sql/02_market_benchmarks.sql` | Market validation/deduplication, daily fact, unique benchmark joins |
| 3 | `sql/03_procurement_views.sql` | Procurement gap and weighted daily summaries |
| 4 | `sql/04_export_views.sql` | Original-rate export gap, separate financial realisation, secondary carton and weighted daily views |
| 5 | `sql/05_payment_views.sql` | Contractual due-date delay and recorded outstanding balance |
| 6 | `sql/06_data_quality_views.sql` | Exclusive outcome ledger, market issues and source reconciliation |

The runner creates allowlisted input tables, `source_manifest` and `build_metadata`
first. Execute through the runner, not by running these SQL scripts against an
unrelated existing database. No DuckDB extension or network access is needed.

See [data dictionary](ANALYTICAL_DATA_DICTIONARY.md) for field contracts, keys and
actual data types; [measure dictionary](ANALYTICAL_MEASURES.md) for the single SQL
owner of each formula. The adapter must pass raw QTY/RATE once; passing quantity_kg
back as QTY with a carton unit would apply conversion twice and violates the
contract. Existing Task 4's `analytical()` is a smaller API, not this whole contract.

## Market benchmark hierarchy and rule traceability

| Use | Statistic | Missing-data treatment | Rules |
|---|---|---|---|
| Export / Local A procurement | Raver modal | Jalgaon modal only with no Raver observation that day |
| Local B procurement | Raver minimum | Jalgaon minimum only with no Raver observation that day |
| Export sale | Same-day Raver maximum | NULL plus explicit flag; no fallback |

The first two rows implement BR-012/013, DL-024. The export row implements BR-022,
DL-018/022/026. Invalid or duplicate Raver observations still count as presence;
therefore they block Jalgaon fallback. All market observations are retained in
`market_outcomes`. Duplicate date/market/canonical-variety/commodity/state groups
are entirely held for review; the implementation never selects a convenient first
row or averages conflicting prices. The daily fact has a composite primary key;
joins include date, market and comparable variety. Market observations are limited
to Banana/Maharashtra and the reviewed G-9 synonym set in this review slice.
Other grades/varieties require a reviewed grain and contract extension.

BR-020 uses gross received kilograms for percentage rejection, confirmed on
18 December at 3:27 PM. The inclusive unitless threshold is 20; explicit valid
units win, and negative, contradictory or impossible values are held. BR-002
uses 13 kg/carton and 100 kg/quintal. BR-001 thresholds are transcribed from
CLIENT_QUESTIONS Q1: <50 kg; 50–600 inclusive carton; >600 quintal, with explicit
units taking precedence. **Original-BRD verification remains unavailable.**
BR-021 preserves Jain G-9 and canonicalises it to G-9. BR-006 uses processed kg,
not gross, bought or accepted kg. BR-007 salvage is separate from BR-022 export
comparison. BR-014 requires contractual due dates rather than invented credit terms.
BR-023 and DL-027 record the supplied 22 December, 12:53 AM reporting agreement.

## Quality, reconciliation and privacy

Every source logical position declared in the independent manifest must exist
exactly once, with the same register/file digest. Missing rows, repeated identities,
wrong versions and undeclared records abort before replacement. Empty declared
registers are supported; missing registers are not inferred as empty months.
To validate all twelve, the operator must provide an independently checked manifest
containing all twelve codes R01–R12. A smaller manifest is an explicit review slice.

Upstream quarantine wins. Remaining invalid critical records and ambiguous duplicate
candidates receive a fixed quarantine reason. No invalid record disappears: inspect
`transaction_outcomes`, `v_data_quality` and `market_outcomes` privately. Unsupported
schemas, unsafe categorical/free text, malformed numeric lexical forms or invalid
identity structures reject the whole build with a fixed error. This fail-closed
path is distinct from SQL's per-row quarantine, and leaves an existing snapshot intact.

Each eligible source row needs an opaque `duplicate_key` from upstream **full raw
18-column equivalence assessment**, including unique singleton groups. Same economics
or repeated TXN_NO alone is not duplication. All unresolved non-quarantined repeated group members are held,
never silently discarded. An upstream-reviewed original may load after other group
members have explicit upstream quarantine decisions. Unassessed rows are held. The existing duplicate review
register must be resolved privately; this code does not approve its exclusions.

`v_reconciliation` reports per register/version source, unchanged, corrected,
quarantined and loaded counts. Both source-outcome and loaded-outcome differences
must be zero. Builder also compares loaded identities, dimension relationships,
and exact count/quantity/value controls before and after benchmark joins. Private
upstream audits retain original corrections, filenames and reviewed rule evidence;
the analytical outcome is an extension of that decision, not a replacement audit.

Lot-level economics require a unique `lot_allocation_id` on export rows. Repeating
an allocation holds every member, preventing repeated bought kg, packhouse expense
and estimated recovery within this supported grain. The adapter must certify that
all gross/bought/processed quantities and costs belong to disjoint, reliably linked
lot allocations and that the Local B rate belongs to that same day and variety.
No such source relationship is inferred from TXN_NO, date or farmer identity.
An unlinked sale can retain its original-rate benchmark but cannot produce financial
realisation or salvage. This slice assumes gross = accepted + rejected, with no
unrecorded other disposition; resolve losses before passing a financial allocation.

Only **estimated, otherwise unrecorded** salvage is supported. If actual Local B
recovery sales exist, upstream must withhold this estimate and the complete margin
until an approved disjoint actual-recovery adapter is available. Never feed an actual
recovery sale as independent local revenue while also supplying its estimated
Local B recovery price. Cross-register identification of unlinked actual recovery
cannot be proven by this analytical layer and remains an integration blocker.
Do not sum transaction gross values, accepted export revenue and salvage as if they
were disjoint revenue streams. There is no combined all-route revenue report here.

Unknown due dates, payment dates, rates, costs and quantities remain NULL. Missing
PAY_DATE does not establish unpaid status. Payment allocations must be reduced to
one reviewed source row before input; invoice reuse across many rows is unsupported.
The adapter may explicitly supply zero documented additional cost only with evidence
that zero is applicable; NULL is the default. Recorded-cost margin is not net profit.

Input headers and categorical values are allowlisted, farmer codes must match the
existing F_ + 64 hex format, and arbitrary free text is rejected before persistence.
No raw identifiers, names, contact data, credentials or mapping files are included
in code, logs, fixtures or submission. Coded data remains confidential; source hashes
and row provenance are access-controlled, not public dashboard fields. An allowlist
is not proof that a maliciously encoded value contains no personal data: adapter and
publication review remain required, as do small-group disclosure controls.

## Week 4 integration and pending dependencies

Open the snapshot read-only with DuckDB. Use `v_procurement_daily` and
`v_export_daily` for daily reporting, `v_procurement`, `v_export`, `v_payment` for
reviewed detail, and `v_export_carton_secondary` only with its secondary label.
Do not implement formulas again in Streamlit or DAX. A Power BI connector must
support the reviewed DuckDB deployment; connector selection/deployment is Task 4
or Week 4 work. Reopen the connection after refresh to consume the new snapshot.

Show covered/priced/benchmark-matched kg with every ratio. NULL means unavailable;
SUM of an incomplete financial column is only a covered-subset subtotal, never a
complete margin. Re-aggregate canonical numerators and denominators for longer
periods; do not average daily weighted rates. The secondary carton denominator is
accepted sale kg /13, distinct from bought kg in primary reporting. Its display
interpretation needs review against the missing original Board template.

Outstanding: private reviewed Week 2 adapter; real schema/type profiling; channel
and grade mappings; duplicate/test decisions; verified farmer persistence; lot,
processing, cost and payment allocations; actual recovery links; original BRD and
template; genuine market acquisition/provenance/coverage; target Python execution;
client design/first-slice review. No twelve-register analytical integration,
real-data margin, AGM scope approval, market coverage or full acceptance is claimed.
