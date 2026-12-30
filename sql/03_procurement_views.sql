-- BR-013 positive gap means purchase price above the authorised reference.
CREATE VIEW v_procurement AS SELECT *,rate_inr_kg-procurement_benchmark_price AS procurement_price_gap
 FROM v_transaction_benchmarks WHERE activity='procurement';
-- BR-004 same complete-rate subset; consumers must preserve coverage.
CREATE VIEW v_procurement_daily AS SELECT transaction_date,channel,variety,
 count(*) AS row_count,sum(quantity_kg) AS total_kg,
 sum(quantity_kg) FILTER (WHERE rate_inr_kg IS NOT NULL) AS priced_kg,
 sum(gross_transaction_value) AS purchase_value,
 sum(gross_transaction_value)/nullif(sum(quantity_kg) FILTER (WHERE rate_inr_kg IS NOT NULL),0) AS weighted_rate_kg,
 sum(quantity_kg) FILTER (WHERE procurement_price_gap IS NOT NULL) AS benchmark_matched_kg,
 sum(procurement_price_gap*quantity_kg)/nullif(sum(quantity_kg) FILTER (WHERE procurement_price_gap IS NOT NULL),0) AS weighted_gap_kg
 FROM v_procurement GROUP BY ALL;
