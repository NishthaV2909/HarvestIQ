# HarvestIQ Phase 1 — Technical Design

## 1. Document control

Project: HarvestIQ — Data Foundation and Market Analytics | Release 1.0
Organisation: LogicVeda Technologies | Team 14
Client: Tapi Valley Banana Growers Cooperative Society Ltd.
Prepared by: Hasibur Rahman, Single Point of Contact
Date: 18 December 2026 | Version: 1.4 Draft | Approval: Pending client approval (withheld at review)

## Client Review — Five Mandatory Business Rules

1. Export sale is compared with the Raver maximum price only, before any rejection step. Export sale must not be compared with the local market at any stage.

2. Reference market: Raver for purchases, Jalgaon only on a day when Raver has no data.

3. Rejection without a unit: up to 20 is per cent, above 20 is kg.

4. Jain G-9 is treated as G-9 in the cleaning steps.

5. Every row of our files is accounted for in the design, and each assumption is listed in the decision log.

Latest client feedback: Prashant Mahajan, 18 December 2026, 3:27 PM. Approval withheld; revision 1.4 remains pending client approval.

| Instruction | Detailed design | Business rules | Decisions | Planned tests |
|---|---|---|---|---|
| 1 — Export | Sections 2, 19, 21 | [BR-022](BUSINESS_RULES.md) | [DL-018, DL-022, DL-026](DECISION_LOG.md) | T-022, T-023 |
| 2 — Purchases | Sections 19, 22 | [BR-012, BR-013](BUSINESS_RULES.md) | [DL-007, DL-008, DL-009](DECISION_LOG.md) | T-005 |
| 3 — Rejection | Sections 15, 16 | [BR-020](BUSINESS_RULES.md) | [DL-017](DECISION_LOG.md) | T-019, T-020 |
| 4 — Variety | Section 15 | [BR-021](BUSINESS_RULES.md) | [DL-020](DECISION_LOG.md) | T-021 |
| 5 — Reconciliation | Sections 14, 17, 29 | [BR-015](BUSINESS_RULES.md) | [DL-021, DL-023](DECISION_LOG.md) | T-010, T-024, T-025 |

This is a proposed design, not a statement of implemented functionality or client approval. [Decision log](DECISION_LOG.md) owns decisions; [business rules](BUSINESS_RULES.md) owns calculations.

## 2. Executive summary

> Export sale is compared with the Raver maximum price only, before any rejection step. Export sale must not be compared with the local market at any stage.

Export benchmarking is a direct Raver-maximum price comparison under BR-022, with the mathematical interpretation pending original-BRD verification. Procurement fallback, rejection recovery and recorded-cost profitability are separate measures. Missing Raver maximum makes export comparison unavailable under proposed assumption DL-026.

Normalise the original export sale rate, compare it with the same-day Raver maximum before rejection, then process rejection and calculate financial realisation. Rejection percentages use the gross quantity received for the lot, confirmed by the client at 3:27 PM. Salvage at the day's Local B price contributes to financial realisation only. This design remains pending approval; no implementation beyond the first slice is authorised without explicit client approval.

Build a reproducible descriptive analytics foundation to compare export and local routes using documented costs, visible data quality and defensible market comparisons. Preserve every input row and report uncertainty alongside margins. Week 1 delivers documentation only. Approval is required before progressing beyond the first data slice.

## 3. Project background

The cooperative purchases bananas from members, processes selected produce for Gulf export and sells rejected produce locally at the relevant Local B price. The board is assessing expansion next year. Available history is limited to supplied documents; twelve monthly CSV registers are available privately to the team; those files and the original Tapi Valley BRD are not present in this checkout.

## 4. Business problem

Mixed units, ambiguous records, rejection recovery, incomplete expenses and market gaps can distort the export comparison. Analysis must explain what is known, what is estimated and what cannot be compared. No quantitative board return threshold has been confirmed.

## 5. Stakeholders

