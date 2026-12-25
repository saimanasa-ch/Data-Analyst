"""Churn and retention analysis: segments, cohorts, revenue at risk, risk tiers."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "customers.csv")
reports = ROOT / "reports"
charts = reports / "charts"
charts.mkdir(parents=True, exist_ok=True)

def segment(column: str) -> pd.DataFrame:
    out = (
        df.groupby(column, observed=True)
        .agg(customers=("customer_id", "count"), churned=("churned", "sum"),
             churn_rate=("churned", "mean"), avg_monthly_charges=("monthly_charges", "mean"),
             monthly_revenue=("monthly_charges", "sum"))
        .reset_index()
        .sort_values("churn_rate", ascending=False)
    )
    out["revenue_at_risk_monthly"] = (
        df[df["churned"] == 1].groupby(column, observed=True)["monthly_charges"].sum()
        .reindex(out[column]).fillna(0).values
    )
    return out

segments = {name: segment(name) for name in
            ["contract_type", "payment_method", "plan", "signup_cohort"]}
for name, table in segments.items():
    table.to_csv(reports / f"churn_by_{name}.csv", index=False)

# Tenure bands show where retention improves.
df["tenure_band"] = pd.cut(
    df["tenure_months"], [0, 6, 12, 24, 48, 100],
    labels=["0-6m", "7-12m", "13-24m", "25-48m", "49m+"],
)
tenure = segment("tenure_band")
tenure.to_csv(reports / "churn_by_tenure_band.csv", index=False)

# Explainable rule-based risk score (not a black-box model).
df["risk_points"] = (
    (df["contract_type"] == "Month-to-month") * 3
    + (df["tenure_months"] <= 12) * 2
    + (df["support_tickets_90d"] >= 3) * 2
    + (df["late_payments_12m"] >= 2) * 2
    + (df["usage_score"] < 40) * 2
    + (df["monthly_charges"] >= 90) * 1
    + (df["payment_method"] == "Electronic check") * 1
)
df["risk_tier"] = pd.cut(df["risk_points"], [-1, 2, 5, 8, 20],
                         labels=["Low", "Medium", "High", "Critical"])
risk = segment("risk_tier")
risk.to_csv(reports / "churn_by_risk_tier.csv", index=False)
df.sort_values("risk_points", ascending=False).to_csv(
    reports / "customers_with_risk_tier.csv", index=False
)

overall = df["churned"].mean()
revenue_at_risk = df.loc[df["churned"] == 1, "monthly_charges"].sum()
contract = segments["contract_type"].set_index("contract_type")
critical = risk.set_index("risk_tier").loc["Critical"]

findings = f"""# Key findings

> Dataset: 8,000 synthetic subscription customers. Results demonstrate method,
> not a real company's performance.

- **Overall churn:** {overall:.1%} ({df['churned'].sum():,} of {len(df):,} customers).
- **Monthly revenue represented by churned customers:** ${revenue_at_risk:,.0f}.
- **Contract is the strongest segment signal:** month-to-month churn is
  {contract.loc['Month-to-month', 'churn_rate']:.1%}, versus
  {contract.loc['Two year', 'churn_rate']:.1%} for two-year contracts.
- **The Critical risk tier is small but concentrated:** {critical['customers']:,.0f}
  customers ({critical['customers'] / len(df):.1%} of the base) churn at
  {critical['churn_rate']:.1%}.

## Recommended retention actions

1. Offer month-to-month customers a reason to commit before month 12:
   annual-plan discount, price lock, or onboarding check-in.
2. Trigger proactive support outreach after the third ticket in 90 days;
   do not wait for a cancellation request.
3. Add payment-failure recovery (retry, reminder, card-update link) for
   customers with repeated late payments.
4. Run a save-play experiment on High/Critical customers and measure
   incremental retention against a holdout group, not just offer take-up.

## How to explain this project in an interview

Start with the business question, then the segment and cohort cuts, then the
explainable risk tier, and finish with the experiment you would run next.
Be explicit that the data is synthetic and the risk score is rule-based.
"""
(reports / "key_findings.md").write_text(findings)

# Charts
plt.rcParams.update({"figure.figsize": (8, 4.5), "axes.titlesize": 12})
for name, title in [("contract_type", "Churn rate by contract type"),
                    ("payment_method", "Churn rate by payment method")]:
    table = segments[name].sort_values("churn_rate")
    fig, ax = plt.subplots()
    ax.barh(table[name], table["churn_rate"] * 100, color="#2563eb")
    ax.set_xlabel("Churn rate (%)")
    ax.set_title(title)
    for i, value in enumerate(table["churn_rate"] * 100):
        ax.text(value + 0.5, i, f"{value:.1f}%", va="center")
    fig.tight_layout()
    fig.savefig(charts / f"churn_by_{name}.png", dpi=180)
    fig.savefig(charts / f"churn_by_{name}.svg")
    plt.close(fig)

cohort = segments["signup_cohort"].sort_values("signup_cohort")
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(cohort["signup_cohort"], cohort["churn_rate"] * 100, marker="o", color="#2563eb")
ax.axhline(overall * 100, linestyle="--", color="#64748b", label="Overall churn")
ax.set_ylabel("Churn rate (%)")
ax.set_title("Churn rate by signup cohort")
ax.tick_params(axis="x", rotation=60)
ax.legend()
fig.tight_layout()
fig.savefig(charts / "churn_by_signup_cohort.png", dpi=180)
fig.savefig(charts / "churn_by_signup_cohort.svg")
plt.close(fig)

print(findings)
