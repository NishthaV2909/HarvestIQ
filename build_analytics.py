"""Build an isolated, privacy-screened DuckDB snapshot from reviewed adapter outputs."""
import argparse
import json
import hashlib
import os
from pathlib import Path
import re
import tempfile

import duckdb

SQL_DIR = Path(__file__).resolve().parent / 'sql'
# Raw column spellings are from validation.py; lower-case extensions are an adapter
# contract, NOT a claim that these fields exist in the client registers.
TRANSACTION_COLUMNS = {
    'register': 'VARCHAR', 'file_id': 'VARCHAR', 'record_no': 'INTEGER',
    'state': 'VARCHAR', 'reason': 'VARCHAR', 'duplicate_key': 'VARCHAR',
    'lot_allocation_id': 'VARCHAR', 'farmer_code': 'VARCHAR', 'activity': 'VARCHAR', 'channel': 'VARCHAR',
    'TXN_DATE': 'VARCHAR', 'QTY': 'VARCHAR', 'UNIT': 'VARCHAR',
    'RATE': 'VARCHAR', 'rate_unit': 'VARCHAR', 'VARIETY': 'VARCHAR',
    'REJECT_KG': 'VARCHAR', 'rejection_unit': 'VARCHAR',
    'gross_quantity_kg': 'VARCHAR', 'bought_quantity_kg': 'VARCHAR',
    'processed_quantity_kg': 'VARCHAR', 'local_b_rate_kg': 'VARCHAR',
    'allocated_procurement_cost': 'VARCHAR', 'other_documented_cost': 'VARCHAR',
    'due_date': 'VARCHAR', 'PAY_DATE': 'VARCHAR', 'invoice_amount': 'VARCHAR',
    'paid_amount': 'VARCHAR',
}
MARKET_COLUMNS = {
    'observation_id': 'VARCHAR', 'price_date': 'VARCHAR', 'market': 'VARCHAR',
    'variety': 'VARCHAR', 'commodity': 'VARCHAR', 'state': 'VARCHAR',
    'minimum': 'VARCHAR', 'modal': 'VARCHAR', 'maximum': 'VARCHAR',
    'price_unit': 'VARCHAR', 'source': 'VARCHAR', 'acquired_date': 'VARCHAR',
}


class AnalyticsError(ValueError):
    """Fixed messages only; do not expose confidential input or database errors."""


def _token(value, pattern):
    return isinstance(value, str) and re.fullmatch(pattern, value) is not None


def _screen(rows, columns, market=False):
    """Reject unknown fields, arbitrary text and identity lookalikes before SQL."""
    for row in rows:
        if not isinstance(row, dict) or set(row) - columns.keys():
            raise AnalyticsError('input_schema_rejected')
        if any(v is not None and (isinstance(v, (dict, list, bool)) or len(str(v)) > 100)
               for v in row.values()):
            raise AnalyticsError('input_value_rejected')
        if market:
            domains = {'market': {'Raver', 'Jalgaon'}, 'variety': {'G-9', 'Jain G-9'},
                       'commodity': {'Banana'}, 'state': {'Maharashtra'},
                       'price_unit': {'kg', 'quintal'},
                       'source': {'Agmarknet', 'CEDA', 'data.gov.in', 'synthetic'}}
            if not _token(row.get('observation_id'), r'M[0-9]{1,12}'):
                raise AnalyticsError('market_identity_rejected')
        else:
            domains = {'state': {'unchanged', 'corrected', 'quarantined'},
                       'reason': {'as_received', 'validated', 'duplicate', 'test_row',
                                  'invalid_value', 'unresolved', 'missing_required'},
                       'activity': {'procurement', 'export_sale', 'local_sale'},
                       'channel': {'Export', 'Local A', 'Local B'},
                       'VARIETY': {'G-9', 'Jain G-9'},
                       'UNIT': {'kg', 'Kg', 'carton', 'cartons', 'Cartons', 'qtl', 'Qtl',
                                'quintal', 'quintals'},
                       'rate_unit': {'kg', 'carton', 'quintal'},
                       'rejection_unit': {'kg', '%', 'percent', 'carton', 'quintal'}}
            if not _token(row.get('farmer_code') or '', r'F_[0-9a-f]{64}|'):
                raise AnalyticsError('farmer_code_rejected')
            if not _token(row.get('lot_allocation_id') or '', r'L[0-9]{1,12}|'):
                raise AnalyticsError('lot_allocation_rejected')
            if not _token(row.get('duplicate_key') or '', r'D[0-9]{1,12}|'):
                raise AnalyticsError('duplicate_key_rejected')
        for key, domain in domains.items():
            if row.get(key) not in (None, '') and row[key] not in domain:
                raise AnalyticsError('unreviewed_category')
        for key, value in row.items():
            if value in (None, '') or key in domains or key in {
                    'register', 'file_id', 'record_no', 'farmer_code',
                    'duplicate_key', 'lot_allocation_id', 'observation_id'}:
                continue
            pattern = (r'\d{4}-\d{2}-\d{2}' if key in {
                'TXN_DATE', 'PAY_DATE', 'due_date', 'price_date', 'acquired_date'}
                else r'[+-]?[0-9]+(?:\.[0-9]{1,8})?%?' if key == 'REJECT_KG'
                else r'[+-]?[0-9]+(?:\.[0-9]{1,8})?')
            if not _token(str(value), pattern):
                raise AnalyticsError('input_value_rejected')


