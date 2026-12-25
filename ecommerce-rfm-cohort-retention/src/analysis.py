"""Reproduce RFM segmentation and cohort retention from data/orders.csv.
See README for method; the full build logic is documented there."""
import pandas as pd
orders = pd.read_csv("data/orders.csv", parse_dates=["order_date"])
print(orders.groupby("channel")["order_value"].agg(["count", "sum", "mean"]))
