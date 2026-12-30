"""Synthetic fixtures only; no private identifiers, source names or client records."""
import json
from pathlib import Path
import subprocess
import sys

import duckdb
import pytest

from build_analytics import AnalyticsError, build_database, read_input

FARMER = 'F_' + 'a' * 64
DIGEST = 'b' * 64


def transaction(**changes):
    row = dict(register='R01',file_id=DIGEST,record_no=1,state='unchanged',
               reason='as_received',farmer_code=FARMER,activity='procurement',
               channel='Export',TXN_DATE='2026-01-10',QTY='1000',UNIT='Kg',
               RATE='18',rate_unit='kg',VARIETY='G-9')
    row.update(changes)
    row.setdefault('duplicate_key', 'D%d%06d' % (int(row['register'][1:]),row['record_no']))
    return row


def market(**changes):
    row = dict(observation_id='M1',price_date='2026-01-10',market='Raver',
               variety='G-9',commodity='Banana',state='Maharashtra',
               minimum='1500',modal='2000',maximum='3000',price_unit='quintal',
               source='synthetic',acquired_date='2026-01-11')
    row.update(changes)
    return row


def export(**changes):
    row = transaction(lot_allocation_id='L1',activity='export_sale',RATE='35',REJECT_KG='10',
                      gross_quantity_kg='1000',bought_quantity_kg='1000',
                      processed_quantity_kg='950',local_b_rate_kg='15',
                      allocated_procurement_cost='18000',other_documented_cost='0')
    row.update(changes)
    if 'duplicate_key' not in changes:
        row['duplicate_key'] = 'D%d%06d' % (int(row['register'][1:]),row['record_no'])
    return row


def snapshot(tmp_path, rows=None, markets=None, manifest=None):
    rows = [transaction()] if rows is None else rows
    markets = [market()] if markets is None else markets
    if manifest is None:
        manifest = {'R01': {'file_id': DIGEST, 'rows': len(rows)}}
    path = tmp_path / 'analytics.duckdb'
    result = build_database(rows, markets, manifest, path)
    return duckdb.connect(str(path),read_only=True), result


def value(con, expression, view='v_export'):
    return con.execute('SELECT ' + expression + ' FROM ' + view).fetchone()[0]


def test_schema_and_valid_ingestion(tmp_path):
    con, result = snapshot(tmp_path)
    try:
        tables = {r[0] for r in con.execute('SHOW TABLES').fetchall()}
        assert {'fact_transaction','fact_market_daily','dim_farmer','dim_date','dim_market',
                'dim_variety','dim_channel','v_procurement','v_export','v_payment','v_reconciliation'} <= tables
        assert result == dict(source_rows=1,loaded_rows=1,quarantined_rows=0,reconciliation_difference=0)
        assert value(con,'quantity_kg','fact_transaction') == 1000
        assert value(con,'rate_inr_kg','fact_transaction') == 18
        assert value(con,'gross_transaction_value','fact_transaction') == 18000
        assert con.execute("SELECT data_type FROM information_schema.columns WHERE table_name='fact_transaction' AND column_name='transaction_date'").fetchone()[0] == 'DATE'
    finally:
        con.close()


@pytest.mark.parametrize('channel,benchmark',[('Export',20),('Local A',20),('Local B',15)])
def test_channel_procurement_reference(tmp_path,channel,benchmark):
    con,_ = snapshot(tmp_path,[transaction(channel=channel)])
    try:
        assert value(con,'procurement_benchmark_price','v_procurement') == benchmark
        assert value(con,'procurement_price_gap','v_procurement') == 18-benchmark
        assert value(con,'procurement_market','v_procurement') == 'Raver'
    finally: con.close()


@pytest.mark.parametrize('channel,benchmark',[('Export',20),('Local A',20),('Local B',15)])
def test_procurement_jalgaon_fallback(tmp_path,channel,benchmark):
    con,_ = snapshot(tmp_path,[transaction(channel=channel)],[market(market='Jalgaon')])
    try:
        assert value(con,'procurement_benchmark_price','v_procurement') == benchmark
        assert value(con,'procurement_fallback','v_procurement') is True
    finally: con.close()


def test_export_no_fallback(tmp_path):
    con,_ = snapshot(tmp_path,[export()],[market(market='Jalgaon')])
    try:
        assert value(con,'export_benchmark_price') is None
        assert value(con,'export_price_gap') is None
        assert value(con,'missing_export_benchmark') is True
    finally: con.close()