def _manifest_check(rows, manifest):
    from row_reconciliation import RowRef, _row
    if not isinstance(manifest, dict) or not manifest:
        raise AnalyticsError('manifest_rejected')
    expected = set()
    for register, entry in manifest.items():
        if (not isinstance(entry, dict) or set(entry) != {'file_id', 'rows'}
                or type(entry['rows']) is not int or entry['rows'] < 0):
            raise AnalyticsError('manifest_rejected')
        _row(RowRef(register, entry['file_id'], 1))
        expected.update((register, entry['file_id'], n) for n in range(1, entry['rows'] + 1))
    seen = set()
    for row in rows:
        ref = RowRef(row.get('register'), row.get('file_id'), row.get('record_no'))
        _row(ref)
        key = (ref.register, ref.file_id, ref.record_no)
        if key in seen:
            raise AnalyticsError('duplicate_source_identity')
        seen.add(key)
    if expected != seen:
        raise AnalyticsError('manifest_identity_mismatch')


def _load(con, name, columns, rows):
    con.execute('CREATE TABLE ' + name + ' (' + ','.join(
        '"' + k + '" ' + v for k, v in columns.items()) + ')')
    if rows:
        con.executemany('INSERT INTO ' + name + ' VALUES (' + ','.join(
            '?' for _ in columns) + ')', [[None if r.get(k) in (None, '') else r[k] for k in columns] for r in rows])


