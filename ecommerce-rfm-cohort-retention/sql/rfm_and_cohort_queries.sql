-- RFM segmentation and cohort retention (PostgreSQL / standard SQL)
-- Table: orders(customer_id, order_date, order_value, channel)

WITH customer AS (
    SELECT customer_id,
           MAX(order_date) AS last_order,
           COUNT(*) AS frequency,
           SUM(order_value) AS monetary
    FROM orders GROUP BY customer_id
),
scored AS (
    SELECT *,
        6 - NTILE(5) OVER (ORDER BY last_order DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency) AS f_score,
        NTILE(5) OVER (ORDER BY monetary) AS m_score
    FROM customer
)
SELECT
    CASE
        WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
        WHEN f_score >= 4 AND m_score >= 3 THEN 'Loyal customers'
        WHEN r_score >= 4 AND f_score <= 2 THEN 'New / promising'
        WHEN r_score <= 2 AND f_score >= 3 THEN 'At risk'
        WHEN r_score <= 2 THEN 'Hibernating'
        ELSE 'Needs attention'
    END AS segment,
    COUNT(*) AS customers,
    ROUND(SUM(monetary), 0) AS revenue,
    ROUND(100.0 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 1) AS revenue_share_pct
FROM scored
GROUP BY segment
ORDER BY revenue DESC;

-- Cohort retention at month 1 / 3 / 6
WITH first_order AS (
    SELECT customer_id, DATE_TRUNC('month', MIN(order_date)) AS cohort_month
    FROM orders GROUP BY customer_id
),
activity AS (
    SELECT f.cohort_month, o.customer_id,
           (EXTRACT(YEAR FROM o.order_date) - EXTRACT(YEAR FROM f.cohort_month)) * 12
         + EXTRACT(MONTH FROM o.order_date) - EXTRACT(MONTH FROM f.cohort_month)
           AS month_index
    FROM orders o JOIN first_order f USING (customer_id)
)
SELECT cohort_month,
       COUNT(DISTINCT customer_id) FILTER (WHERE month_index = 0) AS cohort_size,
       ROUND(100.0 * COUNT(DISTINCT customer_id) FILTER (WHERE month_index = 1)
             / COUNT(DISTINCT customer_id) FILTER (WHERE month_index = 0), 1) AS month_1_pct,
       ROUND(100.0 * COUNT(DISTINCT customer_id) FILTER (WHERE month_index = 3)
             / COUNT(DISTINCT customer_id) FILTER (WHERE month_index = 0), 1) AS month_3_pct,
       ROUND(100.0 * COUNT(DISTINCT customer_id) FILTER (WHERE month_index = 6)
             / COUNT(DISTINCT customer_id) FILTER (WHERE month_index = 0), 1) AS month_6_pct
FROM activity
GROUP BY cohort_month
ORDER BY cohort_month;
