"""Rerunnable analysis for this project. All data is synthetic.
Run: python src/analysis.py  (regenerates data, reports, charts, README)
"""
import math, re, shutil
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[2]

def setup(name):
    d = ROOT / name
    # keep existing folder so this script is not deleted while running
    for sub in ["data", "src", "sql", "reports/charts"]:
        (d / sub).mkdir(parents=True, exist_ok=True)
    (d / ".gitignore").write_text("__pycache__/\n*.pyc\n.DS_Store\n")
    (d / "requirements.txt").write_text("pandas\nnumpy\nmatplotlib\nscipy\n")
    return d

def save_chart(fig, path):
    fig.tight_layout()
    fig.savefig(path, format="svg")
    plt.close(fig)

def project6():
    rng = np.random.default_rng(6)
    d = setup("demand-forecasting-inventory-optimization")
    dates = pd.date_range("2024-01-01", periods=730, freq="D")
    skus = [f"SKU-{i+1:02d}" for i in range(8)]
    rows = []
    for i, sku in enumerate(skus):
        base = 40 + 18*i
        for t, date in enumerate(dates):
            weekly = 1 + 0.25*math.sin(2*math.pi*date.dayofweek/7)
            yearly = 1 + 0.18*math.sin(2*math.pi*date.dayofyear/365)
            promo = 1.35 if rng.random() < 0.06 else 1.0
            lam = base * (1 + 0.0006*t) * weekly * yearly * promo
            rows.append(dict(date=date, sku=sku, demand=rng.poisson(lam),
                             promo=int(promo > 1), unit_cost=round(8+3*i,2),
                             lead_time_days=int(3 + i % 5)))
    df = pd.DataFrame(rows)
    df.to_csv(d/"data/daily_sku_demand.csv", index=False)
    daily = df.groupby("date").demand.sum().reset_index()
    daily["t"] = np.arange(len(daily))
    def features(frame):
        date = pd.to_datetime(frame.date)
        return np.column_stack([np.ones(len(frame)), frame.t/365,
            np.sin(2*np.pi*date.dt.dayofweek/7), np.cos(2*np.pi*date.dt.dayofweek/7),
            np.sin(2*np.pi*date.dt.dayofyear/365), np.cos(2*np.pi*date.dt.dayofyear/365)])
    train, test = daily.iloc[:-56], daily.iloc[-56:]
    Xtr, Xte = features(train), features(test)
    lam_ridge = 1.0
    beta = np.linalg.solve(Xtr.T@Xtr + lam_ridge*np.eye(Xtr.shape[1]), Xtr.T@train.demand.values)
    pred_model = Xte @ beta
    pred_naive = daily.demand.values[-56-7:-7].astype(float)  # seasonal naive: same weekday last week, rolled
    # proper seasonal naive for holdout: value 7 days before each test day (uses actuals, standard baseline)
    pred_naive = daily.demand.shift(7).iloc[-56:].values.astype(float)
    def metrics(actual, pred):
        err = actual - pred
        return dict(MAE=np.mean(np.abs(err)), RMSE=math.sqrt(np.mean(err**2)),
                    WAPE=np.sum(np.abs(err))/np.sum(actual)*100)
    m_model, m_naive = metrics(test.demand.values, pred_model), metrics(test.demand.values, pred_naive)
    fc = test[["date","demand"]].copy(); fc["forecast_model"] = np.round(pred_model,1); fc["forecast_seasonal_naive"] = pred_naive
    fc.to_csv(d/"reports/holdout_forecast.csv", index=False)
    pd.DataFrame([dict(model="Ridge (trend+seasonality)", **{k:round(v,2) for k,v in m_model.items()}),
                  dict(model="Seasonal naive", **{k:round(v,2) for k,v in m_naive.items()})]).to_csv(d/"reports/forecast_metrics.csv", index=False)
    # Inventory policy per SKU
    inv = []
    for sku, g in df.groupby("sku"):
        mu, sd = g.demand.mean(), g.demand.std()
        lead = int(g.lead_time_days.iloc[0]); cost = float(g.unit_cost.iloc[0])
        safety = 1.65 * sd * math.sqrt(lead)
        reorder = mu*lead + safety
        inv.append(dict(sku=sku, avg_daily_demand=round(mu,1), demand_sd=round(sd,1),
                        lead_time_days=lead, safety_stock=round(safety), reorder_point=round(reorder),
                        safety_stock_value=round(safety*cost)))
    inv = pd.DataFrame(inv); inv.to_csv(d/"reports/inventory_policy.csv", index=False)
    fig, ax = plt.subplots(figsize=(8,4.5))
    ax.plot(test.date, test.demand, label="Actual")
    ax.plot(test.date, pred_model, label="Ridge forecast")
    ax.plot(test.date, pred_naive, label="Seasonal naive", alpha=.7)
    ax.set_title("56-day holdout: actual vs forecast (total daily demand)"); ax.legend(); ax.grid(alpha=.3)
    fig.autofmt_xdate()
    save_chart(fig, d/"reports/charts/holdout_forecast.svg")
    (d/"sql/inventory_queries.sql").write_text("""-- Rolling demand and reorder-point inputs by SKU
SELECT sku, date, demand,
  AVG(demand) OVER (PARTITION BY sku ORDER BY date ROWS BETWEEN 27 PRECEDING AND CURRENT ROW) AS demand_28d_avg,
  STDDEV(demand) OVER (PARTITION BY sku ORDER BY date ROWS BETWEEN 27 PRECEDING AND CURRENT ROW) AS demand_28d_sd
FROM daily_sku_demand;

-- Safety stock (95% service level, z = 1.65): 1.65 * sd * SQRT(lead_time)
SELECT sku, AVG(demand) AS mu, STDDEV(demand) AS sd, MAX(lead_time_days) AS lead_time,
  1.65 * STDDEV(demand) * SQRT(MAX(lead_time_days)) AS safety_stock,
  AVG(demand) * MAX(lead_time_days)
    + 1.65 * STDDEV(demand) * SQRT(MAX(lead_time_days)) AS reorder_point
FROM daily_sku_demand GROUP BY sku;
""")
    (d/"reports/key_findings.md").write_text(f"""# Key findings

- Ridge trend+seasonality holdout WAPE **{m_model['WAPE']:.1f}%** vs seasonal naive **{m_naive['WAPE']:.1f}%** (56-day time-based holdout).
- MAE {m_model['MAE']:.0f} units/day vs {m_naive['MAE']:.0f} for the baseline.
- Safety stock at 95% service level totals {inv.safety_stock.sum():,.0f} units (${inv.safety_stock_value.sum():,.0f} tied up), concentrated in high-variability SKUs.
""")
    (d/"README.md").write_text(f"""# Demand Forecasting & Inventory Optimization

**Business question:** How accurately can we forecast daily demand, and how
much safety stock does each SKU need to hit a 95% service level?

> Portfolio project using reproducible synthetic daily demand for 8 SKUs over
> 2 years. It demonstrates method; it is not real company data.

## Headline findings

- Ridge regression (trend + weekly/yearly seasonality) holdout **WAPE
  {m_model['WAPE']:.1f}%**, beating seasonal naive at {m_naive['WAPE']:.1f}%.
- Forecast MAE **{m_model['MAE']:.0f} units/day** on total demand.
- 95% service-level safety stock: **{inv.safety_stock.sum():,.0f} units**
  (${inv.safety_stock_value.sum():,.0f}), with per-SKU reorder points in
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
""")
    return dict(name=d.name, wape=m_model['WAPE'], naive=m_naive['WAPE'])

if __name__ == "__main__":
    print(project6())