@pytest.mark.parametrize('rejection',['0','20','21','50'])
def test_export_benchmark_precedes_rejection(tmp_path,rejection):
    con,_ = snapshot(tmp_path,[export(REJECT_KG=rejection)])
    try:
        assert value(con,'export_benchmark_price') == 30
        assert value(con,'export_price_gap') == 5
    finally: con.close()


@pytest.mark.parametrize('rejection,unit,expected',[
    ('20',None,200),('20.01',None,20.01),('21',None,21),('5','kg',5),
    ('21','%',210),('21% ',None,None),('21%',None,210),('2','carton',26),
    ('2','quintal',200),('100','percent',1000)])
def test_rejection_rules(tmp_path,rejection,unit,expected):
    if expected is None:
        with pytest.raises(AnalyticsError): snapshot(tmp_path,[export(REJECT_KG=rejection,rejection_unit=unit)])
        return
    con,_ = snapshot(tmp_path,[export(REJECT_KG=rejection,rejection_unit=unit)])
    try:
        assert float(value(con,'rejected_kg')) == pytest.approx(expected)
        assert float(value(con,'accepted_kg')) == pytest.approx(1000-expected)
    finally: con.close()


@pytest.mark.parametrize('qty,unit,expected',[('10','Cartons',130),('5','Qtl',500),('2','Kg',2)])
def test_quantity_units(tmp_path,qty,unit,expected):
    con,_ = snapshot(tmp_path,[transaction(QTY=qty,UNIT=unit)])
    try: assert value(con,'quantity_kg','fact_transaction') == expected
    finally: con.close()


@pytest.mark.parametrize('rate,unit,expected',[('49.99',None,49.99),('50',None,50/13),
    ('600',None,600/13),('600.01',None,600.01/100),('650','kg',650),
    ('650','carton',50),('2500','quintal',25)])
def test_rate_thresholds_transcribed_not_brd_verified(tmp_path,rate,unit,expected):
    con,_ = snapshot(tmp_path,[transaction(RATE=rate,rate_unit=unit)])
    try: assert value(con,'rate_inr_kg','fact_transaction') == pytest.approx(expected)
    finally: con.close()


def test_export_financial_sequence_and_packhouse_basis(tmp_path):
    con,_ = snapshot(tmp_path,[export()])
    try:
        assert value(con,'accepted_export_revenue') == 31500
        assert value(con,'export_value_per_kg_bought') == 31.5
        assert value(con,'secondary_export_value_per_standard_carton') == pytest.approx(455)
        assert value(con,'packhouse_cost') == 2850  # processed, not bought or accepted
        assert value(con,'salvage_revenue') == 1500
        assert value(con,'recorded_cost_margin') == 12150
        assert value(con,'count(*)','v_export') == 1
        assert value(con,'export_value_per_kg_bought','v_export_daily') == 31.5
    finally: con.close()


@pytest.mark.parametrize('changes,field',[
    ({'REJECT_KG':None},'salvage_revenue'),({'gross_quantity_kg':None,'REJECT_KG':None},'accepted_kg'),
    ({'bought_quantity_kg':'0'},'export_value_per_kg_bought'),
    ({'bought_quantity_kg':None},'export_value_per_kg_bought'),
    ({'processed_quantity_kg':None},'packhouse_cost'),
    ({'local_b_rate_kg':None},'salvage_revenue'),
    ({'allocated_procurement_cost':None},'recorded_cost_margin'),
    ({'other_documented_cost':None},'recorded_cost_margin'),
    ({'RATE':None},'accepted_export_revenue')])
def test_missing_financial_fields_are_unavailable(tmp_path,changes,field):
    con,_ = snapshot(tmp_path,[export(**changes)])
    try: assert value(con,field) is None
    finally: con.close()


def test_zero_rejection_needs_no_salvage_price(tmp_path):
    con,_ = snapshot(tmp_path,[export(REJECT_KG='0',local_b_rate_kg=None)])
    try: assert value(con,'salvage_revenue') == 0
    finally: con.close()


@pytest.mark.parametrize('changes',[
    {'QTY':'0'}, {'QTY':'-1'}, {'QTY':None}, {'TXN_DATE':'2026-02-30'},
    {'REJECT_KG':'-1'}, {'REJECT_KG':'1001','rejection_unit':'kg'},
    {'REJECT_KG':'101','rejection_unit':'%'}, {'REJECT_KG':'5%','rejection_unit':'kg'},
    {'RATE':'-1'}, {'RATE':'999999999999999999999999999999'},
    {'gross_quantity_kg':None}, {'local_b_rate_kg':'0'},
    {'processed_quantity_kg':'-1'}, {'channel':'Local A'}, {'due_date':'2026-02-30'}])
