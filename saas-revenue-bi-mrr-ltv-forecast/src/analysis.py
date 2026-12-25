"""MRR bridge, NRR, LTV, data-quality checks, forecast holdout.
See README for KPI definitions."""
import pandas as pd
df = pd.read_csv("data/monthly_mrr.csv")
print(df.tail())
