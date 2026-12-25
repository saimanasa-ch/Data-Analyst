# Hi, I'm Sai Manasa 👋

**Data Analyst | SQL · Python · BI**

I turn business questions into decisions. This portfolio contains 8 advanced
projects covering churn, experimentation, causal analysis, forecasting,
fraud, and NLP — each with a business question, method, headline findings,
limitations, and rerunnable code.

> All projects use clearly labelled synthetic data, designed to mirror real
> business problems without using any company's private data.

![SQL](https://img.shields.io/badge/SQL-Advanced-blue)
![Python](https://img.shields.io/badge/Python-pandas%20%7C%20NumPy%20%7C%20SciPy-yellow)
![BI](https://img.shields.io/badge/BI-KPI%20Analysis-green)
![Statistics](https://img.shields.io/badge/Statistics-Experimentation-purple)

## ⭐ Top projects

| Project | Business question | Headline finding |
|---|---|---|
| [Customer Churn & Retention](customer-churn-retention-analysis/) | Which customers will leave, and what revenue is at risk? | 29.8% churn overall; month-to-month 41.1% vs 9.5% two-year |
| [A/B Test & Funnel Analysis](ab-test-funnel-experiment-analysis/) | Should we ship the new checkout? | +1.56 pp conversion lift (95% CI +0.83 to +2.28), SRM check passed → ship |
| [Causal Incrementality (DiD)](causal-incrementality-difference-in-differences/) | Did the campaign actually cause extra sales? | +8.4% lift, incremental ROAS 1.74x, placebo test passed |
| [Demand Forecasting & Inventory](demand-forecasting-inventory-optimization/) | How much stock should we hold? | Forecast WAPE 4.6% vs 5.9% baseline; safety stock + reorder points per SKU |

## 📊 Visual highlights

| Churn by contract type | A/B test funnel |
|---|---|
| ![Churn by contract type](customer-churn-retention-analysis/reports/charts/churn_by_contract_type.svg) | ![A/B test funnel](ab-test-funnel-experiment-analysis/reports/charts/funnel_by_group.svg) |
| **Campaign lift (DiD)** | **Demand forecast holdout** |
| ![Treated vs control](causal-incrementality-difference-in-differences/reports/charts/treated_vs_control.svg) | ![Forecast holdout](demand-forecasting-inventory-optimization/reports/charts/holdout_forecast.svg) |

## All projects

- [Customer Churn & Retention Analysis](customer-churn-retention-analysis/)
  — cohort churn, explainable risk tiers, revenue at risk
- [E-commerce RFM Segmentation & Cohort Retention](ecommerce-rfm-cohort-retention/)
  — Champions are 19.4% of customers but 48.8% of revenue
- [A/B Test & Conversion Funnel Analysis](ab-test-funnel-experiment-analysis/)
  — experiment readout with guardrails and a ship decision
- [SaaS Revenue BI: MRR, LTV & Forecast](saas-revenue-bi-mrr-ltv-forecast/)
  — MRR bridge, 100.8% net revenue retention, LTV, forecast holdout MAPE 4.5%
- [Causal Incrementality: Difference-in-Differences](causal-incrementality-difference-in-differences/)
  — geo campaign lift, placebo test, incremental ROAS
- [Demand Forecasting & Inventory Optimization](demand-forecasting-inventory-optimization/)
  — time-based holdout, WAPE, safety stock, reorder points
- [Fraud Detection Analytics](fraud-detection-analytics/)
  — PR-AUC 0.763; reviewing top 1% catches 77% of fraud
- [NLP Review Sentiment & Aspect Mining](nlp-review-sentiment-aspect-mining/)
  — 86% sentiment accuracy; support is the worst-rated aspect

## Skills demonstrated

| Area | In these projects |
|---|---|
| SQL | CTEs, window functions, cohorts, funnel and velocity features |
| Python | pandas, NumPy, SciPy, matplotlib |
| Statistics | A/B testing, confidence intervals, difference-in-differences, placebo tests |
| BI / KPIs | MRR, NRR, LTV, churn, retention, conversion, ROAS |
| Modelling | Logistic regression, ridge forecasting, RFM segmentation, lexicon NLP |
| Communication | Business question → method → finding → recommendation in every README |

## How to run a project

Each project folder contains `data/`, `src/analysis.py`, `sql/`, and
`reports/` with charts and key findings.

```bash
cd customer-churn-retention-analysis
pip install -r requirements.txt
python src/analysis.py
```

## Currently

Looking for **Data Analyst / BI Analyst** opportunities and continuing to
build portfolio projects I can explain end to end.
