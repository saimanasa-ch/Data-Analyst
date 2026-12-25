# Causal Incrementality: Difference-in-Differences

**Business question:** Did the regional marketing campaign actually cause extra
orders, or would treated regions have grown anyway?

> Portfolio project using a reproducible synthetic region-week panel
> (40 regions x 24 weeks). It demonstrates method; it is not real company data.

## Headline findings

- DiD estimate: **+84 orders per treated region per week**
  (95% CI 72 to 95), about **8.4% lift**.
- Placebo DiD in the pre-period: -7 orders, close to zero.
- Incremental revenue about **$1,043,896**; incremental ROAS **1.74x**.

![Treated vs control](reports/charts/treated_vs_control.svg)

## Method

1. Campaign launched in 20 treated regions at week 13; 20 regions are controls.
2. Two-way fixed-effects regression (region + week effects) estimates the
   treated x post interaction — the DiD effect.
3. Diagnostics: pre-trend/event-study gap by week and a placebo start date.
4. Translated the effect into incremental orders, revenue, and ROAS.

## Recommendation

Scale the campaign to control regions only if the lower confidence bound still
clears the break-even ROAS; keep a small holdout in the next rollout so the
effect stays measurable.

## Limitations

Synthetic data; parallel trends is an assumption, supported here by the
placebo test but never provable. Standard errors are not clustered by region.