| Stakeholder | Responsibility / review |
|---|---|
| Cooperative board | Assess export expansion using evidence and limitations |
| Prashant Mahajan, Secretary | Client clarification and design review coordination |
| Chandan Mishra, mentor | Technical and delivery review |
| Team 14 | Shared implementation and peer review; specific allocations remain unverified |
| Hasibur Rahman | Confirmed Single Point of Contact; these documents are a proposed individual contribution |

No implementation ownership is assigned to teammates by this document.

## 6. Business objectives

| Business requirement | Objective | Supporting functional requirements |
|---|---|---|
| BO-001 | Explain procurement and market position | FR-001, FR-002, FR-004, FR-005 |
| BO-002 | Compare export/local economics and recovery | FR-003, FR-005, FR-006 |
| BO-003 | Explain payment and operational performance | FR-005, FR-006 |
| BO-004 | Produce traceable, private and reproducible evidence | FR-001–FR-008 |

These objectives do not establish client performance targets.

## 7. Release 1.0 scope

Twelve monthly registers as received; repeatable ingestion, standardisation, validation, quarantine, documented SQL analytics, genuine public market data, payment and rejection analysis, a later Streamlit dashboard, a findings report of at most six pages and a separate data quality note. These are future release deliverables, not completed Week 1 features.

## 8. Explicit exclusions

No forecasting, predictive modelling, machine learning, deep learning or LLM integration. No invented history, unsupported expense estimates, fabricated profitability results, raw-data publication or Week 2–4 implementation in this contribution. No application, pipeline, SQL, workflow or configuration files are created here.

## 9. Functional requirements

| ID | Required behaviour | Rules / decisions | Proposed module | Acceptance |
|---|---|---|---|---|
| FR-001 | Inventory all twelve originals and account for every row | BR-015, BR-016; DL-011–DL-013 | Source manifest and ingestion | AC-001 |
| FR-002 | Standardise verified units and validate every relevant column on every run | BR-001, BR-002, BR-005; DL-001–DL-004, DL-017 | Standardisation and validation | AC-002 |
| FR-003 | Reconcile duplicates, tests, batches and allocations | BR-015, BR-016, BR-019; DL-011, DL-013 | Quarantine and reconciliation | AC-003 |
| FR-004 | Acquire and validate genuine market prices and arrivals with provenance | BR-012, BR-013, BR-018; DL-007–DL-009, DL-015, DL-018 | Market adapter | AC-004 |
| FR-005 | Expose one SQL definition per measure with coverage | BR-003–BR-014, BR-019; DL-004–DL-010, DL-016 | Analytical tables and metric views | AC-005 |
| FR-006 | Present seven proposed dashboard sections and verified board format | BR-004–BR-019; DL-016, DL-019 | Dashboard and reporting | AC-006 |
| FR-007 | Protect personal information and private source records | BR-017; DL-014 | Private storage and publication review | AC-007 |
| FR-008 | Reproduce approved pipeline and outputs with one command | BR-015, BR-019; DL-019 | Runner, checks and release manifest | AC-008, AC-009 |

Module names describe responsibilities, not existing filenames.

## 10. Non-functional requirements

| ID | Requirement | Verification |
|---|---|---|
| NFR-001 | Reproducible outputs for identical input hashes and rule version | Repeat-run outcome and total comparisons (AC-008) |
| NFR-002 | Traceability from measures to source and rule version | Sample lineage review and complete row accounting (AC-001, AC-003) |
| NFR-003 | No personal data in public repositories, outputs or logs | Automated scan plus manual publication review (AC-007) |
| NFR-004 | Maintainable shared stack and single metric definitions | Team review of dependency compatibility and SQL references (AC-005) |
| NFR-005 | Transparent missingness and exclusions | Coverage shown beside every affected KPI (AC-005, AC-006) |
| NFR-006 | Practical local processing within agreed resources | Measure first-slice runtime/memory; agree limits before scaling, no unsupported SLA (AC-009) |

## 11. Proposed technology stack

