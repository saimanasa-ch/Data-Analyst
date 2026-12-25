# Customer Churn & Retention Analysis

**Business question:** Which subscription customers are most likely to churn,
how much monthly revenue do they represent, and what should the retention
team do first?

> Portfolio project using a reproducible synthetic dataset of 8,000 customers.
> It demonstrates analysis method; it is not real company data.

## Headline findings

- Overall churn is **29.8%** (2,381 of 8,000 customers), representing
  **$159,478 in monthly charges**.
- Month-to-month customers churn at **41.1%**, versus **9.5%** for two-year
  contracts — contract type is the strongest segment signal.
- A small **Critical** risk tier (109 customers, 1.4% of the base) churns at
  **75.2%**, making it a practical first target for a save-play experiment.

![Churn rate by contract type](reports/charts/churn_by_contract_type.svg)

## What I did

1. Generated a documented, reproducible synthetic dataset (`src/generate_data.py`).
2. Analysed churn by contract, payment method, plan, tenure band, and signup
   cohort (`src/analysis.py`, `sql/analysis_queries.sql`).
3. Built an explainable, rule-based risk tier from contract, tenure, support
   tickets, late payments, usage, charges, and payment method.
4. Translated the results into retention actions and a holdout experiment.

## Recommendations

- Give month-to-month customers a reason to commit before month 12.
- Trigger proactive outreach after the third support ticket in 90 days.
- Add payment-failure recovery for repeated late payments.
- Test save offers on High/Critical customers against a holdout group and
  measure incremental retention, not just offer take-up.

## Repository structure

```text
data/customers.csv              Synthetic customer dataset
sql/analysis_queries.sql        Segment, cohort, window-function, risk queries
src/generate_data.py            Reproducible data generation
src/analysis.py                 Segments, cohorts, risk tiers, charts, findings
reports/                        Summary tables and key findings
reports/charts/                 Chart images used in this README
```

## Run it

```bash
pip install -r requirements.txt
python src/generate_data.py
python src/analysis.py
```

## Tools

Python (pandas, matplotlib, NumPy) · SQL