def build_database(transactions, markets, manifest, output):
    """Atomic replacement after exact source-identity and SQL readback checks.

    Adapter must certify disjoint lot/cost allocations, comparable G-9 grain,
    reviewed upstream decisions and opaque duplicate groups from FULL raw rows.
    No business transaction-number deduplication or guessed linkage is performed.
    """
    transactions, markets = list(transactions), list(markets)
    _screen(transactions, TRANSACTION_COLUMNS)
    _screen(markets, MARKET_COLUMNS, market=True)
    _manifest_check(transactions, manifest)
    if len({r['observation_id'] for r in markets}) != len(markets):
        raise AnalyticsError('duplicate_observation_identity')
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    private_directory = Path(tempfile.mkdtemp(prefix='.analytics-', dir=output.parent))
    temporary = str(private_directory / 'snapshot.duckdb')
    con = None
    failed = False
    try:
        con = duckdb.connect(temporary)
        con.execute('BEGIN')
        _load(con, 'input_transactions', TRANSACTION_COLUMNS, transactions)
        _load(con, 'input_markets', MARKET_COLUMNS, markets)
        con.execute('CREATE TABLE source_manifest(register VARCHAR PRIMARY KEY, file_id VARCHAR, source_rows BIGINT)')
        con.executemany('INSERT INTO source_manifest VALUES (?,?,?)',
                        [(r, e['file_id'], e['rows']) for r, e in sorted(manifest.items())])
        scripts = sorted(SQL_DIR.glob('*.sql'))
        if [p.name for p in scripts] != [
                '01_create_tables.sql', '02_market_benchmarks.sql', '03_procurement_views.sql',
                '04_export_views.sql', '05_payment_views.sql', '06_data_quality_views.sql']:
            raise AnalyticsError('sql_inventory_failed')
        sql_bytes = b''.join(p.read_bytes() for p in scripts)
        con.execute('CREATE TABLE build_metadata(rule_version VARCHAR, sql_sha256 VARCHAR)')
        con.execute('INSERT INTO build_metadata VALUES (?,?)',
                    ['week3-v1', hashlib.sha256(sql_bytes).hexdigest()])
        for path in scripts:
            con.execute(path.read_text())
        if con.execute('SELECT count(*) FROM v_reconciliation WHERE difference <> 0 OR loaded_difference <> 0').fetchone()[0]:
            raise AnalyticsError('reconciliation_failed')
        n, quantity, value = con.execute('SELECT count(*),sum(quantity_kg),sum(gross_transaction_value) FROM fact_transaction').fetchone()
        joined = con.execute('SELECT count(*),sum(quantity_kg),sum(gross_transaction_value) FROM v_transaction_benchmarks').fetchone()
        if con.execute('''SELECT count(*) FROM fact_transaction t
            LEFT JOIN dim_farmer f USING(farmer_code)
            LEFT JOIN dim_channel c USING(channel)
            LEFT JOIN dim_variety v USING(variety)
            LEFT JOIN dim_date d ON d.date_key=t.transaction_date
            WHERE f.farmer_code IS NULL OR c.channel IS NULL OR v.variety IS NULL OR d.date_key IS NULL''').fetchone()[0]:
            raise AnalyticsError('relationship_check_failed')
        if con.execute('''SELECT count(*) FROM (
            SELECT transaction_id FROM fact_transaction
            EXCEPT SELECT transaction_id FROM transaction_outcomes WHERE final_state<>'quarantined'
            )''').fetchone()[0] or n != con.execute(
                "SELECT count(*) FROM transaction_outcomes WHERE final_state<>'quarantined'").fetchone()[0]:
            raise AnalyticsError('loaded_identity_failed')
        if (n, quantity, value) != joined:
            raise AnalyticsError('join_control_failed')
        con.execute('COMMIT')
        con.close()
        con = None
        os.chmod(temporary, 0o600)
        os.replace(temporary, output)
    except Exception:
        failed = True
    finally:
        if con is not None:
            con.close()
        Path(temporary).unlink(missing_ok=True)
        Path(temporary + '.wal').unlink(missing_ok=True)
        private_directory.rmdir()
    if failed:
        raise AnalyticsError('analytical_build_failed')
    return {'source_rows': len(transactions), 'loaded_rows': n,
            'quarantined_rows': len(transactions) - n, 'reconciliation_difference': 0}


def read_input(path):
    """Only reviewed JSON row lists or Parquet adapters; never raw registers."""
    path = Path(path)
    failed = False
    try:
        if path.suffix == '.json':
            rows = json.loads(path.read_text())
        elif path.suffix == '.parquet':
            import pyarrow.parquet as pq
            rows = pq.read_table(path).to_pylist()
        else:
            raise ValueError()
        if not isinstance(rows, list):
            raise ValueError()
    except Exception:
        failed = True
    if failed:
        raise AnalyticsError('input_read_failed')
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--transactions', required=True)
    parser.add_argument('--markets', required=True)
    parser.add_argument('--manifest', required=True)
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    failed = False
    try:
        if Path(args.output).resolve() in {Path(p).resolve() for p in (
                args.transactions, args.markets, args.manifest)}:
            raise AnalyticsError('output_overlaps_input')
        manifest = json.loads(Path(args.manifest).read_text())
        result = build_database(read_input(args.transactions), read_input(args.markets), manifest, args.output)
    except Exception:
        failed = True
    if failed:
        parser.exit(1, 'analytics_build_failed: review private adapter inputs\n')
    print(json.dumps(result, sort_keys=True))


if __name__ == '__main__':
    main()
