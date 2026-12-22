"""Entirely synthetic; never reads client registers."""
from decimal import Decimal
import logging
import traceback
from unittest.mock import patch

import pytest

from standardisation import (FarmerCodes, StandardisationError, quantity_kg,
                             standardise)
from row_reconciliation import (RowRef, Outcome, Correction, file_digest,
                                reconcile_rows, public_report)


@pytest.fixture
def codes(tmp_path):
    tmp_path.chmod(0o700)
    mapping = FarmerCodes(tmp_path)
    yield mapping
    mapping.close()


@pytest.mark.parametrize('value,unit,expected', [
    ('2', 'kg', '2'), ('10', 'Cartons', '130'), ('5', 'Qtl', '500'),
    ('1.25', 'carton', '16.25'), (' 2.5 ', ' QTL ', '250.0'),
    (Decimal('1.25'), 'kilograms', '1.25'), ('3', 'quintals', '300'),
    ('1.123456789012345678901234567890', 'carton',
     '14.604938257160493825716049382570')])
def test_conversion(value, unit, expected):
    result = quantity_kg(value, unit)
    assert result.kg == Decimal(expected)
    assert result.original_quantity == value
    assert result.original_unit == unit


@pytest.mark.parametrize('value,unit,reason', [
    ('1', 'crate', 'unsupported_unit'), (None, 'kg', 'missing_quantity'),
    (' ', 'kg', 'missing_quantity'), ('-1', 'kg', 'negative_quantity'),
    ('0', 'kg', 'zero_quantity_review'), ('NaN', 'kg', 'invalid_quantity'),
    ('Infinity', 'kg', 'invalid_quantity'), (True, 'kg', 'invalid_quantity'),
    (1.2, 'kg', 'invalid_quantity'), ('1', None, 'missing_unit'),
    ('1', [], 'unsupported_unit'), ('1e5', 'kg', 'invalid_quantity')])
def test_invalid(value, unit, reason):
    with pytest.raises(StandardisationError, match='^' + reason + '$'):
        quantity_kg(value, unit)


def test_double_conversion():
    with pytest.raises(StandardisationError, match='already_standardised'):
        quantity_kg(quantity_kg('10', 'carton'), 'carton')


def test_persistence_and_distinct_identity(codes, tmp_path):
    first = codes.code('synthetic-001', namespace='cooperative', verified=True)
    assert first != codes.code('synthetic-002', namespace='cooperative', verified=True)
    assert first != codes.code('synthetic-001', namespace='other', verified=True)
    codes.close()
    reopened = FarmerCodes(tmp_path)
    try:
        assert reopened.code('synthetic-001', namespace='cooperative', verified=True) == first
    finally:
        reopened.close()


@pytest.mark.parametrize('identity,verified,ambiguous', [
    (None, True, False), ('', True, False), ('synthetic-1', False, False),
    ('synthetic-1', True, True), (' synthetic-1 ', True, False)])
def test_identity_fail_closed(codes, identity, verified, ambiguous):
    with pytest.raises(StandardisationError):
        codes.code(identity, namespace='cooperative', verified=verified, ambiguous=ambiguous)


def test_collision_retry_and_exhaustion(codes):
    with patch('standardisation.secrets.token_hex', return_value='a' * 64):
        first = codes.code('synthetic-001', namespace='cooperative', verified=True)
        with pytest.raises(StandardisationError, match='mapping_unavailable'):
            codes.code('synthetic-002', namespace='cooperative', verified=True)
    with patch('standardisation.secrets.token_hex', side_effect=['a' * 64, 'b' * 64]):
        assert codes.code('synthetic-002', namespace='cooperative', verified=True) != first


def test_private_directory_required(tmp_path):
    tmp_path.chmod(0o755)
    with pytest.raises(StandardisationError, match='mapping_unavailable'):
        FarmerCodes(tmp_path)


def test_twelve_synthetic_registers_and_repeat(codes):
    digest = file_digest(b'synthetic-only')
    rows = [RowRef('R%02d' % i, digest, 1) for i in range(1, 13)]
    def run():
        return [standardise(r, '2', 'Cartons', 'synthetic-001', codes,
                            namespace='cooperative', verified=True) for r in rows]
    results = run()
    assert results == run()
    assert len({r.farmer_code for r in results}) == 1
    report = reconcile_rows(rows, [r.outcome for r in results],
                            {r.register: (digest, 1) for r in rows}, loaded_rows=rows)
    assert public_report(report) == dict(source=12, unchanged=0, corrected=12,
                                         quarantined=0, loaded=12, difference=0)


def test_prior_decisions_and_single_count(codes):
    digest = file_digest(b'synthetic')
    rows = [RowRef('R01', digest, i) for i in range(1, 4)]
    correction = Correction('variety', 'variety_mapped', 'BR-021')
    prior = Outcome(rows[0], 'corrected', ('variety_mapped',), ('BR-021',), (correction,))
    duplicate = Outcome(rows[1], 'quarantined', ('duplicate',))
    results = [
        standardise(rows[0], '2', 'Cartons', 'synthetic-001', codes,
                    namespace='cooperative', verified=True, prior=prior),
        standardise(rows[1], None, None, None, codes,
                    namespace='cooperative', prior=duplicate),
        standardise(rows[2], '-1', 'kg', None, codes,
                    namespace='cooperative', prior=Outcome(
                        rows[2], 'corrected', ('variety_mapped',), ('BR-021',), (correction,))) ]
    assert correction in results[0].outcome.corrections
    assert results[1].outcome == duplicate
    report = reconcile_rows(rows, [r.outcome for r in results], {'R01': (digest, 3)},
                            loaded_rows=[rows[0]])
    assert report['counts']['corrected'] == 1
    assert report['counts']['quarantined'] == 2
    assert report['counts']['difference'] == 0


def test_empty():
    digest = file_digest(b'')
    report = reconcile_rows([], [], {'R01': (digest, 0)}, loaded_rows=[])
    assert report['counts']['source'] == report['counts']['difference'] == 0


def test_privacy(codes, caplog, capsys):
    markers = ['SYNTHETIC_PRIVATE_NAME', 'SYNTHETIC_PHONE_123', 'SYNTHETIC_BANK_456']
    with caplog.at_level(logging.DEBUG):
        for marker in markers:
            try:
                quantity_kg(marker, 'kg')
            except StandardisationError:
                assert marker not in traceback.format_exc()
        result = standardise(RowRef('R01', file_digest(b'synthetic'), 1),
                             '2', 'kg', markers[0], codes,
                             namespace='cooperative', verified=True)
        rendered = str(result.analytical()) + repr(result) + caplog.text
    captured = capsys.readouterr()
    for marker in markers:
        assert marker not in rendered + captured.out + captured.err
    assert set(result.analytical()) == {'quantity_kg', 'unit', 'farmer_code'}
    codes.close()
    with pytest.raises(StandardisationError) as error:
        codes.code(markers[0], namespace='cooperative', verified=True)
    assert error.value.__context__ is None
