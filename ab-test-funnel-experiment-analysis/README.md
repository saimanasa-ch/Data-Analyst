# A/B Test & Conversion Funnel Experiment Analysis

**Business question:** Does the new checkout flow increase purchase
conversion enough to ship, without harming order value or refunds?

> Portfolio project using reproducible synthetic experiment data:
> 40,000 users, 50/50 Control/Treatment. Not a real company's experiment.

## Experiment readout

- Treatment conversion 17.04% vs Control 15.49% (+1.56 pp, 95% CI +0.83 to +2.28 pp, p=2.501e-05). SRM check p=0.582. Decision: Ship, subject to guardrails.
- The funnel shows where users drop off, so the result is explained by a
  stage (cart to checkout), not just a final conversion number.
- Guardrails (average order value and refund rate by group) are reported in
  `reports/guardrail_metrics.csv` before any ship decision.

![Conversion funnel by group](reports/charts/funnel_by_group.svg)

## Method

1. Sample ratio mismatch (SRM) check before trusting the result.
2. Two-proportion z-test with a 95% confidence interval for the lift.
3. Funnel stage analysis and device segmentation (mobile vs desktop).
4. Guardrail metrics and an explicit ship / no-ship decision rule.

## What I would do next

- Pre-register the primary metric, minimum detectable effect, and runtime
  before the next test; avoid peeking and stopping early on significance.
- Follow up with a holdout to confirm the lift persists after full rollout.

## Repository structure

```text
data/experiment_users.csv       Synthetic user-level experiment data
sql/experiment_queries.sql      Funnel, conversion, and guardrail SQL
src/analysis.py                 Reproduction entry point
reports/                        Summary, funnel, device, guardrail tables
reports/charts/                 README chart
```

## Tools

Python (pandas, matplotlib, NumPy) · SQL · Statistics
