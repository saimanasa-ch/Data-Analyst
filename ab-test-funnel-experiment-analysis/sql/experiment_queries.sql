-- A/B test funnel and guardrails (PostgreSQL / standard SQL)
-- Table: experiment_users(user_id, "group", device, viewed_product,
-- added_to_cart, started_checkout, purchased, order_value, refunded)

SELECT "group",
       COUNT(*) AS users,
       SUM(added_to_cart) AS added_to_cart,
       SUM(started_checkout) AS started_checkout,
       SUM(purchased) AS purchases,
       ROUND(100.0 * AVG(purchased), 2) AS conversion_pct,
       ROUND(100.0 * SUM(started_checkout) / NULLIF(SUM(added_to_cart), 0), 1)
           AS cart_to_checkout_pct
FROM experiment_users
GROUP BY "group";

-- Guardrails: only meaningful among purchasers
SELECT "group",
       COUNT(*) AS orders,
       ROUND(AVG(order_value), 2) AS avg_order_value,
       ROUND(100.0 * AVG(refunded), 2) AS refund_rate_pct
FROM experiment_users
WHERE purchased = 1
GROUP BY "group";

-- Segment readout (check for interaction, do not cherry-pick)
SELECT device, "group", COUNT(*) AS users,
       ROUND(100.0 * AVG(purchased), 2) AS conversion_pct
FROM experiment_users
GROUP BY device, "group"
ORDER BY device, "group";
