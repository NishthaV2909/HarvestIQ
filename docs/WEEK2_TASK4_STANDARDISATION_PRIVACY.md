# Week 2 Task 4 — standardisation and privacy, synthetic review

Client approval remains pending in design revision 1.4 and DL-019. This contribution
implements an isolated synthetic review slice, not a twelve-register deployment.
Baseline: origin/main 134b6b4 (includes merged Task 2 and teammates' Tasks 1/3).
The original checkout and its untracked fixtures are preserved. No existing
reconciliation, ingestion, duplicate or validation modules were modified.

## Approach and schema

`standardisation.py` uses only Python standard-library dependencies and the existing
Task 2 contract. Teammate `validation.py` documents QTY, UNIT and PARTY_CODE;
Kg, Cartons and Qtl are its source spellings. No local data/raw directory was
available in the original checkout. The team's source inventory is secondary
evidence, not fresh validation of private records by this task.

`quantity_kg(value, unit)` returns a frozen Quantity with restricted
original_quantity and original_unit plus Decimal kg and canonical unit kg. Its
repr excludes originals. Never serialize this staging object publicly (including
through dataclasses.asdict). Preserve it and immutable source bytes privately.
Accepted quantities are decimal strings, integers or Decimal; floats, booleans,
scientific notation, separators and nonfinite values fail closed. Maximum input
length is 100 characters; arithmetic uses precision 110 without display rounding.

| Canonical unit | Accepted aliases, case insensitive and trimmed | kg factor |
| --- | --- | ---: |
| kg | kg, kilogram, kilograms | 1 |
| carton | carton, cartons | 13 |
| quintal | qtl, quintal, quintals | 100 |

Aliases beyond teammate source spellings are explicit API conveniences for review,
not claims about observed private records. No unknown unit is inferred.
Missing, invalid and negative quantities raise fixed reason codes. Zero raises
zero_quantity_review to preserve Task 3's positive-QTY requirement; whether zero
has valid business semantics needs review. Contradictory explicit carton weights
must be resolved upstream. Rates and rejections are never interpreted here.
Passing a Quantity result into conversion raises already_standardised. Outputs
have quantity_kg rather than QTY; do not remap them to raw inputs. Arbitrarily
extracting/relabeling an output number as raw cannot be detected by this API.

`standardise(RowRef, QTY, UNIT, PARTY_CODE, codes, namespace=..., verified=...)`
returns StandardisedRow with one Outcome and restricted quantity staging.
`result.analytical()` is the only intended analytical export: quantity_kg (decimal
string), unit (kg), farmer_code. Quarantined rows return None. RowRef is preserved
privately through Outcome; source filename and before/after audit storage remain
upstream responsibilities under the Task 2 contract. No complete raw row enters
this API. Analytical exports deliberately omit arbitrary source columns.

## Farmer coding and private storage

FarmerCodes requires a pre-created, owner-controlled directory with mode 0700,
outside any Git checkout. Its SQLite mapping is mode 0600. Use an approved private
encrypted volume, access controls, backup and retention policy. Ignore rules alone
are not access control. The mapping is sensitive plaintext, never a public output
or repository file. No hardcoded key or credential exists.

A caller must verify PARTY_CODE represents one persistent farmer across months
before setting verified=True. Do not substitute PARTY_NAME or infer identity from
name equality. Source IDs are exact and case sensitive; leading/trailing whitespace
is rejected for review. Use the same stable source-system namespace across all
months, not a month-specific namespace. Missing, ambiguous and unverified identities
are quarantined. Source identifier reuse and inconsistent farmer IDs require a
reviewed identity resolution process; this module does not invent one.

A cryptographically secure random 256-bit code is assigned once per namespace and
verified identifier and persisted. UNIQUE constraints protect both identity and
code. BEGIN IMMEDIATE serializes concurrent assignments; collisions retry up to
eight times then fail closed. Preserve the mapping across restarts; deleting it
changes future assignments. Identity is not derived from a public unkeyed hash.
Use local SQLite storage; distributed mapping and storage migration are outside
this slice. Do not place the mapping in an untrusted/shared directory.

## Privacy and reconciliation

This module emits no logs. Fixed error codes omit inputs, names, addresses, bank
information, phone numbers and source paths. Mapping errors are replaced outside
exception handlers so underlying SQLite/path exceptions are not chained. Callers
must not log arguments, locals, staging objects or raw tracebacks with local-variable
capture. Existing teammate CLIs are not changed or certified by this contribution.
Public reporting uses Task 2 public_report's count allowlist. Private lineage,
small-group privacy review and access-controlled audits remain required.

Prior valid Task 2 Outcomes from validation may be supplied. Existing quarantine
(including duplicate/test decisions) takes precedence. Earlier corrections survive
both success and subsequent quarantine. New quantity and party corrections use
BR-002 and BR-017. Each call returns a final decision, not an additional outcome to
append; replace the earlier decision keyed by RowRef. Multiple corrections count
once. Feed final outcomes to unchanged reconcile_rows and independently supply
loaded_rows from storage readback when a storage adapter is approved. This slice
has no production writer and does not claim storage readback validation.

## Running and evidence

From the feature worktree, use the existing environment:

```sh
/Users/hasiburrahman/HarvestIQ/.venv/bin/python -m pytest -q -p no:cacheprovider
```

Synthetic API demonstration (temporary private mapping only):

```python
from tempfile import TemporaryDirectory
from pathlib import Path
from standardisation import FarmerCodes, standardise
from row_reconciliation import RowRef, file_digest

with TemporaryDirectory() as directory:
    Path(directory).chmod(0o700)
    codes = FarmerCodes(directory)
    try:
        result = standardise(
            RowRef('R01', file_digest(b'synthetic'), 1),
            '1.25', 'Cartons', 'synthetic-001', codes,
            namespace='synthetic', verified=True)
        assert result.analytical()['quantity_kg'] == '16.25'
    finally:
        codes.close()
```

Verification: **65 passed, 0 failed**, Python 3.9.6; includes all 32 existing
regression cases and 33 new cases. Python 3.13.2 verification remains open.
The baseline lacked the three fixtures referenced by test_prototype.py; this PR
adds entirely synthetic replacements without modifying that test or reconciliation.

Synthetic conversions: 2 kg → 2 kg; 10 cartons → 130 kg; 5 quintals → 500 kg;
1.25 cartons → 16.25 kg. Decimal precision, invalid quantities, aliases, double
conversion, collision exhaustion/retry, missing/ambiguous identities, reopen
persistence, distinct identities/namespaces and private directory modes are tested.
Synthetic sentinel identities are absent from captured logs, stdout, stderr,
analytical outputs, repr and formatted conversion exceptions. Closed-mapping
errors have no underlying exception context.

Twelve **synthetic** register references produce the same farmer code across two
runs: 12 source = 0 unchanged + 12 corrected + 0 quarantined; difference 0.
A mixed prior-validation example yields 3 source = 0 unchanged + 1 corrected +
2 quarantined; difference 0, with multiple corrections counted once. Empty
manifest-declared input produces zero counts. These are in-memory contract tests,
not actual register processing or production storage integration.

Remaining gates: recorded client approval before scaling; authorised private
first-slice schema/unit inspection; verified farmer ID persistence; approved
mapping location/backups; source audits and storage adapters; Python 3.13.2 run;
review of extra aliases, zero quantities and production integration by teammates.
No private client register was opened, processed or uploaded by this task.