The repository declares pandas, polars, duckdb, pyarrow, pandera, streamlit and pytest, without pinned versions. Preserve that file and select one dataframe approach consistently after team review. Documented team setup: Python 3.13.2 with a virtual environment (DL-025). Proposed stack: Python 3.13.2, Pandas or Polars for transformations, PyArrow/Parquet for typed storage, Pandera for validation, DuckDB and SQL for analytics, Streamlit for presentation and Pytest for testing. GitHub Actions and Docker are later proposals, not existing infrastructure. Great Expectations is unnecessary when Pandera is used. SQL and Parquet are technologies/formats, not additional pip packages.

The current review records Python 3.13.2 with a virtual environment as the team setup. Earlier checks used this checkout's system interpreter and do not describe the team's environment. Reproducing the team setup and verifying all declared imports remain implementation prerequisites; no environment or dependencies are changed by this documentation revision.

## 12. System architecture

```mermaid
flowchart LR
  A[Monthly client registers] --> I[Private ingestion]
  B[Public market files] --> I
  I --> C[Cleaning and standardisation]
  C --> V[Validation and reconciliation]
  V --> P[Approved Parquet]
  V --> Q[Private quarantine and audit]
  P --> D[DuckDB analytical tables]
  D --> S[Documented SQL metric views]
  S --> U[Streamlit dashboard]
  S --> R[Findings and data quality reports]
```

Original files are immutable and private. Approved here means validated and reviewed for analytical use; it does not mean approved for public publication.

## 13. Data sources

| Source | Intended use | Availability / dependency |
|---|---|---|
| Twelve monthly client registers | Purchases, sales, processing, rejection and payments where recorded | Twelve monthly CSV registers available to the team locally per current review; absent from this checkout; schema, months, keys and row counts unverified |
| Correct Tapi Valley BRD and expense evidence | Source definitions, scope and applicable costs | Not available locally; never substitute another client's BRD |
| Monthly Board Summary | Grade, bought quantity, average rate, sold quantity, average sale, rejected quantity by Export/Local A/Local B | Described in CLIENT_QUESTIONS Q14; original template and units need verification |
| Public Banana/Maharashtra market files | Prices, arrivals and comparison coverage | Future acquisition only; no dataset downloaded in Week 1 |

## 14. Data ingestion design

Create a private manifest with file checksum, acquisition time, reporting period, sheet, row count, parser/rule version and source identifier. Read each original without manual edits. Define header, footer and blank-line treatment explicitly so every source row within the agreed ingestion boundary is accounted for. Preserve original fields and typed values separately. Stable source-row keys derive from file identity, sheet and row position; business transaction numbers are not assumed globally unique. Reruns replace a versioned analytical result or use deterministic keys, never append duplicate facts blindly.

## 15. Data cleaning and standardisation

Apply documented transformations through code in a later phase. Standardise verified dates, currency and units under BR-001/BR-002. Preserve original values and correction reasons in private audit data. Jain G-9 is treated as G-9 in the cleaning steps. Preserve the original source value and store the standardised variety separately (BR-021, DL-020). BR-001 records the Q1 BRD thresholds with original-BRD verification pending (DL-001). The client-confirmed rejection denominator is gross quantity received for that lot (DL-017, 18 December 2026, 3:27 PM); BR-020 defines the conversion. Do not substitute processed quantity. BR-020 confirms unitless rejection: 0=0%, 5=5%, 19=19%, 20=20%, 20.01=20.01 kg, 21=21 kg and 50=50 kg. Explicit valid units take precedence; negative, missing or contradictory critical values are flagged and quarantined when unresolved. No invented source columns or unverified channel mappings are accepted.

## 16. Data validation

Validate every relevant column on each run: presence, type, domain, requiredness, unit, ranges and cross-field consistency. Build the schema only after inspecting the actual registers. Validate processing balance, positive market prices, market-price ordering, reference integrity and duplicate candidates. Distinguish optional nulls from missing critical inputs; flag the former and quarantine unresolved critical records. Validation reports include rule ID, private provenance, severity and outcome.

### Validation matrix — planned checks on every run

