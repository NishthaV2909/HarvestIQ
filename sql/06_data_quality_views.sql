-- Access-controlled lineage. Publish only reviewed aggregates, never this ledger.
CREATE VIEW v_data_quality AS SELECT transaction_id,register,file_id,record_no,
 state AS upstream_state,reason AS upstream_reason,final_state,quarantine_reason,
 rate_inr_kg IS NULL AS missing_rate,
 due_date IS NULL AS missing_due_date FROM transaction_outcomes;
CREATE VIEW v_market_quality AS SELECT observation_id,quarantine_reason FROM market_outcomes;
CREATE VIEW v_reconciliation AS
WITH counts AS (
 SELECT register,file_id,count(*) AS outcome_rows,
 count(*) FILTER (WHERE final_state='unchanged') AS unchanged_rows,
 count(*) FILTER (WHERE final_state='corrected') AS corrected_rows,
 count(*) FILTER (WHERE final_state='quarantined') AS quarantined_rows
 FROM transaction_outcomes GROUP BY ALL
), loaded AS (SELECT register,file_id,count(*) AS loaded_rows FROM fact_transaction GROUP BY ALL)
SELECT m.*,coalesce(c.outcome_rows,0) AS outcome_rows,
 coalesce(c.unchanged_rows,0) AS unchanged_rows,coalesce(c.corrected_rows,0) AS corrected_rows,
 coalesce(c.quarantined_rows,0) AS quarantined_rows,coalesce(l.loaded_rows,0) AS loaded_rows,
 m.source_rows-coalesce(c.outcome_rows,0) AS difference,
 coalesce(l.loaded_rows,0)-coalesce(c.unchanged_rows,0)-coalesce(c.corrected_rows,0) AS loaded_difference
FROM source_manifest m LEFT JOIN counts c USING(register,file_id) LEFT JOIN loaded l USING(register,file_id);
