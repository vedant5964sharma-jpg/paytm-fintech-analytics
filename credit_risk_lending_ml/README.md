# Part 2 — Credit Risk & Lending ML

## Run

```bash
cd credit_risk_lending_ml
python generate_data.py
python modeling.py
```

## Results

The exact seeded applicant data contains **400 rows**, a measured default rate of **20.25%**, and **20.00%** missing credit-bureau scores (80 thin-file applicants). The fixed split is 75/25 stratified with `random_state=42`; the training-only median bureau score is **612.0**. Missing scores are imputed only after the split, using the training median, while the direct `is_thin_file` indicator is engineered before the split.

### Model comparison

| Model | Accuracy | Precision | Recall | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.760 | 0.389 | 0.350 | 0.368 | 0.719 |
| Decision Tree | 0.770 | 0.421 | 0.400 | 0.410 | 0.745 |

For this fixed synthetic test set, the **Decision Tree** is the stronger classifier on all reported metrics. It is therefore the recommended challenger/deployment candidate for the capstone, subject to calibration, fairness, drift and policy validation before any real lending use.

### Risk pricing

The logistic model's held-out probabilities are divided into four equal-sized risk tiers. Observed default rates rise from **8% → 12% → 20% → 40%**, satisfying the required monotonicity check. Illustrative rate bands are 10–12%, 12–15%, 15–19%, and 19–24% respectively.

### Anomaly detection

Isolation Forest uses standardized `txn_hour`, `is_new_device`, and `txn_amount_inr`, with contamination exactly **15/265 = 5.66%**. It flags 15 rows and recovers **73.33%** of the 15 seeded `BTXNA*` anomalies.

## Governance

See `bias_awareness.md`. The central concern is that employment type, income, and bureau score may become correlated proxies for protected attributes or unequal access to formal credit. The recommended control is maker-checker human review for declined thin-file applicants, backed by fairness testing, feature provenance, drift monitoring, explainability, and documented threshold governance.