| Validation area | Required checks | Failure treatment | Canonical rules / tests |
|---|---|---|---|
| Source completeness | Twelve-register manifest, immutable checksums, exactly one outcome per source row | Missing registers reported; non-zero reconciliation blocks acceptance | BR-015; T-010, T-024 |
| Units and quantities | Explicit unit precedence, carton weight, rejection boundary, non-negative quantities and mass balance | Unresolved critical records quarantined; retain original values | BR-001, BR-002, BR-005, BR-020; T-001–004, T-008, T-019, T-020 |
| Variety and market data | Preserve source variety; standardise Jain G-9; verify ordering, uniqueness, dates and comparable varieties | Flag invalid observations; unavailable benchmark when no authorised comparable price | BR-012, BR-018, BR-021, BR-022; T-005, T-015, T-021–023 |
| Financial measures | Actual recovery counted once, documented costs, weighted measures, no multiplied joins | Unmatched measures unavailable with coverage; reconciliation failure blocks acceptance | BR-003–BR-013, BR-019; T-006, T-013, T-014, T-017, T-018 |
| Payments | Verified due dates, settlement status and allocation | Missing terms unavailable; no invented dates | BR-014; T-016 |
| Audit and privacy | Complete row outcomes, repeatability, assumption IDs and no personal information in public outputs | Block affected release until resolved | BR-015–BR-017, BR-019; T-009–013, T-025 |

This matrix specifies future checks, not completed pipeline validation.

## 17. Quarantine and reconciliation

```mermaid
flowchart TD
  A[All source rows] --> V[Validate every relevant column]
  V -->|Valid| U[Loaded unchanged]
  V -->|Deterministic documented fix| C[Correct and revalidate]
  C -->|Valid| L[Loaded corrected]
  C -->|Still unresolved| Q[Quarantined with reason]
  V -->|Unresolved or confirmed duplicate or test| Q
  U --> R[Reconcile exclusive row outcomes]
  L --> R
  Q --> R
```

Source rows = accepted unchanged rows + accepted corrected rows + quarantined rows. The three statuses are mutually exclusive; loaded/accepted here means loaded for analysis, not export acceptance. Reconciliation difference = raw rows − the sum of these outcomes = 0. Each source row receives exactly one final outcome under BR-015, with source filename, source row identifier, processing status, correction details where applicable and quarantine reason where applicable. Duplicate, invalid and test rows remain traceable through the private audit or quarantine records; no source row disappears silently. Every assumption has a unique decision-log ID (DL-021). Quarantine retains source reference, reason and resolution history privately. Publish aggregate exclusions, known affected quantities and unknown-value counts. Duplicate/test exclusion is not deletion. Reconcile quantities and values separately from row counts; balanced counts alone do not prove correct economics.

For each of the twelve supplied monthly registers, produce a reconciliation summary by file and sheet with raw, unchanged, corrected and quarantined row counts. Each file/sheet difference and the combined twelve-month difference must be zero. List missing registers separately; an absent month is not a zero-transaction month. Do not invent month names, source counts or completed reconciliation results before inspection. Repeat these controls on every run and retain the manifest/rule version.

## 18. Public market data integration

