import json
import pytest
from row_reconciliation import (RowRef, Outcome, Correction, CheckError,
                                reconcile_rows, public_report, file_digest)

D = file_digest(b'synthetic source')
A = RowRef('R01', D, 1)
B = RowRef('R01', D, 2)
M = {'R01': (D, 1)}
OK = Outcome(A, 'unchanged', ('as_received',))
C = Correction('variety', 'variety_mapped', 'BR-021')


def test_valid_and_idempotent():
    first = reconcile_rows([A], [OK], M, [A])
    assert first == reconcile_rows([A], [OK], M, [A])
    assert first['counts'] == dict(source=1, unchanged=1, corrected=0,
                                   quarantined=0, loaded=1, difference=0)
    assert first['ledger'][0]['source_row_id'] == A.row_id


@pytest.mark.parametrize('sources,outcomes', [
    ([A], []), ([A, A], [OK]), ([A], [OK, OK]),
    ([A], [Outcome(B, 'unchanged', ('as_received',))]),
    ([A], [Outcome(A, 'invalid', ('as_received',))]),
    ([A], [Outcome(A, 'corrected', ())]),
    ([A], [Outcome(A, 'quarantined', ())]),
    ([A], [Outcome(A, 'corrected', ('variety_mapped',))]),
    ([A], [Outcome(A, 'quarantined', ('private name',))]),
    ([A], [Outcome(A, 'unchanged', ('as_received',), ('BR-999',))]),
    ([A], [Outcome(A, 'unchanged', ('as_received',), corrections=(C,))]),
])
def test_invalid_accounting(sources, outcomes):
    with pytest.raises(CheckError):
        reconcile_rows(sources, outcomes, M)


def test_multiple_corrections():
    changes = (C, Correction('quantity', 'unit_converted', 'BR-002'))
    decision = Outcome(A, 'corrected', ('variety_mapped', 'unit_converted'),
                       ('BR-021', 'BR-002'), changes)
    report = reconcile_rows([A], [decision], M, [A])
    assert report['counts']['corrected'] == 1
    assert len(report['ledger'][0]['corrections']) == 2


@pytest.mark.parametrize('loaded', [[], [A, A], [B]])
def test_storage_identity(loaded):
    with pytest.raises(CheckError):
        reconcile_rows([A], [OK], M, loaded)


def test_empty_explicit_register():
    result = reconcile_rows([], [], {'R01': (D, 0)}, [])
    assert result['counts']['source'] == result['counts']['difference'] == 0


def test_missing_register_inventory():
    with pytest.raises(CheckError):
        reconcile_rows([A], [OK], {'R01': (D, 1), 'R02': (D, 1)})


def test_wrong_source_version():
    with pytest.raises(CheckError):
        reconcile_rows([A], [OK], {'R01': (file_digest(b'changed'), 1)})


def test_combined_synthetic():
    other = RowRef('R02', file_digest(b'other synthetic file'), 1)
    quarantine = Outcome(other, 'quarantined', ('duplicate',), ('BR-016',))
    result = reconcile_rows([other, A], [quarantine, OK],
                            {'R01': (D, 1), 'R02': (other.file_id, 1)}, [A])
    assert result['counts']['source'] == 2
    assert result['counts']['quarantined'] == 1
    assert all(r['difference'] == 0 for r in result['registers'].values())


def test_privacy(capsys):
    report = reconcile_rows([A], [OK], M)
    text = json.dumps(public_report(report))
    assert D not in text and A.row_id not in text and 'ledger' not in text
    with pytest.raises(CheckError) as error:
        reconcile_rows([A], [Outcome(A, 'quarantined', ('FAKE_PERSON_017',))], M)
    assert 'FAKE_PERSON_017' not in str(error.value)
    assert capsys.readouterr().out == ''
