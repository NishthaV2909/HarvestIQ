-- Canonical primitive conversions. BR-001/002/020; thresholds are transcribed
-- from CLIENT_QUESTIONS Q1, NOT independently checked against the original BRD.
CREATE MACRO kg_factor(u) AS CASE lower(u)
 WHEN 'kg' THEN 1 WHEN 'carton' THEN 13 WHEN 'cartons' THEN 13
 WHEN 'qtl' THEN 100 WHEN 'quintal' THEN 100 WHEN 'quintals' THEN 100 END;
CREATE MACRO number(v) AS TRY_CAST(v AS DECIMAL(24,8));
CREATE MACRO standard_variety(v) AS CASE WHEN v='Jain G-9' THEN 'G-9' ELSE v END;
CREATE MACRO price_kg(v,u) AS CASE WHEN number(v)>0 THEN number(v) /
 CASE WHEN u IS NOT NULL THEN kg_factor(u)
 WHEN number(v)<50 THEN 1 WHEN number(v)<=600 THEN 13 ELSE 100 END END;
CREATE MACRO rejection_kg(v,u,g) AS CASE WHEN number(replace(v,'%',''))>=0 THEN
 CASE WHEN u IN ('%','percent') OR (u IS NULL AND (ends_with(v,'%') OR number(v)<=20))
 THEN CASE WHEN number(replace(v,'%',''))<=100 THEN number(replace(v,'%',''))/100*number(g) END
 ELSE number(v)*coalesce(kg_factor(u), CASE WHEN u IS NULL THEN 1 END) END END;

-- One row per source identity, including upstream quarantines and all candidates.
CREATE TABLE transaction_outcomes AS
WITH converted AS (
 SELECT *, register || ':' || file_id || ':' || record_no AS transaction_id,
 TRY_CAST("TXN_DATE" AS DATE) AS transaction_date,
 number("QTY")*kg_factor("UNIT") AS quantity_kg,
 price_kg("RATE",rate_unit) AS rate_inr_kg,
 standard_variety("VARIETY") AS canonical_variety,
 rejection_kg("REJECT_KG",rejection_unit,gross_quantity_kg) AS rejected_kg,
 count(*) FILTER (WHERE state<>'quarantined') OVER (PARTITION BY duplicate_key) AS duplicate_count,
 count(*) FILTER (WHERE state<>'quarantined') OVER (PARTITION BY lot_allocation_id) AS lot_count
 FROM input_transactions
), classified AS (
 SELECT *, CASE
 WHEN state IS NULL OR reason IS NULL THEN 'missing_upstream_outcome'
 WHEN state='quarantined' THEN 'upstream_' || reason
 WHEN reason NOT IN ('as_received','validated') THEN 'incompatible_upstream_outcome'
 WHEN duplicate_key IS NULL THEN 'missing_duplicate_assessment'
 WHEN lot_allocation_id IS NOT NULL AND lot_count>1 THEN 'duplicate_lot_allocation'
 WHEN duplicate_key IS NOT NULL AND duplicate_count>1 THEN 'duplicate_candidate'
 WHEN farmer_code IS NULL OR transaction_date IS NULL OR activity IS NULL OR channel IS NULL OR canonical_variety IS NULL
 THEN 'missing_required'
 WHEN (activity='export_sale' AND channel<>'Export') OR (activity='local_sale' AND channel='Export')
 THEN 'channel_conflict'
 WHEN quantity_kg IS NULL OR quantity_kg<=0 THEN 'invalid_quantity'
 WHEN "RATE" IS NOT NULL AND (rate_inr_kg IS NULL OR rate_inr_kg<=0) THEN 'invalid_rate'
 WHEN (ends_with("REJECT_KG",'%') AND rejection_unit IS NOT NULL AND rejection_unit NOT IN ('%','percent'))
 THEN 'contradictory_rejection_unit'
 WHEN "REJECT_KG" IS NOT NULL AND (rejected_kg IS NULL OR number(gross_quantity_kg) IS NULL
 OR number(gross_quantity_kg)<=0 OR rejected_kg>number(gross_quantity_kg)) THEN 'invalid_rejection'
 WHEN EXISTS (SELECT 1 FROM unnest([gross_quantity_kg,bought_quantity_kg,processed_quantity_kg,
 local_b_rate_kg,allocated_procurement_cost,other_documented_cost,invoice_amount,paid_amount]) a(v)
 WHERE v IS NOT NULL AND (number(v) IS NULL OR number(v)<0)) THEN 'invalid_extension'
 WHEN number(processed_quantity_kg)>number(gross_quantity_kg) THEN 'processed_above_gross'
 WHEN activity<>'export_sale' AND (lot_allocation_id IS NOT NULL OR gross_quantity_kg IS NOT NULL
 OR bought_quantity_kg IS NOT NULL OR processed_quantity_kg IS NOT NULL OR local_b_rate_kg IS NOT NULL
 OR allocated_procurement_cost IS NOT NULL OR other_documented_cost IS NOT NULL) THEN 'unsupported_lot_scope'
 WHEN local_b_rate_kg IS NOT NULL AND number(local_b_rate_kg)=0 THEN 'invalid_local_b_price'
 WHEN "PAY_DATE" IS NOT NULL AND TRY_CAST("PAY_DATE" AS DATE) IS NULL THEN 'invalid_payment_date'
 WHEN due_date IS NOT NULL AND TRY_CAST(due_date AS DATE) IS NULL THEN 'invalid_due_date'
 ELSE NULL END AS quarantine_reason
 FROM converted
)
SELECT *, CASE WHEN quarantine_reason IS NOT NULL THEN 'quarantined'
 WHEN state='corrected' OR "VARIETY"<>canonical_variety OR lower("UNIT")<>'kg'
 OR rate_unit IS NULL OR rate_unit<>'kg'
 OR ("REJECT_KG" IS NOT NULL AND (rejection_unit IS NULL OR rejection_unit<>'kg')) THEN 'corrected' ELSE 'unchanged' END AS final_state