Approved references supplied in the request are [CEDA Agmarknet](https://agmarknet.ceda.ashoka.edu.in/), [Agmarknet](https://agmarknet.gov.in/) and [data.gov.in](https://www.data.gov.in/). These are future acquisition references; their live schemas and availability were not verified during this documentation task.

Collect Banana, Maharashtra, Raver and Jalgaon from 1 December 2025 through the latest available source date at acquisition, while aligning comparisons to the client period. Retain date, market, commodity, variety/grade, minimum/maximum/modal price, arrivals, each unit, source and download date. Preserve original downloads with checksums where applicable, request/filter parameters and reproducible acquisition instructions. Verify market-name mappings, date/market/variety uniqueness and missing-date coverage. Do not silently interpolate. Apply BR-018 before selecting observations.

## 19. Market-price fallback logic

```mermaid
flowchart TD
  A[Purchase date and verified variety] --> R{Raver has data that day?}
  R -->|Yes| V{Valid comparable Raver price?}
  V -->|Yes| P[Select same-day Raver]
  V -->|No| M[Purchase benchmark unavailable]
  R -->|No| J{Valid comparable Jalgaon price?}
  J -->|Yes| F[Select same-day Jalgaon with fallback flag]
  J -->|No| M
  P --> T[Retain source date variety statistic and acquisition lineage]
  F --> T
  M --> T
```

This diagram is procurement only. Never average markets or choose the more favourable price. Export and Local A procurement use modal; Local B procurement uses minimum (DL-024), including the corresponding statistic from Jalgaon when fallback is authorised.

Export follows a separate path: normalise the original export sale rate and compare it with valid same-day comparable Raver maximum before any rejection step; otherwise flag unavailable under proposed assumption DL-026. Then process rejection and calculate financial realisation. No Jalgaon fallback. BR-022 defines the mathematical interpretation pending original-BRD verification; rejection percentages, recovery revenue, packhouse/procurement expenses and Local B prices never adjust this benchmark. Multiple unresolved varieties do not justify arbitrary averaging. Local B recovery prices are a separate source concept from APMC benchmarks.

| Comparison | Required statistic | Fallback |
|---|---|---|
| Export procurement | Raver modal | Same-day Jalgaon modal only when Raver has no data |
| Local A procurement | Raver modal | Same-day Jalgaon modal only when Raver has no data |
| Local B procurement | Raver minimum | Same-day Jalgaon minimum only when Raver has no data |
| Export sale | Raver maximum only | None; proposed unavailable treatment without valid Raver maximum (DL-026) |

These current review requirements are recorded under DL-024 and tested by T-026; the direct export formula remains BR-022.

## 20. Analytical database design

The following entities are proposals. All business keys, joins and source mappings require register verification. The dotted associations show intended analytical links, not confirmed foreign keys or cardinalities.

```mermaid
flowchart LR
  F[Farmer codes] -. provisional .-> P[Purchases]
  D[Dates] -. provisional .-> P
  P -. allocation pending .-> B[Processing batches]
  B -. provisional .-> R[Rejections]
  B -. allocation pending .-> S[Sales]
  S -. allocation pending .-> Y[Payments]
  G[Grades] -. provisional .-> S
  C[Sales channels] -. provisional .-> S
  D -. provisional .-> M[Market prices]
  G -. comparable mapping pending .-> M
```

| Proposed table | Grain | Join safeguards |
|---|---|---|
| Purchases | One verified purchase line | Unique internal row key plus source lineage; do not sum purchase amount after joining multiple sale lines |
| Processing batches | One verified processing event/batch | Confirm batch key; reconcile input, acceptance, rejection and documented loss |
| Rejections | One rejection event or allocation | Verify link and kg; recovery allocation must be disjoint |
| Sales | One verified sale line | Distinguish export, local and matched recovery; recognise revenue once |
| Payments | One recorded payment event | Allocation bridge needed for many invoices/partial payments; invoice due dates need evidence |
| Market prices | One date, market, commodity, verified variety/grade and source observation | Resolve conflicting observations before selecting one benchmark; no date-only join |
| Farmer codes, dates, grades, channels | One validated code/date/member | Unique keys and explicit unknown members; private farmer mapping |

Pre-aggregate child tables to target grain or use verified quantity/value allocation bridges before joining. Reconcile totals before/after every analytical join (BR-019). Do not force missing procurement-to-sale links or fabricate relationships.

### Proposed table construction sequence

1. Profile securely supplied registers and approve source-to-logical-field mappings, unit semantics and keys before constructing analytical tables.
2. Create immutable staging records with file/sheet/row provenance; assign exclusive validation outcomes and keep correction history privately.
3. Write validated typed Parquet tables, then construct the proposed DuckDB dimensions and facts using documented SQL. Source business keys remain provisional until verified.
4. Resolve and validate purchase-to-batch, batch-to-sale and payment allocations at their stated grains before creating joined metric views. Aggregate child records first; verify pre/post-join control totals.
5. Load independently validated market observations, apply procurement and export selection separately, and retain missing-comparison reasons. Publish reviewed views only after row, quantity and amount reconciliation.

This is the proposed construction methodology under DL-023, not an implemented database.

## 21. Business metrics

BUSINESS_RULES is the sole formula authority: procurement and weighted price BR-003/004; acceptance/rejection BR-005; processing BR-006; recovery BR-007; revenue BR-008; route and incremental margins BR-009–011; procurement comparison BR-012/013, direct export comparison BR-022; payment performance BR-014; loading and reconciliation BR-015/019. SQL views should expose numerator, denominator, coverage and reason codes as well as displayed values. Dashboard code consumes those views rather than redefining formulas.

```mermaid
flowchart TD
  I[Comparable procured input kg and cost] --> P[Verified processed input]
  P --> A[Accepted export kg and revenue]
  P --> R[Rejected kg]
  R --> V[Actual matched or estimated Local B recovery]
  P --> C[Packhouse cost on all processed kg]
  A --> E[Export recorded-cost margin]
  V --> E
  C --> E
  I --> E
  O[Other documented export costs] --> E
  I --> L[Comparable local alternative margin]
  E --> D[Incremental margin with coverage and limitations]
  L --> D
```

Unavailable recovery or unmatched costs prevent a complete export margin; actual recovery is counted once. The local alternative uses the same comparable input quantity under BR-011.

## 22. Dashboard architecture

All sections below are proposals until validated against the original client report formats. Shared controls are reporting period, verified grade and channel; show unavailable with reasons and coverage instead of zero. Do not expose private source-row detail.

| Section | Audience and objective | KPIs / suggested visuals | Filters and dependencies | Missing-data behaviour / acceptance |
|---|---|---|---|---|
| Executive Overview | Board: compare routes | Recorded-cost margins, incremental margin, input kg, coverage; KPI cards and margin bridge | Shared controls; reconciled route cohorts | Incomplete costs clearly labelled; AC-005/006 |
| Procurement Analytics | Procurement team: understand buying | Bought kg, cost, weighted price; trend and grade bars | Period, grade, anonymised party code; purchases | Priced-kg coverage; no unweighted average; AC-005/006 |
| Export versus Local Sales | Board: compare comparable performance | Revenue, sold kg, route margin/kg; channel trends | Period, grade, channel; verified sales and allocations | Unmatched cohort margins unavailable; actual versus counterfactual distinguished; AC-005/006 |
| Rejection and Recovery Analytics | Packhouse: explain rejection economics | Rejection/acceptance, recovery, packhouse cost; batch bars and recovery bridge | Period, verified batch, grade; batch/recovery links | Missing Local B stays unavailable; actual/estimated split; AC-005/006 |
| Market Intelligence | Procurement/board: compare prices | Matched variance, market prices, arrivals, coverage; time series | Date, variety, source market, fallback status; validated market observations | No stale substitution; show gaps and arrivals units; AC-004/006 |
| Payment Analytics | Finance: understand settlement | Signed delay, overdue days, outstanding recorded amount; ageing and distribution | Reporting date, verified status, channel; due dates and payment allocations | Missing due dates unavailable; partial/unpaid statuses explicit; AC-005/006 |
| Data Quality and Reconciliation | Team/mentor: assess reliability | Row outcomes, excluded kg, duplicate/test counts, loading rate; reconciliation table | Source period, rule/reason, outcome; private audit aggregates | Unknown quantities counted separately; all rows accounted for; AC-001/003/006 |

Later reporting should reproduce the verified board categories and quintal display units without changing underlying kg calculations. Findings report ≤6 pages; separate quality note explains corrections, exclusions and limitations.

## 23. Privacy and data protection

Keep raw files, cleaned client records, quarantine and identity maps private with restricted access. The repository already ignores relevant client data directories; ignore rules do not provide access control or remove previously tracked data. Review publication content explicitly. Logs contain technical identifiers and safe aggregate diagnostics only. Use party codes consistently and review small-group disclosure risk before sharing. Credentials belong in approved secret storage, never code or public artefacts. Retention and hosting access require team/client agreement.

## 24. Testing strategy

Implement the planned T-001–T-026 matrix only in the appropriate later phase. Use synthetic fixtures for units, missingness, market selection, rejection, payment and joins; integration tests reconcile all delivered registers and repeated runs. Check SQL totals independently against fixture arithmetic. Review output privacy manually as well as by scan. These implementation tests have not run; this Week 1 task validates documents and hypothetical arithmetic only.

## 25. CI and reproducibility

Propose future GitHub Actions to run synthetic tests, schema and SQL checks without client records or credentials. Preserve existing dependency declarations; agree compatible versions and reproducible environment capture through team review before implementation. A future documented one-command runner should accept approved private input locations, rule version and reporting date, then generate manifest, tables and reports. No runnable command is claimed to exist today. Persist input hashes, environment versions and selected market download lineage.

## 26. Proposed deployment

```mermaid
flowchart LR
  G[GitHub code and synthetic tests] --> T[Automated checks]
  T --> A[Reviewed release]
  A --> P[Reproducible pipeline in controlled environment]
  I[Private approved inputs] --> P
  P --> D[Approved analytical data]
  D --> S[Access-controlled Streamlit deployment]
  S --> R[Reviewed dashboard and reports]
```

Begin locally; choose hosting, access controls, refresh ownership and secrets handling after approval. Docker is optional future packaging subject to availability. Public GitHub and hosted builds must not receive raw client data. Deployment is not performed by this task.

## 27. Acceptance criteria

| ID | Acceptance condition | Evidence required later |
|---|---|---|
| AC-001 | All twelve delivered registers inventoried; every source row has one outcome | Manifest, checksums and T-010/T-024 zero-difference reconciliation; T-025 assumption register |
| AC-002 | Verified units and validation applied each run; conflicts resolved before affected calculations | Resolved DL-001; confirmed DL-017 encoding; confirmed gross-lot denominator, verified source mappings and T-001–004, T-008, T-019–021 |
| AC-003 | Duplicate/test exclusions and joins reconcile without multiplied amounts | Quarantine evidence and T-009, T-013 |
| AC-004 | Genuine market provenance, ordering and same-day selection; gaps visible | Acquisition manifest and T-005, T-015, T-022, T-023, T-026 |
| AC-005 | SQL measures match canonical rules and synthetic arithmetic with coverage | T-006/007, T-014, T-016–018 and join controls |
| AC-006 | Seven proposed sections and verified board format reviewed; report ≤6 pages plus quality note | Team/client review record and presentation checklist |
| AC-007 | Public outputs contain no personal/client confidential records | T-012 scan and manual review |
| AC-008 | Identical inputs/rules reproduce outputs through one documented command | T-011 run comparison and environment manifest |
| AC-009 | Design and first slice approved before scaling; resources reviewed | Named dated approval, runtime observation and unresolved-item disposition |

These acceptance criteria are delivery checks, not invented commercial profitability targets.

## 28. Risk register

| Risk | Consequence | Mitigation / review responsibility proposed |
|---|---|---|
| Unverified original-BRD thresholds | Incorrect prices | Block affected conversions; Hasibur coordinates original-BRD verification under DL-001 |
| Missing BRD/registers or keys | Unsupported mappings and joins | Team inspects secure first slice; no invented columns |
| Missing recovery/expense evidence | Misleading profitability | Coverage, recorded-cost terminology and unavailable complete margins |
| Ambiguous market varieties or dates | Invalid comparisons | Verified mapping and explicit gaps |
| Many-to-many joins | Inflated revenue/cost | Allocation controls and before/after totals |
| Personal data leakage | Client harm | Private storage and publication gate |
| Unpinned dependencies/old Python | Irreproducible setup | Team agrees compatible environment; preserve current files |
| Unapproved design or scope expansion | Rework and delivery delay | Mentor/client review gate and Week 1 boundary |

## 29. Assumptions and dependencies

All provisional design choices are registered under DL-023; direct export formula interpretation is DL-022. DL-002/003 conversion assumptions, DL-004 processing cost, DL-006 missing recovery and DL-011 quarantine have distinct statuses in the log. No additional history, performance threshold, unknown operating cost or confirmed database key is assumed. Original report templates, market mappings, expenses, due dates, secure register access, compatible Python and reviewer availability are dependencies. CLIENT_QUESTIONS Q1 records BRD rate thresholds; preserve that evidence and verify it against the original BRD. DL-024 records channel benchmarks and DL-025 records current team context. DL-017 confirms the gross-lot rejection denominator; DL-026 proposes missing export benchmark treatment.

## 30. Implementation milestones

| Stage | Proposed outcome / gate |
|---|---|
| Week 1, 18 December 2026 | Review these documents, environment limitations and clarification list; prepare contribution |
| First data slice, later phase | Inspect schema, verify mappings, run planned tests; obtain design approval before scaling |
| Week 2, future work | Complete approved ingestion/validation; respond to issued change request within two working days |
| Later release work | Approved full-history analytics, dashboard and reports; Friday status updates |
| 5 January 2027 acceptance | Address scheduled acceptance findings with evidence |
| Final week | Client walkthrough and reviewed handover |

No later milestone is represented as completed or assigned to a specific teammate here.

## 31. Client review and approval

Team and mentor review should precede submission to Prashant Mahajan. Request approval of architecture, calculation boundaries, assumptions, privacy approach and dashboard/report mapping. Verify DL-001 against the original BRD and verify source-to-lot and gross-quantity field mappings; review DL-022, document remaining limitations and record reviewer/date/outcome. Approval is pending. Do not progress beyond the first data slice without recorded design approval (DL-019). Client communication and approval records are handled through the agreed team review process.

## 32. References and related documents

- [Decision log](DECISION_LOG.md): evidence, statuses and outstanding dependencies.
- [Business rules](BUSINESS_RULES.md): sole calculation definitions and planned tests.
- [Existing client questions](CLIENT_QUESTIONS.md): team-recorded 17 December clarifications, preserved unchanged.
- [Project README](../README.md) and [declared dependencies](../requirements.txt): current starter-kit evidence.
- Supplied HarvestIQ Week 1 brief, 18 December 2026: Phase 1 requirements and paraphrased 17 December client instructions; private attachment not copied to repository.
- Public source references in section 18 are acquisition candidates supplied by the brief, not evidence of a completed download.

## Revision history

| Revision | Date | Change | Approval |
|---|---|---|---|
| 1.1 Draft | 18 December 2026 | Applied all five mandatory client instructions with traceability; isolated procurement fallback from direct export benchmarking | Pending client approval; withheld at 1:28 AM review |
| 1.2 Draft | 18 December 2026 | Prepared recovered local documentation for publication; added validation matrix, twelve-month controls and table construction sequence | Pending client approval |
| 1.3 Draft | 18 December 2026 | Updated sourced rate thresholds, channel benchmark hierarchy, private CSV availability and Python 3.13.2 team setup | Pending client approval |
| 1.4 Draft | 18 December 2026 | Applied 3:27 PM client clarification: original-rate comparison before rejection, gross-lot denominator and explicit row audit fields | Pending client approval |

## Week 3 implementation addendum — 30 December 2026

The user-authorised Task 3 review slice now supplies documented DuckDB SQL,
transaction/market facts, coded dimensions, canonical measure views, exclusive
quality outcomes and atomic snapshot builds. The historical Week 1 proposals above
remain the design context. See [Week 3 implementation](WEEK3_ANALYTICAL_TABLES.md),
[data dictionary](ANALYTICAL_DATA_DICTIONARY.md) and
[canonical measures](ANALYTICAL_MEASURES.md) for actual supported schema and limits.
No private-register adapter, genuine market acquisition or real-data acceptance is
claimed. Existing teammate modules remain unchanged.

DL-027/BR-023 record the Task 3 brief's reported 22 December, 12:53 AM export
reporting confirmation: bought-kg primary, carton secondary, original-rate Raver
maximum comparison unchanged before rejection. DL-028 records the adapter,
allocation and numerator/carton-display review assumptions. Costs use verified
processed kg; payment delay needs actual contractual due dates. The proposed
member-wise AGM statement remains unapproved and unimplemented. Overall client
design and first-slice approval, original BRD and private field mappings remain
outstanding dependencies; synthetic testing does not remove those gates.
