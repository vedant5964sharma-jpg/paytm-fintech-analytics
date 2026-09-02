from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PAY = ROOT / "payments_fraud_analytics"
CR = ROOT / "credit_risk_lending_ml"
AI = ROOT / "ai_advisory_blockchain"

def test_exact_seed_artifacts():
    assert len(pd.read_csv(PAY / "ledger.csv")) == 547
    assert len(pd.read_csv(PAY / "merchants.csv")) == 40
    assert len(pd.read_csv(PAY / "users.csv")) == 365
    assert len(pd.read_csv(CR / "credit_applicants.csv")) == 400
    assert pd.read_csv(CR / "credit_applicants.csv")["credit_bureau_score"].isna().sum() == 80
    assert len(pd.read_csv(CR / "txn_behaviour.csv")) == 265
    assert pd.read_csv(CR / "txn_behaviour.csv")["txn_id"].str.startswith("BTXNA").sum() == 15

def test_sql_schema_and_seed_fraud():
    conn = sqlite3.connect(PAY / "paytm_payments.db")
    tables = {r[0] for r in conn.execute("select name from sqlite_master where type='table'")}
    assert {"merchants", "users", "transactions"} <= tables
    burner = conn.execute("""SELECT COUNT(*) FROM transactions t JOIN users u ON t.user_id=u.user_id
        WHERE t.status='chargeback' AND julianday(t.transaction_time)>=julianday(u.signup_date)
        AND julianday(t.transaction_time)-julianday(u.signup_date)<30""").fetchone()[0]
    assert burner == 15
    velocity = conn.execute("""WITH b AS (
        SELECT user_id, datetime((strftime('%s',transaction_time)/600)*600,'unixepoch') bucket FROM transactions)
        SELECT COUNT(*) FROM (SELECT user_id,bucket FROM b GROUP BY user_id,bucket HAVING COUNT(*)>=3)""").fetchone()[0]
    assert velocity >= 8
    conn.close()

def test_reconciliation_headline_metrics():
    ledger = pd.read_csv(PAY / "ledger.csv")
    gateway = pd.read_csv(PAY / "gateway_export.csv")
    common = ledger.merge(gateway, on="transaction_id", suffixes=("_ledger", "_gateway"))
    matched = common[(common.amount_inr_ledger == common.amount_inr_gateway) & (common.status_ledger == common.status_gateway)]
    assert len(matched) / len(ledger) == 0.9049356489945156

def test_ml_summary():
    summary = pd.read_json(CR / "outputs/summary.json", typ="series")
    assert float(summary["default_rate"]) == 0.2025
    assert int(summary["train_rows"]) == 300 and int(summary["test_rows"]) == 100
    assert float(summary["seeded_anomaly_recall"]) >= 0

def test_advisory_escalation_and_dcf():
    import sys
    sys.path.insert(0, str(AI))
    from advisory_agent import run_agent
    aggressive = run_agent({"investor_id":"TEST","risk_tolerance":"Aggressive","horizon_years":5,"investment_amount_inr":100000})
    conservative = run_agent({"investor_id":"TEST","risk_tolerance":"Conservative","horizon_years":5,"investment_amount_inr":100000})
    assert aggressive["status"] == "ESCALATED_TO_HUMAN_ADVISOR"
    assert conservative["status"] == "FINALIZED"
    assert abs(aggressive["portfolio_std"] - 0.2058) < 0.001
