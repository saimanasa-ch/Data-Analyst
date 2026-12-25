-- Customer churn analysis (PostgreSQL / standard SQL)
-- Table: customers(customer_id, signup_cohort, tenure_months, contract_type,
-- payment_method, plan, monthly_charges, total_charges, support_tickets_90d,
-- late_payments_12m, usage_score, discount_pct, churned)

-- 1. Churn and monthly revenue at risk by contract type
SELECT
    contract_type,
    COUNT(*) AS customers,
    SUM(churned) AS churned_customers,
    ROUND(100.0 * AVG(churned), 1) AS churn_rate_pct,
    ROUND(SUM(CASE WHEN churned = 1 THEN monthly_charges ELSE 0 END), 0)
        AS monthly_revenue_at_risk
FROM customers
GROUP BY contract_type
ORDER BY churn_rate_pct DESC;

-- 2. Cohort churn with a rolling 3-cohort average (window function)
WITH cohort AS (
    SELECT
        signup_cohort,
        COUNT(*) AS customers,
        AVG(churned) AS churn_rate
    FROM customers
    GROUP BY signup_cohort
)
SELECT
    signup_cohort,
    customers,
    ROUND(100.0 * churn_rate, 1) AS churn_rate_pct,
    ROUND(100.0 * AVG(churn_rate) OVER (
        ORDER BY signup_cohort ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 1) AS rolling_3_cohort_churn_pct
FROM cohort
ORDER BY signup_cohort;

-- 3. Explainable risk tier, mirroring src/analysis.py
WITH scored AS (
    SELECT *,
        (CASE WHEN contract_type = 'Month-to-month' THEN 3 ELSE 0 END
       + CASE WHEN tenure_months <= 12 THEN 2 ELSE 0 END
       + CASE WHEN support_tickets_90d >= 3 THEN 2 ELSE 0 END
       + CASE WHEN late_payments_12m >= 2 THEN 2 ELSE 0 END
       + CASE WHEN usage_score < 40 THEN 2 ELSE 0 END
       + CASE WHEN monthly_charges >= 90 THEN 1 ELSE 0 END
       + CASE WHEN payment_method = 'Electronic check' THEN 1 ELSE 0 END
        ) AS risk_points
    FROM customers
)
SELECT
    CASE
        WHEN risk_points <= 2 THEN 'Low'
        WHEN risk_points <= 5 THEN 'Medium'
        WHEN risk_points <= 8 THEN 'High'
        ELSE 'Critical'
    END AS risk_tier,
    COUNT(*) AS customers,
    ROUND(100.0 * AVG(churned), 1) AS churn_rate_pct,
    ROUND(SUM(monthly_charges), 0) AS monthly_revenue
FROM scored
GROUP BY risk_tier
ORDER BY churn_rate_pct DESC;

-- 4. Top save-play list: active, high-value, high-risk customers
SELECT customer_id, contract_type, tenure_months, monthly_charges,
       support_tickets_90d, late_payments_12m, usage_score
FROM customers
WHERE churned = 0
  AND contract_type = 'Month-to-month'
  AND (support_tickets_90d >= 3 OR late_payments_12m >= 2 OR usage_score < 40)
ORDER BY monthly_charges DESC
LIMIT 100;
