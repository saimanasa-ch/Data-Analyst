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

def project5():
    rng = np.random.default_rng(5)
    d = setup("causal-incrementality-difference-in-differences")
    regions, weeks = 40, 24
    treated = np.array([1]*20 + [0]*20)
    baseline = rng.normal(1000, 180, regions)
    rows = []
    for r in range(regions):
        for w in range(1, weeks+1):
            post = 1 if w >= 13 else 0
            season = 60*math.sin(2*math.pi*w/12)
            trend = 4*w
            lift = 0.085*baseline[r] if treated[r] and post else 0
            orders = baseline[r] + trend + season + lift + rng.normal(0, 45)
            rows.append(dict(region_id=f"R{r+1:02d}", treated=int(treated[r]), week=w,
                             post=post, orders=round(orders), revenue=round(orders*rng.normal(52, 3), 2),
                             campaign_spend=round(2500, 2) if treated[r] and post else 0))
    df = pd.DataFrame(rows)
    df.to_csv(d/"data/region_week_panel.csv", index=False)
    # Two-way fixed effects OLS: orders ~ treated*post + region FE + week FE
    y = df.orders.values.astype(float)
    X_cols = [(df.treated*df.post).values.astype(float)]
    for r in sorted(df.region_id.unique())[1:]:
        X_cols.append((df.region_id == r).values.astype(float))
    for w in range(2, weeks+1):
        X_cols.append((df.week == w).values.astype(float))
    X = np.column_stack([np.ones(len(df))] + X_cols)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    dof = len(y) - np.linalg.matrix_rank(X)
    sigma2 = (resid @ resid) / dof
    cov = sigma2 * np.linalg.pinv(X.T @ X)
    did, se = beta[1], math.sqrt(cov[1, 1])
    ci_lo, ci_hi = did - 1.96*se, did + 1.96*se
    base_treated = df[(df.treated==1)&(df.post==0)].orders.mean()
    pct = did / base_treated * 100
    # Placebo: fake start week 7, pre-period only
    pre = df[df.week <= 12].copy()
    pre["fake_post"] = (pre.week >= 7).astype(int)
    g = pre.groupby(["treated", "fake_post"]).orders.mean().unstack()
    placebo = (g.loc[1,1]-g.loc[1,0]) - (g.loc[0,1]-g.loc[0,0])
    # Event study: treated-control gap by week, normalised to week 12
    gap = df.groupby(["week","treated"]).orders.mean().unstack()
    gap["gap"] = gap[1] - gap[0]
    gap["gap_vs_week12"] = gap["gap"] - gap.loc[12, "gap"]
    gap.reset_index().to_csv(d/"reports/event_study_gap.csv", index=False)
    incr_orders = did * 20 * 12
    aov = df.revenue.sum() / df.orders.sum()
    incr_rev = incr_orders * aov
    spend = df.campaign_spend.sum()
    roas = incr_rev / spend
    summary = pd.DataFrame([dict(did_orders_per_region_week=round(did,1), se=round(se,1),
        ci_low=round(ci_lo,1), ci_high=round(ci_hi,1), pct_lift=round(pct,2),
        placebo_did=round(placebo,1), incremental_orders=round(incr_orders),
        incremental_revenue=round(incr_rev), campaign_spend=spend, incremental_roas=round(roas,2))])
    summary.to_csv(d/"reports/did_summary.csv", index=False)
    idx = df.groupby(["week","treated"]).orders.mean().unstack()
    idx = idx / idx.loc[1:12].mean() * 100
    fig, ax = plt.subplots(figsize=(8,4.5))
    ax.plot(idx.index, idx[1], marker="o", label="Treated regions")
    ax.plot(idx.index, idx[0], marker="o", label="Control regions")
    ax.axvline(12.5, linestyle="--", color="grey"); ax.set_xlabel("Week"); ax.set_ylabel("Orders index (pre-period = 100)")
    ax.set_title("Campaign rollout: treated vs control regions"); ax.legend(); ax.grid(alpha=.3)
    save_chart(fig, d/"reports/charts/treated_vs_control.svg")
    (d/"sql/did_queries.sql").write_text("""-- Difference-in-differences from a region-week panel
WITH cell AS (
  SELECT treated, post, AVG(orders) AS avg_orders, AVG(revenue) AS avg_revenue
  FROM region_week_panel GROUP BY treated, post
)
SELECT
  (MAX(CASE WHEN treated=1 AND post=1 THEN avg_orders END)
 - MAX(CASE WHEN treated=1 AND post=0 THEN avg_orders END))
-(MAX(CASE WHEN treated=0 AND post=1 THEN avg_orders END)
 - MAX(CASE WHEN treated=0 AND post=0 THEN avg_orders END)) AS did_orders
FROM cell;

-- Pre-trend / event-study gap by week
SELECT week,
  AVG(CASE WHEN treated=1 THEN orders END) - AVG(CASE WHEN treated=0 THEN orders END) AS treated_control_gap
FROM region_week_panel GROUP BY week ORDER BY week;
""")
    findings = f"""# Key findings

- Difference-in-differences estimate: **+{did:.0f} orders per treated region per week** (95% CI {ci_lo:.0f} to {ci_hi:.0f}), about **{pct:.1f}%** versus the treated pre-period mean.
- Placebo test (fake start in the pre-period): {placebo:.0f} orders — close to zero, supporting parallel pre-trends.
- Estimated incremental orders over 12 post weeks: **{incr_orders:,.0f}**, incremental revenue about **${incr_rev:,.0f}** on ${spend:,.0f} spend (incremental ROAS {roas:.2f}x).
"""
    (d/"reports/key_findings.md").write_text(findings)
    (d/"README.md").write_text(f"""# Causal Incrementality: Difference-in-Differences

**Business question:** Did the regional marketing campaign actually cause extra
orders, or would treated regions have grown anyway?

> Portfolio project using a reproducible synthetic region-week panel
> (40 regions x 24 weeks). It demonstrates method; it is not real company data.

## Headline findings

- DiD estimate: **+{did:.0f} orders per treated region per week**
  (95% CI {ci_lo:.0f} to {ci_hi:.0f}), about **{pct:.1f}% lift**.
- Placebo DiD in the pre-period: {placebo:.0f} orders, close to zero.
- Incremental revenue about **${incr_rev:,.0f}**; incremental ROAS **{roas:.2f}x**.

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
""")
    return dict(name=d.name, did=did, pct=pct, roas=roas)

if __name__ == "__main__":
    print(project5())
