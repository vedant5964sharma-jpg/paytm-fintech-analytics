-- 01_chargeback_impact
SELECT COUNT(*) AS chargeback_transactions, COUNT(DISTINCT user_id) AS unique_users_affected,
       SUM(amount_inr) AS total_chargeback_amount_inr
FROM transactions WHERE status = 'chargeback';

-- 02_top_risk_transactions
SELECT DISTINCT transaction_id, user_id, amount_inr, risk_score
FROM transactions WHERE risk_score >= 90 ORDER BY risk_score DESC, amount_inr DESC LIMIT 10;

-- 03_merchant_chargeback_groups
SELECT merchant_id, COUNT(*) AS chargebacks, SUM(amount_inr) AS chargeback_amount_inr
FROM transactions WHERE status = 'chargeback'
GROUP BY merchant_id HAVING COUNT(*) >= 2 ORDER BY chargebacks DESC, chargeback_amount_inr DESC;

-- 04_burner_accounts
SELECT t.transaction_id, t.user_id, u.signup_date, t.transaction_time, t.amount_inr, t.risk_score
FROM transactions t INNER JOIN users u ON t.user_id = u.user_id
WHERE t.status = 'chargeback'
  AND julianday(t.transaction_time) >= julianday(u.signup_date)
  AND julianday(t.transaction_time) - julianday(u.signup_date) < 30
ORDER BY t.user_id;

-- 05_velocity_attacks
WITH bucketed AS (
  SELECT user_id, transaction_id, transaction_time,
         datetime((strftime('%s', transaction_time) / 600) * 600, 'unixepoch') AS ten_minute_bucket
  FROM transactions
)
SELECT user_id, ten_minute_bucket, MIN(transaction_time) AS cluster_start, COUNT(*) AS txn_count
FROM bucketed
GROUP BY user_id, ten_minute_bucket
HAVING COUNT(*) >= 3
ORDER BY cluster_start;

-- 06_merchants_with_no_chargebacks
SELECT m.merchant_id, m.merchant_name, m.region, COUNT(t.transaction_id) AS txn_count,
       SUM(CASE WHEN t.status = 'chargeback' THEN 1 ELSE 0 END) AS chargebacks
FROM merchants m LEFT JOIN transactions t ON m.merchant_id = t.merchant_id
GROUP BY m.merchant_id, m.merchant_name, m.region
ORDER BY chargebacks ASC, txn_count DESC LIMIT 10;

-- 07_unique_days_vs_transactions
SELECT merchant_id, COUNT(transaction_id) AS transaction_count,
       COUNT(DISTINCT date(transaction_time)) AS unique_days_transacted
FROM transactions GROUP BY merchant_id ORDER BY transaction_count DESC LIMIT 5;

