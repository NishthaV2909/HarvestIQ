-- BR-022 comparison references ONLY the original sale rate and Raver maximum.
-- BR-007 this slice supports estimated, unrecorded salvage only. An adapter
-- must not also pass the corresponding Local B sale as independent revenue.
CREATE VIEW v_export AS
WITH revenue AS (
 SELECT *,rate_inr_kg-export_benchmark_price AS export_price_gap,
 CASE WHEN lot_allocation_id IS NOT NULL THEN accepted_kg*rate_inr_kg END AS accepted_export_revenue,
 CASE WHEN lot_allocation_id IS NULL THEN NULL WHEN rejected_kg=0 THEN 0 ELSE rejected_kg*local_b_rate_kg END AS salvage_revenue
 FROM v_transaction_benchmarks WHERE activity='export_sale'
), financial AS (
 SELECT *,accepted_export_revenue/nullif(bought_quantity_kg,0) AS export_value_per_kg_bought,
 accepted_export_revenue/nullif(accepted_kg/13,0) AS secondary_export_value_per_standard_carton,
 accepted_export_revenue+salvage_revenue-allocated_procurement_cost-packhouse_cost-other_documented_cost
 AS recorded_cost_margin
 FROM revenue
)
SELECT *, 'estimated_unrecorded' AS salvage_basis,
 CASE WHEN lot_allocation_id IS NULL THEN 'missing_verified_lot_allocation'
 WHEN bought_quantity_kg IS NULL OR bought_quantity_kg<=0 THEN 'missing_positive_bought_quantity'
 WHEN accepted_kg IS NULL THEN 'missing_rejection_or_gross_quantity'
 WHEN rate_inr_kg IS NULL THEN 'missing_sale_rate' ELSE NULL END AS realisation_unavailable_reason
FROM financial;
CREATE VIEW v_export_carton_secondary AS SELECT transaction_id,transaction_date,channel,
 accepted_export_revenue,accepted_kg/13 AS standard_cartons_sold,
 secondary_export_value_per_standard_carton FROM v_export;
CREATE VIEW v_export_daily AS SELECT transaction_date,variety,count(*) AS row_count,
 sum(bought_quantity_kg) AS total_bought_kg,
 sum(bought_quantity_kg) FILTER (WHERE export_value_per_kg_bought IS NOT NULL) AS covered_bought_kg,
 sum(accepted_export_revenue) FILTER (WHERE export_value_per_kg_bought IS NOT NULL) AS covered_export_revenue,
 covered_export_revenue/nullif(covered_bought_kg,0) AS export_value_per_kg_bought,
 sum(bought_quantity_kg) FILTER (WHERE export_price_gap IS NOT NULL AND bought_quantity_kg>0) AS comparison_bought_kg,
 sum(export_price_gap*bought_quantity_kg) FILTER (WHERE bought_quantity_kg>0)/nullif(comparison_bought_kg,0) AS weighted_export_gap_kg
FROM v_export GROUP BY ALL;
