# Key findings

- Fraud rate 0.76% — accuracy is meaningless; PR-AUC (average precision) is **0.763**, ROC-AUC 0.976.
- Reviewing the top 1% of scored transactions catches **77%** of fraud at **49%** precision.
- Strongest signals are in `reports/model_coefficients.csv` (velocity, distance, merchant risk, device mismatch).
