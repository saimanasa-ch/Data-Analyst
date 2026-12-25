-- dbt-style modelled KPI table (PostgreSQL / standard SQL)
-- Source: monthly_mrr(month, starting_mrr, new_mrr, expansion_mrr,
-- contraction_mrr, churned_mrr, ending_mrr, active_accounts)

-- models/marts/fct_mrr_monthly.sql
SELECT
    month,
    starting_mrr,
    new_mrr + expansion_mrr + contraction_mrr + churned_mrr AS net_new_mrr,
    ending_mrr,
    active_accounts,
    ending_mrr / NULLIF(active_accounts, 0) AS arpa,
    (starting_mrr + expansion_mrr + contraction_mrr + churned_mrr)
        / NULLIF(starting_mrr, 0) AS net_revenue_retention,
    -churned_mrr / NULLIF(starting_mrr, 0) AS gross_churn_rate
FROM monthly_mrr;

-- Data-quality tests (each query must return 0 rows)
-- 1. Bridge reconciliation
SELECT month FROM monthly_mrr
WHERE ABS(ending_mrr - (starting_mrr + new_mrr + expansion_mrr
      + contraction_mrr + churned_mrr)) > 2;
-- 2. Duplicate months
SELECT month, COUNT(*) FROM monthly_mrr GROUP BY month HAVING COUNT(*) > 1;
-- 3. Invalid signs / accounts
SELECT month FROM monthly_mrr WHERE churned_mrr > 0 OR active_accounts <= 0;
