# Part 1 — Payments & Fraud Analytics

This module connects spreadsheet operations, relational fraud analytics, reconciliation controls, and a code-generated four-layer dashboard against the exact seed dataset required by the capstone.

## Run

```bash
cd payments_fraud_analytics
python generate_data.py
python reconcile.py
python sql_analysis.py
python dashboard.py
python build_workbook.py
```

The seed generator must be run from this folder. It produces 547 ledger rows and a 530-row gateway export after the specified discrepancy injections.

## Key results

- Ledger: **547 transactions**; GMV: **INR 382,603**.
- Captured success rate: **85.56%**.
- Chargeback ratio: **5.12%** (count-based).
- Exact reconciliation match rate: **90.49%**.
- Reconciliation discrepancies: **27 missing in gateway, 10 extra in gateway, 16 amount mismatches, 9 status mismatches**.
- SQL burner-account query surfaces all **15** seeded burner accounts.
- SQL velocity query surfaces all **8** seeded velocity clusters.

## Spreadsheet design decisions

`merchant_workbook.xlsx` uses fixed absolute VLOOKUP references to `Merchants!$A$2:$D$41`, with IFERROR fallback to `Merchant not found`. The HLOOKUP demo uses illustrative MDR-style rates: UPI 0.20%, Wallet 0.50%, Card 1.20%, Netbanking 1.50%; these are assumptions for the exercise, not actual Paytm pricing. The classification rule is **High-Value Merchant Day** when the merchant's calendar-day transaction total is **strictly greater than INR 5,000** and the merchant is not in East; a nested IF/AND formula implements the rule. `Pivot_Transactions` contains the required merchant/status amount-and-count pivot summary, and `Count_vs_Unique_Days` compares transaction count against unique active days for five merchants.

## SQL design

SQLite uses normalized `merchants`, `users`, and `transactions` tables with primary/foreign keys. The seven queries collectively demonstrate filtering, ordering, limits, distinct, grouping/having, INNER JOIN, LEFT JOIN, burner-account detection, velocity detection, and unique-day analysis. The burner boundary is explicit: transaction time must be on/after signup and less than 30 days after signup.

## Dashboard design

The dashboard is saved under `dashboard/`: headline scorecards, daily trends, payment-method and category GMV breakdowns, and a saved top-10 merchant details table. The headline match rate counts only common transaction IDs with both identical amount and status, divided by the 547 ledger rows; chargeback ratio is count-based.
