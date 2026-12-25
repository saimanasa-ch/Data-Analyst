"""Generate a reproducible synthetic subscription-customer dataset.

This is portfolio data, not real company data. The relationships are designed
to be realistic enough to practise churn, cohort, and segmentation analysis.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(42)
N = 8000

signup_month = pd.period_range("2023-01", "2025-06", freq="M")
cohort = rng.choice(signup_month.astype(str), size=N)
contract = rng.choice(
    ["Month-to-month", "One year", "Two year"], size=N, p=[0.55, 0.25, 0.20]
)
payment = rng.choice(
    ["Electronic check", "Credit card", "Bank transfer", "Mailed check"],
    size=N,
    p=[0.35, 0.30, 0.25, 0.10],
)
plan = rng.choice(["Basic", "Standard", "Premium"], size=N, p=[0.40, 0.40, 0.20])
tenure = np.where(
    contract == "Month-to-month",
    rng.integers(1, 49, size=N),
    np.where(contract == "One year", rng.integers(6, 61, size=N), rng.integers(12, 73, size=N)),
)
base_charge = np.select([plan == "Basic", plan == "Standard", plan == "Premium"], [35, 65, 105])
monthly_charges = np.round(base_charge + rng.normal(0, 9, size=N), 2).clip(20, 160)
support_tickets = rng.poisson(1.4, size=N).clip(0, 9)
late_payments = rng.poisson(0.7, size=N).clip(0, 6)
usage_score = rng.normal(62, 18, size=N).clip(0, 100).round(1)
discount_pct = rng.choice([0, 5, 10, 20], size=N, p=[0.55, 0.20, 0.15, 0.10])

# Transparent churn model: short contracts, high charges, support friction,
# late payments, and low usage increase churn; tenure reduces it.
logit = (
    -1.55
    + np.where(contract == "Month-to-month", 1.05, np.where(contract == "One year", 0.15, -0.65))
    + np.where(payment == "Electronic check", 0.45, 0)
    + 0.012 * (monthly_charges - 65)
    + 0.28 * support_tickets
    + 0.38 * late_payments
    - 0.022 * tenure
    - 0.018 * (usage_score - 62)
    - 0.025 * discount_pct
)
churn_probability = 1 / (1 + np.exp(-logit))
churned = (rng.random(N) < churn_probability).astype(int)

df = pd.DataFrame(
    {
        "customer_id": [f"C{100000 + i}" for i in range(N)],
        "signup_cohort": cohort,
        "tenure_months": tenure,
        "contract_type": contract,
        "payment_method": payment,
        "plan": plan,
        "monthly_charges": monthly_charges,
        "total_charges": np.round(monthly_charges * tenure * (1 - discount_pct / 100), 2),
        "support_tickets_90d": support_tickets,
        "late_payments_12m": late_payments,
        "usage_score": usage_score,
        "discount_pct": discount_pct,
        "churned": churned,
    }
)

out = ROOT / "data" / "customers.csv"
out.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(out, index=False)
print(f"Wrote {len(df):,} rows to {out}")
print(f"Overall churn rate: {df['churned'].mean():.1%}")
