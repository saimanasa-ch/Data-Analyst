-- Velocity features with window functions
SELECT transaction_id, customer_id, amount, event_time,
  COUNT(*) OVER (PARTITION BY customer_id ORDER BY event_time
                 RANGE BETWEEN INTERVAL '1 hour' PRECEDING AND CURRENT ROW) AS velocity_1h,
  SUM(amount) OVER (PARTITION BY customer_id ORDER BY event_time
                 RANGE BETWEEN INTERVAL '24 hours' PRECEDING AND CURRENT ROW) AS amount_24h
FROM transactions;

-- Daily alert queue at a chosen score threshold
SELECT DATE(event_time) AS day, COUNT(*) AS alerts,
       SUM(amount) AS alerted_amount
FROM scored_transactions WHERE fraud_score >= 0.50
GROUP BY DATE(event_time) ORDER BY day;
