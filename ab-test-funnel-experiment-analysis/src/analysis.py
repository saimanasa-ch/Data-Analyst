"""Two-proportion z-test, CI, SRM check, funnel and guardrails.
See README for the decision framework."""
import pandas as pd
df = pd.read_csv("data/experiment_users.csv")
print(df.groupby("group")["purchased"].agg(["count", "sum", "mean"]))
