# Week 2 Task 2 — synthetic implementation for review

Client design approval remains withheld in revision 1.4 (18 December 2026).
PR #3 was merged at 2026-12-18T14:42:55Z; merging documentation is not client approval.
HEAD and freshly fetched origin/main were effa265. Branch:
feature/hasibur-week2-reconciliation. No client data was processed.

## Files and interfaces

`row_reconciliation.py` is the Task 2 integration contract; `reconciliation.py`
is the unchanged legacy prototype retained for its CSV CLI and 11 regression tests.
The prototype is not the production integration API: it lacks source-version and
correction-field checks and intentionally refuses empty inventories.
`tests/test_prototype.py` preserves all 11 original cases, with only fixture path
adapted. `tests/test_row_reconciliation.py` adds strict accounting and lineage tests.
`tests/fixtures/` contains only the three original synthetic fixture files.
`docs/reconciliation_synthetic_report.json` is aggregate synthetic evidence.
No existing tracked repository file needs modification; no teammate ownership or
runtime interfaces exist in this documentation-only checkout. Future ingestion,
validation and storage adapters require team interface review.

## Handoff

1. Ingestion privately retains immutable original bytes and filename, file digest,
   register code, parser version and logical row positions assigned before filtering.
   Supply `RowRef(register, sha256_digest, record_no)`. CSV header is excluded;
   quoted multiline records occupy one logical position; blank and wrong-width
   records retain positions. The legacy CSV inventory demonstrates that boundary.
   Malformed quoting aborts the run for review rather than silently skipping rows.
   Final ingestion boundaries remain subject to first-slice review under DL-023.
2. Provide an independent authorised manifest as a dictionary mapping register
   code to `(digest, logical_record_count)`. Include an empty register explicitly
   with count zero. Missing nonempty register inventories fail. Register aliases
   and source filename mappings stay private. Source versions are immutable;
   identical content within one register represents the same file version.
3. Validation supplies one `Outcome` per RowRef: `unchanged`, `corrected`, or
   `quarantined`. Reasons are allowlisted codes rendered as written explanations.
   Corrected outcomes require `Correction(field, reason, rule_id)` entries and
   matching reason and rule references. Multiple corrections count as one row.
   Logical field aliases avoid exporting source labels or personal values.
   Quarantined outcomes can retain earlier corrections; unchanged cannot.
4. Upstream private audit storage retains before/after values and ordered correction
   history, keyed by RowRef; original and corrected records retain that same key.
   This module holds metadata only. Do not pass raw values, farmer identifiers,
   filenames or free text into the contract. Reasons and field aliases can be
   extended only through reviewed code changes. Rule existence is checked against
   BR-001–022; correctness of a transformation remains validation's responsibility.
5. Call `reconcile_rows(source_rows, outcomes, manifest, loaded_rows=readback_ids)`.
   Supply actual loaded identities read back independently from storage. Omission
   is supported for pre-load accounting and sets `loaded_identity_verified=False`;
   it does not establish successful storage integration. Duplicated, missing,
   unexpected and wrong-version identities fail even with equal totals.
6. A call rebuilds a deterministic ledger with no writes or appends. Integration
   should replace the run snapshot or upsert on source_row_id, scoped to rule/run
   version. Storage transactionality, revalidation and rule-version persistence
   belong to the future adapters. This module cannot guarantee external storage
   idempotence. Keep returned lineage private; share only `public_report(result)`
   aggregate counts after review. No values, paths or row identifiers are logged.

Example from repository root:

```python
from row_reconciliation import RowRef, Outcome, file_digest, reconcile_rows

digest = file_digest(b'synthetic source')
row = RowRef('R01', digest, 1)
result = reconcile_rows([row], [Outcome(row, 'unchanged', ('as_received',))],
                        {'R01': (digest, 1)}, loaded_rows=[row])
assert result['counts']['difference'] == 0
```

## Rule boundaries

This module accounts for decisions; it applies no business transformations.
Upstream modules own BR-022 Raver-maximum-only export comparison before rejection
(no local comparison), BR-012 procurement Raver/Jalgaon fallback only without Raver
data, BR-020 unitless rejection <=20 percent and >20 kg using the gross-lot base
(client-confirmed DL-017), BR-021 Jain G-9 to G-9 preserving originals, BR-002
13 kg cartons and 100 kg quintals, and BR-006 Rs 3/kg on all processed produce.
No unresolved rate threshold or source mapping is inferred here. Corrections can
reference those existing rules without reimplementing their calculations.

## Verification and limits

Run `/Users/hasiburrahman/HarvestIQ/.venv/bin/python -m pytest -q -p no:cacheprovider`.
Initial prototype: 11/11 passed. Integrated synthetic suite: 32/32 passed, no failures.
Existing repository tests: none present before this addition.
The available existing virtual environment is Python 3.9.6 with Pytest 8.4.2,
not the requested Python 3.13.2. Python 3.13.2 verification remains open.
No dependencies or environment files were changed.

Synthetic example: 5 source = 2 unchanged + 1 corrected + 2 quarantined;
3 loaded; difference 0. Combined two-register synthetic test: 2 source,
1 unchanged, 0 corrected, 1 quarantined; difference 0 in each register and total.
Tests cover identity failures, state/reason failures, correction metadata, multiple
fixes, empty declared registers, missing inventory, source version mismatch,
multiline/blank/wrong-width CSV records, storage identity, privacy and repeated calls.
The report is synthetic, not twelve-month or client-first-slice evidence.

Remaining acceptance dependencies: client approval; original BRD; verified private
source inventory and boundaries; teammate adapter interfaces; source-to-lot mappings;
private audit persistence and loaded storage readback; Python 3.13.2 execution.
Neither the full Week 2 task nor twelve-month acceptance is claimed complete.
No commit, push or merge is authorised by this implementation.
