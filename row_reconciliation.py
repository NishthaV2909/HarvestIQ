"""Task 2 accounting contract. No business transformations or storage writes."""
from dataclasses import dataclass
import hashlib
import re
from collections import Counter
from reconciliation import CheckError, REASONS

# Logical names only: never put source column labels or values in this contract.
FIELDS = frozenset({'quantity', 'rate', 'date', 'rejection', 'variety', 'party_code'})
RULES = frozenset('BR-%03d' % i for i in range(1, 23))
REASON_TEXT = {
    'as_received': 'Loaded as received.',
    'unit_converted': 'Recorded unit converted.',
    'variety_mapped': 'Variety standardised; original retained privately.',
    'rate_normalised': 'Rate normalised.',
    'date_normalised': 'Date standardised.',
    'rejection_unit_inferred': 'Rejection unit interpreted under the stated rule.',
    'identity_coded': 'Identity replaced with a private party code.',
    'duplicate': 'Confirmed duplicate retained outside analytical loading.',
    'test_row': 'Confirmed test record retained outside analytical loading.',
    'missing_required': 'Required information missing.',
    'invalid_value': 'Invalid value requires review.',
    'ambiguous_unit': 'Unit requires clarification.',
    'unresolved': 'Unresolved validation issue requires review.',
    'wrong_field_count': 'Record width differs from the header.',
    'blank_row': 'Blank logical record retained for accounting.',
}

@dataclass(frozen=True)
class RowRef:
    """Ingestion supplies immutable file digest and logical position before filtering."""
    register: str
    file_id: str
    record_no: int

    @property
    def row_id(self):
        return '%s:%s:%s' % (self.register, self.file_id, self.record_no)

@dataclass(frozen=True)
class Correction:
    field: str
    reason: str
    rule_id: str
    # Before/after values live ONLY in access-controlled upstream audit storage.

@dataclass(frozen=True)
class Outcome:
    row: RowRef
    state: str
    reasons: tuple
    rule_ids: tuple = ('BR-015',)
    corrections: tuple = ()


def file_digest(content):
    """Ingestion can hash the same immutable byte snapshot it parses."""
    return hashlib.sha256(content).hexdigest()


def _row(row):
    if (not isinstance(row, RowRef) or not isinstance(row.register, str)
            or not re.fullmatch(r'R(0[1-9]|1[0-2])', row.register)
            or not isinstance(row.file_id, str)
            or not re.fullmatch(r'[0-9a-f]{64}', row.file_id)
            or type(row.record_no) is not int or row.record_no < 1):
        raise CheckError('Invalid source identity')


def _codes(values, allowed):
    return (type(values) is tuple and bool(values)
            and all(type(v) is str and v in allowed for v in values)
            and len(set(values)) == len(values))


def reconcile_rows(source_rows, outcomes, expected_registers, loaded_rows=None):
    """Rebuild a deterministic snapshot, checking exact identities before totals.

    expected_registers maps register codes to (file digest, logical row count).
    loaded_rows, when supplied, comes from actual storage readback, not decisions.
    Missing registers fail closed. Empty declared registers have zero totals.
    """
    expected = list(expected_registers)
    if (not expected or any(type(r) is not str or not re.fullmatch(r'R(0[1-9]|1[0-2])', r)
                            for r in expected) or len(set(expected)) != len(expected)):
        raise CheckError('Invalid expected register manifest')
    if not isinstance(expected_registers, dict):
        raise CheckError('Expected manifest requires file digests and row counts')
    for register, entry in expected_registers.items():
        if (type(entry) is not tuple or len(entry) != 2
                or type(entry[0]) is not str or not re.fullmatch(r'[0-9a-f]{64}', entry[0])
                or type(entry[1]) is not int or entry[1] < 0):
            raise CheckError('Invalid manifest entry')
    source = list(source_rows)
    identities = set()
    versions = {}
    for row in source:
        _row(row)
        if row in identities:
            raise CheckError('Duplicate source identifier')
        if row.register not in expected:
            raise CheckError('Unexpected register')
        if versions.setdefault(row.register, row.file_id) != row.file_id:
            raise CheckError('Multiple source versions for one register')
        identities.add(row)
    for register, (digest, size) in expected_registers.items():
        wanted = {RowRef(register, digest, n) for n in range(1, size + 1)}
        if {r for r in source if r.register == register} != wanted:
            raise CheckError('Source inventory does not match manifest')
    final = {}
    for outcome in outcomes:
        if not isinstance(outcome, Outcome):
            raise CheckError('Invalid outcome record')
        _row(outcome.row)
        if outcome.row not in identities or outcome.row in final:
            raise CheckError('Unexpected or repeated outcome identifier')
        if (type(outcome.state) is not str or outcome.state not in REASONS
                or not _codes(outcome.reasons, REASONS[outcome.state])
                or not _codes(outcome.rule_ids, RULES)):
            raise CheckError('Missing or incompatible reason or rule code')
        if type(outcome.corrections) is not tuple:
            raise CheckError('Invalid correction metadata')
        for correction in outcome.corrections:
            if (not isinstance(correction, Correction)
                    or type(correction.field) is not str or correction.field not in FIELDS
                    or type(correction.reason) is not str
                    or correction.reason not in REASONS['corrected']
                    or type(correction.rule_id) is not str or correction.rule_id not in RULES
                    or correction.rule_id not in outcome.rule_ids):
                raise CheckError('Invalid correction metadata')
        if outcome.state == 'corrected':
            if (not outcome.corrections or set(outcome.reasons) !=
                    {c.reason for c in outcome.corrections}):
                raise CheckError('Corrected outcome requires matching correction details')
        if outcome.state == 'unchanged' and outcome.corrections:
            raise CheckError('Unchanged outcome cannot have corrections')
        final[outcome.row] = outcome
    if identities != set(final):
        raise CheckError('Some source records have no final outcome')
    if loaded_rows is not None:
        actual = list(loaded_rows)
        for row in actual:
            _row(row)
        wanted = {r for r, o in final.items() if o.state != 'quarantined'}
        if len(set(actual)) != len(actual) or set(actual) != wanted:
            raise CheckError('Loaded row identities do not match accepted outcomes')
    def counts(rows):
        totals = Counter(final[r].state for r in rows)
        return dict(source=len(rows), unchanged=totals['unchanged'],
                    corrected=totals['corrected'], quarantined=totals['quarantined'],
                    loaded=totals['unchanged'] + totals['corrected'],
                    difference=len(rows) - sum(totals.values()))
    # Ledger is private lineage; public reporting deliberately omits it.
    ledger = []
    for row in sorted(final, key=lambda r: (r.register, r.record_no)):
        outcome = final[row]
        ledger.append(dict(source_row_id=row.row_id, source_file_id=row.file_id,
                           register=row.register, record_no=row.record_no,
                           outcome=outcome.state,
                           reasons=[REASON_TEXT[c] for c in sorted(outcome.reasons)],
                           rule_ids=sorted(outcome.rule_ids),
                           corrections=[dict(field=c.field, reason=REASON_TEXT[c.reason],
                                             rule_id=c.rule_id) for c in outcome.corrections]))
    return dict(counts=counts(source),
                registers={r: counts([s for s in source if s.register == r])
                           for r in sorted(expected)},
                loaded_identity_verified=loaded_rows is not None, ledger=ledger)


def public_report(result):
    """Aggregate allowlist; no filenames, identifiers, values or audit text."""
    keys = ('source', 'unchanged', 'corrected', 'quarantined', 'loaded', 'difference')
    return {k: result['counts'][k] for k in keys}
