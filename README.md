# Paytm FinTech Analytics & AI Platform

[![Deploy to Streamlit](https://img.shields.io/badge/Deploy%20to-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://share.streamlit.io/deploy?repository=vedant5964sharma-jpg%2Fpaytm-fintech-analytics&branch=main&mainModule=app.py)

Click the badge to configure and deploy the dashboard on Streamlit Community Cloud. GitHub sign-in and initial deployment are required.

> **One connected fintech analytics platform — Payments & Fraud + Credit Risk ML + AI Advisory & Blockchain Risk**

This repository implements the complete 100-mark capstone as **one coherent Paytm story**, using only synthetic data and a deterministic offline AI baseline. The three modules are deliberately linked by a common operating model: detect payment risk, quantify lending risk, then support wealth decisions with transparent portfolio analytics and AI-assisted disclosure review.

## Repository map

```text
paytm_fintech_capstone/
├── README.md
├── requirements.txt
├── payments_fraud_analytics/
│   ├── generate_data.py
│   ├── merchants.csv
│   ├── users.csv
│   ├── ledger.csv
│   ├── gateway_export.csv
│   ├── merchant_workbook.xlsx
│   ├── paytm_payments.db
│   ├── sql_analysis.py
│   ├── sql_queries.sql
│   ├── sql_query_outputs.md
│   ├── reconcile.py
│   ├── recon_*.csv
│   ├── dashboard.py
│   └── dashboard/
├── credit_risk_lending_ml/
│   ├── generate_data.py
│   ├── credit_applicants.csv
│   ├── txn_behaviour.csv
│   ├── modeling.py
│   ├── bias_awareness.md
│   ├── final_recommendation.md
│   └── outputs/
└── ai_advisory_blockchain/
    ├── stock_universe.py
    ├── investor_profiles.py
    ├── disclosure_snippets.py
    ├── advisory_agent.py
    ├── extract_disclosure.py
    ├── debate.py
    ├── dcf_calculator.py
    ├── blockchain_risk_note.md
    └── recorded outputs
```

## Setup



```bash
pip install -r requirements.txt
```



## Run the Streamlit dashboard

From the repository root, run:

```bash
python -m pip install -r requirements-streamlit.txt
python -m streamlit run app.py
```

The browser opens the Payments & Fraud and Credit Risk dashboard. It reads the saved outputs already included in the repository; no API key or pipeline rerun is required. To refresh those outputs, run `python run_all.py` separately.

## Run everything

From the repository root:

```bash
cd payments_fraud_analytics && python generate_data.py && python reconcile.py && python sql_analysis.py && python dashboard.py && python build_workbook.py && cd ..
cd credit_risk_lending_ml && python generate_data.py && python modeling.py && cd ..
cd ai_advisory_blockchain && python advisory_agent.py && python extract_disclosure.py && python debate.py && python dcf_calculator.py && cd ..
```

The payment and credit generators must be run from their own folders because their CSV outputs use relative paths.



### 1. Payments — controls, not just charts

The payments module creates the exact seeded 547-row ledger, builds a normalized SQLite schema, demonstrates both spreadsheet and SQL operations, reconciles the ledger against a deliberately discrepant gateway export, and turns the same source into a four-layer executive dashboard. The headline **match rate is 90.49%**, while the reconciliation engine separately identifies 27 missing gateway rows, 10 gateway extras, 16 amount mismatches, and 9 status mismatches. The SQL layer catches all 15 seeded burner accounts and all 8 velocity clusters.

### 2. Lending — leakage-safe modeling

The credit module preserves all thin-file applicants, creates `is_thin_file` before splitting, then fits the bureau-score median and scaler only on the training split. Logistic Regression and Decision Tree use the identical stratified split and are evaluated with the full classification and ROC/AUC suite. Risk pricing is based on held-out logistic probabilities and produces a monotonic 8% → 12% → 20% → 40% observed-default progression. Isolation Forest adds a complementary transaction-behaviour signal and recovers 73.33% of seeded anomalies.

### 3. Advisory — transparent agentic design

The advisory module intentionally avoids a black-box RAG architecture because the brief asks for an agentic think-act-observe pattern. Portfolio allocation is deterministic and prescribed; CAPM uses beta only; portfolio covariance is explicit; and volatility above 20% forces human escalation. Structured disclosure extraction and the bull/bear/synthesizer debate also run deterministically in mock mode, making the submission reproducible without an API key.

## Key outputs

| Area | Result |
|---|---|
| Payments ledger | 547 rows |
| Payments GMV | INR 382,603 |
| Payment success rate | 85.56% |
| Reconciliation match rate | 90.49% |
| Chargeback ratio | 5.12% |
| Burner accounts surfaced | 15 / 15 |
| Velocity clusters surfaced | 8 / 8 |
| Credit default rate | 20.25% |
| Thin-file applicants | 80 / 400 |
| Best classifier on fixed test | Decision Tree |
| Best classifier ROC-AUC | 0.745 |
| Seeded anomaly recall | 73.33% |
| Advisory aggressive volatility | 20.58% → human escalation |
| DCF enterprise value | ~INR 1.70 billion |
| Crypto retail ceiling | 2% satellite allocation |

## Important methodological choices

- All monetary values are INR.
- Seed data is generated exactly from the supplied seed logic with `random_state/seed = 42`.
- No real Paytm customer or transaction data is used.
- Reconciliation match rate follows the brief's exact definition and is distinct from discrepancy-category counts.
- Credit preprocessing is leakage-safe: split first, then fit imputation/scaling on training only.
- `analyst_expected_return` is never used in CAPM calculations.
- AI mock mode is deterministic and keyless; optional LLM integration is not needed for grading.
- DCF terminal growth is kept sufficiently below WACC so all sensitivity cells remain mathematically valid.

## Quality assurance

The repository includes `validate_project.py` for a fast acceptance check and `tests/test_acceptance.py` for deeper regression checks covering exact row counts, seeded fraud detection, reconciliation math, ML outputs, and advisory escalation. Run `python validate_project.py` for the lightweight gate or `pytest -q` for the full test suite.

## Submission note

This repository is intentionally self-contained: source code, synthetic CSVs, SQLite database, real XLSX workbook, saved chart images, SQL outputs, model outputs, and written interpretations are all committed artifacts. No screenshots, PDFs, slides, or paid services are required.
