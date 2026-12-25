# SaaS Revenue BI: MRR Decomposition, LTV & Forecast

**Business question:** Is revenue growth healthy — driven by new sales,
expansion, or leaking through churn — and what should next quarter look like?

> Portfolio project using reproducible synthetic monthly SaaS data
> (Jan 2023-Dec 2025). Not a real company's financials.

## Headline findings

- MRR grew from $443,480 to $1,838,493 over 36 months. Latest net revenue retention is 100.8%, ARPA $315, estimated LTV $19,724. Forecast holdout MAPE: 4.5%.
- The MRR bridge separates new, expansion, contraction, and churned MRR, so
  growth quality is visible instead of a single revenue line.
- All 5 data-quality checks pass (uniqueness, nulls, bridge
  reconciliation, sign and positivity rules).

![MRR growth and forecast holdout](reports/charts/mrr_forecast.svg)

## KPI definitions

| KPI | Definition |
|---|---|
| Net new MRR | New + expansion + contraction + churned MRR |
| Net revenue retention | (Starting + expansion + contraction + churned) / starting MRR |
| ARPA | Ending MRR / active accounts |
| Estimated LTV | ARPA / gross churn rate (simplified; state assumptions) |
| Forecast MAPE | Mean absolute % error on the last 6 months, never trained on |

## What I did

1. Modelled a monthly MRR bridge with dbt-style SQL models
   (`sql/mrr_models.sql`) and explicit KPI definitions.
2. Added data-quality tests before trusting any KPI.
3. Forecast with a time-based holdout and reported MAPE, not in-sample fit.

## Repository structure

```text
data/monthly_mrr.csv            Synthetic monthly MRR bridge
sql/mrr_models.sql              Modelled KPI tables (dbt-style)
src/analysis.py                 Reproduction entry point
reports/                        KPI, forecast, and data-quality tables
reports/charts/                 README chart
```

## Tools

Python (pandas, matplotlib, NumPy) · SQL · BI / KPI modelling
