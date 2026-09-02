# Data Dictionary & Controls

## Payments
- `merchant_id`, `user_id`, `transaction_id`: synthetic primary/foreign identifiers.
- `transaction_time`: transaction timestamp in the 30-day synthetic window.
- `amount_inr`: transaction value in Indian Rupees.
- `payment_method`: UPI, Wallet, Card or Netbanking.
- `status`: captured, failed or chargeback.
- `risk_score`: synthetic 0–100 risk indicator.

## Credit
- `credit_bureau_score`: bureau score; 20% missing values intentionally represent thin-file applicants.
- `is_thin_file`: direct missingness indicator engineered before the train/test split.
- `default`: seeded binary target.
- Behavioural fields include transaction hour, new-device indicator and transaction amount.

## Advisory
All securities and investor profiles are fictional exercise inputs. `analyst_expected_return` is deliberately separate from CAPM and is never used in the prescribed CAPM calculation.

## Control principles
1. Synthetic-only data.
2. Reproducible seed 42 for graded generators.
3. Training-only fitting for credit preprocessing.
4. Reconciliation match rate is distinct from discrepancy categories.
5. Advisory escalation is deterministic at portfolio volatility >20%.
6. Part 3 graded AI mode is keyless and offline.
