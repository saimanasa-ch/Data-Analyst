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

def project7():
    rng = np.random.default_rng(7)
    d = setup("fraud-detection-analytics")
    n = 60000
    fraud = (rng.random(n) < 0.008).astype(int)
    amount = np.where(fraud, rng.lognormal(4.8, 0.9, n), rng.lognormal(3.9, 0.8, n))
    hour = np.where(fraud, rng.choice([0,1,2,3,4,23], n), rng.integers(6, 23, n))
    velocity = np.where(fraud, rng.poisson(3.5, n), rng.poisson(1.2, n))
    distance = np.where(fraud, rng.gamma(2, 80, n), rng.gamma(2, 25, n))
    merchant_risk = np.clip(np.where(fraud, rng.normal(.60,.18,n), rng.normal(.3,.18,n)), 0, 1)
    device_mismatch = (rng.random(n) < np.where(fraud, .35, .08)).astype(int)
    df = pd.DataFrame(dict(transaction_id=np.arange(1,n+1), amount=np.round(amount,2), hour=hour,
        velocity_1h=velocity, distance_km=np.round(distance,1), merchant_risk=np.round(merchant_risk,3),
        device_mismatch=device_mismatch, is_fraud=fraud))
    df.to_csv(d/"data/transactions.csv", index=False)
    feats = ["amount","hour","velocity_1h","distance_km","merchant_risk","device_mismatch"]
    X = df[feats].copy(); X["amount"] = np.log1p(X["amount"]); X["distance_km"] = np.log1p(X["distance_km"])
    idx = rng.permutation(n); train_idx, test_idx = idx[:42000], idx[42000:]
    mu, sd = X.values[train_idx].mean(0), X.values[train_idx].std(0)
    Xtr = np.column_stack([np.ones(len(train_idx)), (X.values[train_idx]-mu)/sd])
    Xte = np.column_stack([np.ones(len(test_idx)), (X.values[test_idx]-mu)/sd])
    ytr, yte = fraud[train_idx].astype(float), fraud[test_idx]
    w = np.zeros(Xtr.shape[1])
    for _ in range(300):
        p = 1/(1+np.exp(-Xtr@w))
        grad = Xtr.T@(p-ytr)/len(ytr) + 0.001*np.r_[0, w[1:]]
        w -= 0.5*grad
    score = 1/(1+np.exp(-Xte@w))
    order = np.argsort(-score); y_sorted = yte[order]
    tp = np.cumsum(y_sorted); fp = np.cumsum(1-y_sorted)
    precision = tp/np.maximum(tp+fp,1); recall = tp/max(yte.sum(),1)
    # Average precision (PR-AUC summary)
    ap = float(np.sum(precision[1:] * np.diff(recall)))
    # ROC-AUC via rank statistic
    ranks = pd.Series(score).rank().values
    auc = (ranks[yte==1].sum() - yte.sum()*(yte.sum()+1)/2) / (yte.sum()*(len(yte)-yte.sum()))
    rows = []
    for cap in [0.002, 0.005, 0.01, 0.02]:
        k = int(cap*len(yte)); caught = y_sorted[:k].sum()
        rows.append(dict(review_capacity_pct=cap*100, alerts=k, fraud_caught=int(caught),
            precision_at_k=round(caught/k,3), recall_at_k=round(caught/yte.sum(),3)))
    thr = pd.DataFrame(rows); thr.to_csv(d/"reports/review_capacity_tradeoff.csv", index=False)
    coef = pd.DataFrame(dict(feature=["intercept"]+feats, coefficient=np.round(w,3)))
    coef.to_csv(d/"reports/model_coefficients.csv", index=False)
    best = thr.iloc[2]  # 1% capacity
    fig, ax = plt.subplots(figsize=(8,4.5))
    ax.plot(recall, precision); ax.set_xlabel("Recall"); ax.set_ylabel("Precision")
    ax.set_title(f"Precision-recall curve (average precision = {ap:.3f})"); ax.grid(alpha=.3)
    save_chart(fig, d/"reports/charts/precision_recall.svg")
    (d/"sql/fraud_queries.sql").write_text("""-- Velocity features with window functions
SELECT transaction_id, customer_id, amount, event_time,
  COUNT(*) OVER (PARTITION BY customer_id ORDER BY event_time
                 RANGE BETWEEN INTERVAL '1 hour' PRECEDING AND CURRENT ROW) AS velocity_1h,
  SUM(amount) OVER (PARTITION BY customer_id ORDER BY event_time
                 RANGE BETWEEN INTERVAL '24 hours' PRECEDING AND CURRENT ROW) AS amount_24h
FROM transactions;

-- Daily alert queue at a chosen score threshold
SELECT DATE(event_time) AS day, COUNT(*) AS alerts,
       SUM(amount) AS alerted_amount
FROM scored_transactions WHERE fraud_score >= 0.50
GROUP BY DATE(event_time) ORDER BY day;
""")
    (d/"reports/key_findings.md").write_text(f"""# Key findings

- Fraud rate {fraud.mean()*100:.2f}% — accuracy is meaningless; PR-AUC (average precision) is **{ap:.3f}**, ROC-AUC {auc:.3f}.
- Reviewing the top 1% of scored transactions catches **{best.recall_at_k*100:.0f}%** of fraud at **{best.precision_at_k*100:.0f}%** precision.
- Strongest signals are in `reports/model_coefficients.csv` (velocity, distance, merchant risk, device mismatch).
""")
    (d/"README.md").write_text(f"""# Fraud Detection Analytics

**Business question:** With fraud under 1% of transactions and a small review
team, which transactions should analysts review first?

> Portfolio project using reproducible synthetic transactions (60,000 rows).
> It demonstrates method; it is not real company data.

## Headline findings

- Fraud rate **{fraud.mean()*100:.2f}%**; model average precision (PR-AUC)
  **{ap:.3f}**, ROC-AUC **{auc:.3f}**.
- Reviewing the top **1%** of scored transactions catches
  **{best.recall_at_k*100:.0f}% of fraud** at {best.precision_at_k*100:.0f}% precision.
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
""")
    return dict(name=d.name, ap=ap, auc=float(auc), recall=float(best.recall_at_k))

if __name__ == "__main__":
    print(project7())
