"""Synthetic-review Task 4 boundary. No client-file reader or public raw-row output."""
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path
import os
import re
import secrets
import sqlite3

from reconciliation import CheckError
from row_reconciliation import Correction, Outcome, _row


class StandardisationError(CheckError):
    """Messages are fixed reason codes, never source values."""


# Source spellings observed in teammate validation: Kg, Cartons, Qtl.
UNITS = {'kg': ('kg', 1), 'kilogram': ('kg', 1), 'kilograms': ('kg', 1),
         'carton': ('carton', 13), 'cartons': ('carton', 13),
         'qtl': ('quintal', 100), 'quintal': ('quintal', 100),
         'quintals': ('quintal', 100)}


@dataclass(frozen=True)
class Quantity:
    original_quantity: object = field(repr=False)
    original_unit: object = field(repr=False)
    kg: Decimal
    unit: str = 'kg'


def quantity_kg(value, unit):
    """Raw inputs only; typed results cannot accidentally be multiplied again.

    Originals belong in restricted staging, never in a log or public serializer.
    Zero is held for review to match the existing Task 3 positive-QTY validator.
    """
    if isinstance(value, Quantity):
        raise StandardisationError('already_standardised')
    if value is None or (type(value) is str and not value.strip()):
        raise StandardisationError('missing_quantity')
    if type(value) not in (str, int, Decimal):
        raise StandardisationError('invalid_quantity')
    text = str(value).strip()
    if len(text) > 100 or not re.fullmatch(r'[+-]?[0-9]+(?:\.[0-9]+)?', text):
        raise StandardisationError('invalid_quantity')
    try:
        number = Decimal(text)
    except InvalidOperation:
        raise StandardisationError('invalid_quantity') from None
    if number < 0:
        raise StandardisationError('negative_quantity')
    if number == 0:
        raise StandardisationError('zero_quantity_review')
    if unit is None or (type(unit) is str and not unit.strip()):
        raise StandardisationError('missing_unit')
    if type(unit) is not str or unit.strip().lower() not in UNITS:
        raise StandardisationError('unsupported_unit')
    _, factor = UNITS[unit.strip().lower()]
    with localcontext() as context:
        context.prec = 110
        kg = number * factor
    return Quantity(value, unit, kg)


class FarmerCodes:
    """Persistent random codes with UNIQUE constraints on identity and code.

    Directory must be pre-created outside any Git checkout with mode 0700.
    Mapping is sensitive plaintext: use approved encrypted/access-controlled storage.
    Never instantiate on an untrusted path or a network filesystem.
    """
    def __init__(self, directory):
        self._connection = None
        failed = False
        try:
            directory = Path(directory).resolve(strict=True)
            if (not directory.is_dir() or directory.stat().st_mode & 0o077
                    or directory.stat().st_uid != os.getuid()
                    or any((p / '.git').exists() for p in (directory, *directory.parents))):
                raise ValueError()
            path = directory / 'farmer_codes.sqlite3'
            descriptor = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
            try:
                if os.fstat(descriptor).st_mode & 0o077:
                    raise ValueError()
            finally:
                os.close(descriptor)
            self._connection = sqlite3.connect(path)
            self._connection.execute('''CREATE TABLE IF NOT EXISTS farmer_codes (
                namespace TEXT NOT NULL, identity TEXT NOT NULL,
                code TEXT NOT NULL UNIQUE, PRIMARY KEY(namespace, identity))''')
            self._connection.commit()
        except (OSError, ValueError, sqlite3.Error):
            failed = True
        if failed:
            self.close()
            raise StandardisationError('mapping_unavailable')

    def close(self):
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def code(self, identity, *, namespace, verified=False, ambiguous=False):
        # Exact source identifiers: no case folding or name-based matching.
        if ambiguous or not verified:
            raise StandardisationError('unverified_identity')
        if type(identity) is not str or not identity.strip():
            raise StandardisationError('missing_identity')
        if (type(namespace) is not str or not re.fullmatch(r'[a-z0-9_-]{1,40}', namespace)
                or identity != identity.strip() or len(identity) > 256):
            raise StandardisationError('invalid_identity')
        failed = False
        try:
            if self._connection is None:
                raise sqlite3.ProgrammingError()
            with self._connection:
                self._connection.execute('BEGIN IMMEDIATE')
                existing = self._connection.execute(
                    'SELECT code FROM farmer_codes WHERE namespace=? AND identity=?',
                    (namespace, identity)).fetchone()
                if existing:
                    return existing[0]
                for _ in range(8):
                    code = 'F_' + secrets.token_hex(32)
                    try:
                        self._connection.execute('INSERT INTO farmer_codes VALUES (?, ?, ?)',
                                                 (namespace, identity, code))
                        return code
                    except sqlite3.IntegrityError:
                        continue
                failed = True
        except sqlite3.Error:
            failed = True
        if failed:
            # Raised outside handler so formatted tracebacks cannot reveal DB errors.
            raise StandardisationError('mapping_unavailable')


@dataclass(frozen=True)
class StandardisedRow:
    outcome: Outcome
    quantity: object = field(default=None, repr=False)
    farmer_code: object = None

    def analytical(self):
        """Explicit allowlist. Lineage remains private, not part of analytical data."""
        if self.outcome.state == 'quarantined':
            return None
        return {'quantity_kg': str(self.quantity.kg), 'unit': 'kg',
                'farmer_code': self.farmer_code}


def standardise(row, quantity, unit, identity, codes, *, namespace,
                verified=False, ambiguous=False, prior=None):
    """One final Task 2 outcome; prior validated Task 3 decisions take precedence.

    Input column mapping: QTY, UNIT, PARTY_CODE. Caller must verify PARTY_CODE
    uniqueness/persistence first. PARTY_NAME is never a fallback identity.
    """
    _row(row)
    if prior is not None and (not isinstance(prior, Outcome) or prior.row != row):
        raise StandardisationError('invalid_prior_outcome')
    if prior is not None and prior.state == 'quarantined':
        return StandardisedRow(prior)
    try:
        converted = quantity_kg(quantity, unit)
        farmer = codes.code(identity, namespace=namespace, verified=verified,
                            ambiguous=ambiguous)
    except StandardisationError as error:
        reason = ('missing_required' if str(error) in ('missing_quantity', 'missing_unit',
                  'missing_identity') else 'ambiguous_unit' if str(error) == 'unsupported_unit'
                  else 'unresolved' if str(error) in ('mapping_unavailable', 'unverified_identity')
                  else 'invalid_value')
        outcome = Outcome(row, 'quarantined', (reason,), ('BR-002', 'BR-017', 'BR-015'),
                          prior.corrections if prior else ())
        # Retained earlier corrections must keep their rule references.
        if prior:
            outcome = Outcome(row, outcome.state, outcome.reasons,
                              tuple(sorted(set(outcome.rule_ids + prior.rule_ids))),
                              outcome.corrections)
        return StandardisedRow(outcome)
    corrections = list(prior.corrections if prior else ())
    if unit != 'kg' or type(quantity) is not Decimal:
        corrections.append(Correction('quantity', 'unit_converted', 'BR-002'))
    corrections.append(Correction('party_code', 'identity_coded', 'BR-017'))
    corrections = tuple(dict.fromkeys(corrections))
    rules = tuple(sorted(set(('BR-015',) + tuple(c.rule_id for c in corrections))))
    outcome = Outcome(row, 'corrected', tuple(sorted({c.reason for c in corrections})),
                      rules, corrections)
    return StandardisedRow(outcome, converted, farmer)
