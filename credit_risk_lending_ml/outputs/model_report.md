# Credit Risk Modeling Report

- Exact default rate: **20.25%** (81/400).
- Missing credit bureau score: **20.00%** (80/400).
- `is_thin_file` is created before splitting; no rows are dropped.
- Split: 75/25 stratified, `random_state=42`.
- Training-only non-missing bureau median: **612.0**.

## Model comparison

| model               |   accuracy |   precision |   recall |    f1 |   roc_auc |   tn |   fp |   fn |   tp |
|:--------------------|-----------:|------------:|---------:|------:|----------:|-----:|-----:|-----:|-----:|
| Logistic Regression |      0.760 |       0.389 |    0.350 | 0.368 |     0.719 |   69 |   11 |   13 |    7 |
| Decision Tree       |      0.770 |       0.421 |    0.400 | 0.410 |     0.745 |   69 |   11 |   12 |    8 |

## Risk pricing

| tier               |   applicants |   avg_predicted_default_probability |   observed_default_rate | interest_rate_range   |
|:-------------------|-------------:|------------------------------------:|------------------------:|:----------------------|
| Tier 1 - Low       |           25 |                              2.014% |                  8.000% | 10%–12%               |
| Tier 2 - Moderate  |           25 |                              7.293% |                 12.000% | 12%–15%               |
| Tier 3 - High      |           25 |                             23.361% |                 20.000% | 15%–19%               |
| Tier 4 - Very High |           25 |                             58.699% |                 40.000% | 19%–24%               |

## Isolation Forest
Contamination is set to 15/265 = **5.66%**. The model flagged **15** rows and recovered **73.33%** of the 15 seeded `BTXNA*` anomalies.

## Methodological interpretation

The Decision Tree is the strongest fixed-split classifier on F1 and ROC-AUC, while Logistic Regression remains the more naturally probability-oriented and globally linear baseline. The pricing tiers use held-out probabilities and are illustrative rather than production interest-rate policy. Isolation Forest is a complementary behavioural-risk signal, not a substitute for underwriting.
