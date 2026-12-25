# Demand Forecasting & Inventory Optimization

**Business question:** How accurately can we forecast daily demand, and how
much safety stock does each SKU need to hit a 95% service level?

> Portfolio project using reproducible synthetic daily demand for 8 SKUs over
> 2 years. It demonstrates method; it is not real company data.

## Headline findings

- Ridge regression (trend + weekly/yearly seasonality) holdout **WAPE
  4.6%**, beating seasonal naive at 5.9%.
- Forecast MAE **50 units/day** on total demand.
- 95% service-level safety stock: **903 units**
  ($19,038), with per-SKU reorder points in
  `reports/inventory_policy.csv`.

![Holdout forecast](reports/charts/holdout_forecast.svg)

## Method

1. Time-based split: train on all but the last 56 days; never shuffle time.
2. Baselines first (seasonal naive), then a regularised regression with
   trend and Fourier seasonality terms.
3. Honest error reporting: MAE, RMSE, and WAPE on the untouched holdout.
4. Inventory: safety stock = 1.65 x demand SD x sqrt(lead time);
   reorder point = mean lead-time demand + safety stock.

## Recommendation

Reorder at the SKU-level reorder points, review the highest-variability SKUs
weekly, and re-fit the forecast monthly with a rolling holdout check.

## Limitations

Synthetic demand with no stockout censoring, price effects, or supplier
delays; service-level maths assumes roughly normal lead-time demand.
