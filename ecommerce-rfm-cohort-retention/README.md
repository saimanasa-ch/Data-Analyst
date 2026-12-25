# E-commerce RFM Segmentation & Cohort Retention

**Business question:** Which customers drive revenue, which are slipping away,
and how well do new cohorts retain?

> Portfolio project using reproducible synthetic data: 21,381 orders
> from 6,000 customers (2024-2025). Not real company data.

## Headline findings

- Champions are 19.4% of customers but 48.8% of revenue. The top 20% of customers by spend drive 67.8% of revenue.
- Segments separate Champions and Loyal customers from At risk and
  Hibernating customers, so marketing spend can be targeted instead of
  discounting everyone.
- Cohort retention is reported at months 1, 3, and 6, so a weak cohort is
  visible early rather than hidden in an overall average.

![Revenue share by RFM segment](reports/charts/revenue_by_segment.svg)

## What I did

1. Built customer-level Recency, Frequency, and Monetary scores (quintiles).
2. Assigned named segments with transparent rules, not a black-box model.
3. Measured revenue concentration and cohort retention at months 1/3/6.
4. Wrote the same logic in SQL with CTEs and window functions
   (`sql/rfm_and_cohort_queries.sql`).

## Recommendations

- Protect Champions with early access/service, not blanket discounts.
- Win-back offers only for At risk customers with high past monetary value.
- Investigate cohorts with weak month-1 retention before scaling acquisition.

## Repository structure

```text
data/orders.csv                 Synthetic order-level data
sql/rfm_and_cohort_queries.sql  RFM, NTILE scoring, cohort retention SQL
src/analysis.py                 Reproduction entry point
reports/                        Segment, customer RFM, and cohort tables
reports/charts/                 README charts
```

## Tools

Python (pandas, matplotlib, NumPy) · SQL