def test_invalid_records_remain_in_outcomes(tmp_path,changes):
    con,result = snapshot(tmp_path,[export(**changes)])
    try:
        assert result['quarantined_rows'] == 1
        assert value(con,'count(*)','fact_transaction') == 0
        assert value(con,'count(*)','transaction_outcomes') == 1
        assert value(con,'difference','v_reconciliation') == 0
    finally: con.close()


def test_duplicate_transaction_groups_quarantine_all_and_preserve_review(tmp_path):
    rows = [transaction(duplicate_key='D1'),transaction(record_no=2,duplicate_key='D1')]
    con,result = snapshot(tmp_path,rows)
    try:
        assert result['quarantined_rows'] == 2
        assert value(con,'count(*)','transaction_outcomes') == 2
        assert value(con,'quarantine_reason','transaction_outcomes') == 'duplicate_candidate'
    finally: con.close()


def test_equal_economics_are_not_automatically_duplicates(tmp_path):
    con,result = snapshot(tmp_path,[transaction(),transaction(record_no=2)])
    try: assert result['loaded_rows'] == 2
    finally: con.close()


def test_duplicate_market_no_multiplication_or_fallback(tmp_path):
    markets = [market(),market(observation_id='M2',modal='2100'),market(observation_id='M3',market='Jalgaon')]
    con,_ = snapshot(tmp_path,[export()],markets)
    try:
        assert value(con,'count(*)','v_transaction_benchmarks') == 1
        assert value(con,'export_benchmark_price') is None
        assert value(con,'procurement_benchmark_price') is None
        assert value(con,'count(*)','market_outcomes') == 3
    finally: con.close()


@pytest.mark.parametrize('markets', [[], [market(minimum='3100')], [market(modal=None)]])
def test_missing_invalid_market_prices(tmp_path,markets):
    con,_ = snapshot(tmp_path,[export()],markets)
    try: assert value(con,'missing_export_benchmark') is True
    finally: con.close()


@pytest.mark.parametrize('paid,expected',[('2026-01-08',-2),('2026-01-15',5),(None,None)])
def test_payment_due_date_not_transaction_date(tmp_path,paid,expected):
    con,_ = snapshot(tmp_path,[transaction(due_date='2026-01-10',PAY_DATE=paid,invoice_amount='100',paid_amount='40')])
    try:
        assert value(con,'payment_delay_days','v_payment') == expected
        assert value(con,'outstanding_payment_amount','v_payment') == 60
        assert value(con,'settled_days_overdue','v_payment') == (None if expected is None else max(0,expected))
    finally: con.close()


def test_missing_due_date_and_amount_not_zero(tmp_path):
    con,_ = snapshot(tmp_path,[transaction(PAY_DATE='2026-01-15')])
    try:
        assert value(con,'payment_delay_days','v_payment') is None
        assert value(con,'outstanding_payment_amount','v_payment') is None
    finally: con.close()


def test_variety_original_preserved(tmp_path):
    con,_ = snapshot(tmp_path,[transaction(VARIETY='Jain G-9')])
    try:
        assert value(con,'variety','fact_transaction') == 'G-9'
        assert value(con,'original_variety','fact_transaction') == 'Jain G-9'
    finally: con.close()


@pytest.mark.parametrize('changes',[{'PARTY_NAME':'PRIVATE_SENTINEL'}, {'farmer_code':'PRIVATE_SENTINEL'},
    {'VARIETY':'PRIVATE_SENTINEL'}, {'QTY':'PRIVATE_SENTINEL'}, {'MOBILE':'PRIVATE_SENTINEL'}])
def test_privacy_rejection_fixed_errors(tmp_path,changes,capsys):
    with pytest.raises(AnalyticsError) as error: snapshot(tmp_path,[transaction(**changes)])
    assert 'PRIVATE_SENTINEL' not in str(error.value)
    assert capsys.readouterr() == ('','')


def test_no_raw_identity_columns_in_any_relation(tmp_path):
    con,_ = snapshot(tmp_path,[transaction()])
    try:
        columns = {r[0].lower() for r in con.execute('SELECT column_name FROM information_schema.columns').fetchall()}
        assert not {'party_name','party_code','mobile','village','remarks','container','txn_no'} & columns
    finally: con.close()


def test_exact_manifest_identity_not_just_counts(tmp_path):
    manifest = {'R01':dict(file_id=DIGEST,rows=1)}
    with pytest.raises(AnalyticsError,match='manifest_identity_mismatch'):
        snapshot(tmp_path,[transaction(record_no=2)],manifest=manifest)
    with pytest.raises(AnalyticsError,match='duplicate_source_identity'):
        snapshot(tmp_path,[transaction(),transaction()],manifest=manifest)


