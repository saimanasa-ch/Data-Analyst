# Fraud Detection Analytics

**Business question:** With fraud under 1% of transactions and a small review
team, which transactions should analysts review first?

> Portfolio project using reproducible synthetic transactions (60,000 rows).
> It demonstrates method; it is not real company data.

## Headline findings

- Fraud rate **0.76%**; model average precision (PR-AUC)
  **0.763**, ROC-AUC **0.976**.
- Reviewing the top **1%** of scored transactions catches
  **77% of fraud** at 49% precision.
- Capacity trade-offs for 0.2%-2% review rates are in
  `reports/review_capacity_tradeoff.csv`.

![Precision-recall](reports/charts/precision_recall.svg)

## Method

1. Features an analyst can explain: amount, hour, 1-hour velocity, distance,
   merchant risk, device mismatch.
2. Logistic regression implemented in NumPy (standardised features,
   L2 penalty), train/test split held out from scoring.
3. Evaluation for imbalanced data: precision-recall / average precision and
   precision/recall at fixed review capacity — not accuracy.
4. Threshold chosen by analyst capacity and cost, not by a default 0.50.

## Recommendation

Staff the queue to the 1% capacity point, auto-approve below a low-score
cutoff, and monitor precision weekly for drift and new fraud patterns.

## Limitations

Synthetic fraud patterns are cleaner than real adversaries; labels in
production arrive late and confirmed-fraud bias understates true fraud.
