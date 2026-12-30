-- BR-014: actual contractual due date required; PAY_DATE alone is insufficient.
CREATE VIEW v_payment AS SELECT transaction_id,transaction_date,farmer_code,due_date,
 payment_date,invoice_amount,paid_amount,
 date_diff('day',due_date,payment_date) AS payment_delay_days,
 CASE WHEN due_date IS NOT NULL AND payment_date IS NOT NULL
 THEN greatest(0,payment_delay_days) END AS settled_days_overdue,
 invoice_amount-paid_amount AS outstanding_payment_amount,
 due_date IS NULL AS missing_due_date,payment_date IS NULL AS missing_payment_date
FROM fact_transaction;