def test_twelve_synthetic_registers_and_repeatable_build(tmp_path):
    rows = [transaction(register='R%02d'%n) for n in range(1,13)]
    manifest = {r['register']: dict(file_id=DIGEST,rows=1) for r in rows}
    con,result = snapshot(tmp_path,rows,manifest=manifest)
    before = con.execute('SELECT * FROM v_reconciliation ORDER BY register').fetchall()
    con.close()
    con,again = snapshot(tmp_path,rows,manifest=manifest)
    try:
        assert result == again
        assert result['source_rows'] == result['loaded_rows'] == 12
        assert con.execute('SELECT * FROM v_reconciliation ORDER BY register').fetchall() == before
        assert value(con,'sum(difference)','v_reconciliation') == 0
    finally: con.close()


def test_upstream_test_quarantine_preserved(tmp_path):
    con,result = snapshot(tmp_path,[transaction(state='quarantined',reason='test_row')])
    try:
        assert result['quarantined_rows'] == 1
        assert value(con,'quarantine_reason','v_data_quality') == 'upstream_test_row'
    finally: con.close()


def test_weighted_rates_with_coverage(tmp_path):
    con,_ = snapshot(tmp_path,[transaction(QTY='10',RATE='10'),
        transaction(record_no=2,QTY='90',RATE='20'),transaction(record_no=3,QTY='50',RATE=None)])
    try:
        assert value(con,'weighted_rate_kg','v_procurement_daily') == 19
        assert value(con,'total_kg','v_procurement_daily') == 150
        assert value(con,'priced_kg','v_procurement_daily') == 100
    finally: con.close()


def test_empty_manifest_declared_register(tmp_path):
    con,result = snapshot(tmp_path,[],[],{'R01':dict(file_id=DIGEST,rows=0)})
    try:
        assert result['source_rows'] == 0
        assert value(con,'difference','v_reconciliation') == 0
    finally: con.close()


def test_atomic_failed_build_preserves_previous_output(tmp_path,monkeypatch):
    con,_ = snapshot(tmp_path)
    con.close()
    import build_analytics
    broken = tmp_path/'sql'
    broken.mkdir()
    for path in build_analytics.SQL_DIR.glob('*.sql'):
        (broken/path.name).write_text(path.read_text())
    with (broken/'03_procurement_views.sql').open('a') as target:
        target.write('\nINVALID SQL;')
    monkeypatch.setattr(build_analytics,'SQL_DIR',broken)
    with pytest.raises(AnalyticsError,match='analytical_build_failed'): snapshot(tmp_path)
    with duckdb.connect(str(tmp_path/'analytics.duckdb')) as con:
        assert value(con,'count(*)','fact_transaction') == 1


def test_parquet_and_cli_json_inputs(tmp_path):
    import pyarrow as pa
    import pyarrow.parquet as pq
    parquet = tmp_path/'transactions.parquet'
    pq.write_table(pa.Table.from_pylist([transaction()]),parquet)
    assert read_input(parquet) == [transaction()]
    markets = tmp_path/'markets.json'
    markets.write_text(json.dumps([market()]))
    manifest = tmp_path/'manifest.json'
    manifest.write_text(json.dumps({'R01':dict(file_id=DIGEST,rows=1)}))
    process = subprocess.run([sys.executable,'build_analytics.py','--transactions',str(parquet),
        '--markets',str(markets),'--manifest',str(manifest),'--output',str(tmp_path/'cli.duckdb')],
        cwd=Path(__file__).resolve().parents[1],capture_output=True,text=True)
    assert process.returncode == 0,process.stderr
    assert json.loads(process.stdout)['loaded_rows'] == 1
    assert FARMER not in process.stdout


def test_missing_duplicate_assessment_held_for_review(tmp_path):
    con,result = snapshot(tmp_path,[transaction(duplicate_key=None)])
    try:
        assert result['quarantined_rows'] == 1
        assert value(con,'quarantine_reason','v_data_quality') == 'missing_duplicate_assessment'
    finally: con.close()


def test_duplicate_lot_allocation_prevents_double_counting(tmp_path):
    con,result = snapshot(tmp_path,[export(),export(record_no=2)])
    try:
        assert result['quarantined_rows'] == 2
        assert value(con,'count(*)','v_export') == 0
        assert value(con,'quarantine_reason','v_data_quality') == 'duplicate_lot_allocation'
    finally: con.close()