FROM classified;

CREATE TABLE dim_farmer AS SELECT DISTINCT farmer_code FROM transaction_outcomes
 WHERE final_state<>'quarantined';
ALTER TABLE dim_farmer ADD PRIMARY KEY(farmer_code);
CREATE TABLE dim_variety AS SELECT DISTINCT canonical_variety AS variety FROM transaction_outcomes WHERE final_state<>'quarantined';
ALTER TABLE dim_variety ADD PRIMARY KEY(variety);
CREATE TABLE dim_channel(channel VARCHAR PRIMARY KEY);
INSERT INTO dim_channel VALUES ('Export'),('Local A'),('Local B');
CREATE TABLE dim_market(market VARCHAR PRIMARY KEY);
INSERT INTO dim_market VALUES ('Raver'),('Jalgaon');
CREATE TABLE dim_date AS
WITH dates AS (
 SELECT transaction_date d FROM transaction_outcomes
 UNION SELECT TRY_CAST(price_date AS DATE) FROM input_markets
 UNION SELECT TRY_CAST(due_date AS DATE) FROM input_transactions
 UNION SELECT TRY_CAST("PAY_DATE" AS DATE) FROM input_transactions
), bounds AS (SELECT min(d) lo,max(d) hi FROM dates)
SELECT CAST(d AS DATE) AS date_key, year(d) AS year, month(d) AS month, day(d) AS day
FROM bounds, generate_series(lo,hi,INTERVAL 1 DAY) t(d);
ALTER TABLE dim_date ADD PRIMARY KEY(date_key);

-- Canonical base measures are computed here once. Other views select these.
CREATE TABLE fact_transaction AS SELECT transaction_id, register, file_id, record_no,
 farmer_code, transaction_date, activity, channel, canonical_variety AS variety, lot_allocation_id, "VARIETY" AS original_variety,
 "QTY" AS original_quantity, "UNIT" AS original_unit, "RATE" AS original_rate, rate_unit,
 "REJECT_KG" AS original_rejection, rejection_unit, quantity_kg, rate_inr_kg,
 quantity_kg*rate_inr_kg AS gross_transaction_value,
 number(gross_quantity_kg) AS gross_quantity_kg, number(bought_quantity_kg) AS bought_quantity_kg,
 number(processed_quantity_kg) AS processed_quantity_kg, rejected_kg,
 number(gross_quantity_kg)-rejected_kg AS accepted_kg,
 CASE WHEN lot_allocation_id IS NOT NULL THEN number(processed_quantity_kg)*3 END AS packhouse_cost,
 number(local_b_rate_kg) AS local_b_rate_kg,
 number(allocated_procurement_cost) AS allocated_procurement_cost,
 number(other_documented_cost) AS other_documented_cost,
 TRY_CAST(due_date AS DATE) AS due_date, TRY_CAST("PAY_DATE" AS DATE) AS payment_date,
 number(invoice_amount) AS invoice_amount, number(paid_amount) AS paid_amount
FROM transaction_outcomes WHERE final_state<>'quarantined';
ALTER TABLE fact_transaction ADD PRIMARY KEY(transaction_id);
