-- BR-018: preserve every observation; quarantine ALL ambiguous same-key rows.
CREATE TABLE market_outcomes AS
WITH m AS (
 SELECT *, TRY_CAST(price_date AS DATE) AS market_date, standard_variety(variety) AS canonical_variety,
 number(minimum)/kg_factor(price_unit) AS minimum_kg,
 number(modal)/kg_factor(price_unit) AS modal_kg,
 number(maximum)/kg_factor(price_unit) AS maximum_kg,
 count(*) OVER (PARTITION BY price_date,market,standard_variety(variety),commodity,state) AS candidates
 FROM input_markets
)
SELECT *, CASE WHEN candidates>1 THEN 'duplicate_market_candidate'
 WHEN market_date IS NULL OR canonical_variety IS NULL OR market IS NULL
 OR commodity IS NULL OR state IS NULL OR source IS NULL OR TRY_CAST(acquired_date AS DATE) IS NULL
 THEN 'missing_market_provenance'
 WHEN minimum_kg IS NULL OR modal_kg IS NULL OR maximum_kg IS NULL OR minimum_kg<=0
 OR minimum_kg>modal_kg OR modal_kg>maximum_kg THEN 'invalid_market_prices'
 ELSE NULL END AS quarantine_reason FROM m;
CREATE TABLE fact_market_daily AS SELECT observation_id,market_date,market,
 canonical_variety AS variety,minimum_kg,modal_kg,maximum_kg,source,
 CAST(acquired_date AS DATE) AS acquired_date,minimum AS original_minimum,
 modal AS original_modal,maximum AS original_maximum,price_unit AS original_price_unit
 FROM market_outcomes WHERE quarantine_reason IS NULL;
ALTER TABLE fact_market_daily ADD PRIMARY KEY(market_date,market,variety);
-- Presence uses ALL Raver observations, including invalid/incomparable records.
-- BR-012: invalid Raver data does not authorise a Jalgaon fallback.
CREATE VIEW v_transaction_benchmarks AS
WITH selected AS (
 SELECT t.*, r.maximum_kg AS export_benchmark_price,
 CASE WHEN t.activity='procurement' THEN
 CASE WHEN p.market_date IS NOT NULL THEN 'Raver' ELSE 'Jalgaon' END END AS requested_market,
 b.market AS procurement_market,
 CASE WHEN t.channel='Local B' THEN b.minimum_kg ELSE b.modal_kg END AS procurement_benchmark_price,
 b.market='Jalgaon' AS procurement_fallback,
 b.observation_id AS procurement_observation_id, r.observation_id AS export_observation_id
 FROM fact_transaction t
 LEFT JOIN (SELECT DISTINCT market_date FROM market_outcomes WHERE market='Raver') p
 ON p.market_date=t.transaction_date
 LEFT JOIN fact_market_daily b ON t.activity='procurement' AND b.market_date=t.transaction_date AND b.variety=t.variety
 AND b.market=CASE WHEN p.market_date IS NOT NULL THEN 'Raver' ELSE 'Jalgaon' END
 LEFT JOIN fact_market_daily r ON t.activity='export_sale' AND r.market_date=t.transaction_date AND r.variety=t.variety AND r.market='Raver'
)
SELECT *, CASE WHEN activity='procurement' THEN procurement_benchmark_price IS NULL END AS missing_procurement_benchmark,
 CASE WHEN activity='export_sale' THEN export_benchmark_price IS NULL END AS missing_export_benchmark FROM selected;