def test_unlinked_sale_keeps_benchmark_but_no_financial_realisation(tmp_path):
    con,_ = snapshot(tmp_path,[export(lot_allocation_id=None)])
    try:
        assert value(con,'export_price_gap') == 5
        assert value(con,'accepted_export_revenue') is None
        assert value(con,'salvage_revenue') is None
        assert value(con,'packhouse_cost') is None
        assert value(con,'realisation_unavailable_reason') == 'missing_verified_lot_allocation'
    finally: con.close()


def test_raver_incomplete_variety_blocks_fallback(tmp_path):
    con,_ = snapshot(tmp_path,[transaction()],
        [market(variety=None),market(observation_id='M2',market='Jalgaon')])
    try: assert value(con,'procurement_benchmark_price','v_procurement') is None
    finally: con.close()


def test_relationship_keys_and_dense_dates(tmp_path):
    con,_ = snapshot(tmp_path,[transaction(due_date='2026-01-15')])
    try:
        assert value(con,'count(*)','dim_date') == 6
        assert con.execute('''SELECT count(*) FROM fact_transaction t
            JOIN dim_date d ON d.date_key=t.transaction_date
            JOIN dim_channel c USING(channel) JOIN dim_variety v USING(variety)
            JOIN dim_farmer f USING(farmer_code)''').fetchone()[0] == 1
        assert value(con,'rule_version','build_metadata') == 'week3-v1'
    finally: con.close()


def test_output_permissions(tmp_path):
    con,_ = snapshot(tmp_path)
    con.close()
    assert (tmp_path/'analytics.duckdb').stat().st_mode & 0o777 == 0o600
    assert not list(tmp_path.glob('.analytics-*'))


def test_duplicate_market_identity_fails_explicitly(tmp_path):
    with pytest.raises(AnalyticsError,match='duplicate_observation_identity'):
        snapshot(tmp_path,markets=[market(),market()])


def test_distinct_market_days_never_multiply_transactions(tmp_path):
    con,_ = snapshot(tmp_path,markets=[market(),market(observation_id='M2',price_date='2026-01-11')])
    try: assert value(con,'count(*)','v_transaction_benchmarks') == 1
    finally: con.close()


def test_processed_quantity_cannot_exceed_gross(tmp_path):
    con,result = snapshot(tmp_path,[export(processed_quantity_kg='1001')])
    try: assert result['quarantined_rows'] == 1
    finally: con.close()


def test_primary_export_aggregation_is_weighted_by_bought_quantity(tmp_path):
    con,_ = snapshot(tmp_path,[export(),export(record_no=2,lot_allocation_id='L2',
        QTY='100',gross_quantity_kg='100',bought_quantity_kg='100',processed_quantity_kg='100',
        RATE='20',allocated_procurement_cost='100',REJECT_KG='0')])
    try:
        assert value(con,'export_value_per_kg_bought','v_export_daily') == pytest.approx(33500/1100)
        assert value(con,'covered_bought_kg','v_export_daily') == 1100
    finally: con.close()


def test_export_sale_never_exposes_procurement_comparison(tmp_path):
    con,_ = snapshot(tmp_path,[export()],[market(market='Jalgaon')])
    try:
        assert value(con,'requested_market') is None
        assert value(con,'procurement_benchmark_price') is None
        assert value(con,'procurement_market') is None
        assert value(con,'procurement_observation_id') is None
        assert value(con,'missing_procurement_benchmark') is None
    finally: con.close()


def test_mixed_exclusive_row_outcomes(tmp_path):
    con,result = snapshot(tmp_path,[transaction(),transaction(record_no=2,VARIETY='Jain G-9'),
        transaction(record_no=3,state='quarantined',reason='test_row')])
    try:
        assert result == dict(source_rows=3,loaded_rows=2,quarantined_rows=1,reconciliation_difference=0)
        assert con.execute('SELECT source_rows,unchanged_rows,corrected_rows,quarantined_rows,loaded_rows,difference,loaded_difference FROM v_reconciliation').fetchone() == (3,1,1,1,2,0,0)
    finally: con.close()


def test_excess_input_precision_is_not_silently_rounded(tmp_path):
    with pytest.raises(AnalyticsError,match='input_value_rejected'):
        snapshot(tmp_path,[transaction(QTY='1.123456789')])


def test_reviewed_original_can_load_after_upstream_duplicate_resolution(tmp_path):
    con,result = snapshot(tmp_path,[transaction(duplicate_key='D1'),
        transaction(record_no=2,duplicate_key='D1',state='quarantined',reason='duplicate')])
    try:
        assert result['loaded_rows'] == 1
        assert result['quarantined_rows'] == 1
        assert value(con,'quarantine_reason','v_data_quality') is None
    finally: con.close()
