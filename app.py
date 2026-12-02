"""Read-only Streamlit frontend for the existing offline analytics outputs."""
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
PAY = ROOT / "payments_fraud_analytics"
CREDIT = ROOT / "credit_risk_lending_ml" / "outputs"
AI = ROOT / "ai_advisory_blockchain"

st.set_page_config(page_title="Paytm Fintech Analytics", layout="wide")
st.title("Paytm Fintech Analytics")
st.caption("Educational capstone | Synthetic data | Offline advisory simulation")
st.sidebar.info("Displays saved pipeline outputs. Run python run_all.py to refresh them.")

def read_csv(path):
    try:
        return pd.read_csv(path)
    except (OSError, ValueError) as exc:
        st.warning(f"Cannot read {path.name}: {exc}")
        return None

def show_table(path):
    data = read_csv(path)
    if data is not None:
        st.dataframe(data, use_container_width=True, hide_index=True)

def show_image(path):
    if path.is_file():
        st.image(str(path), use_container_width=True)
    else:
        st.info(f"Missing {path.name}. Run the analytics pipeline.")

def show_report(path):
    try:
        st.markdown(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError):
        st.info(f"Missing or unreadable report: {path.name}")

page = st.sidebar.radio("Module", ["Payments & Fraud", "Credit Risk", "AI Advisory"])

if page == "Payments & Fraud":
    st.header("Payments & Fraud")
    metrics = read_csv(PAY / "dashboard" / "headline_metrics.csv")
    if metrics is not None and {"metric", "value"}.issubset(metrics.columns):
        values = metrics.set_index("metric")["value"]
        cols = st.columns(4)
        for col, key, label, fmt in zip(cols,
            ["total_gmv_inr", "success_rate", "match_rate", "chargeback_ratio"],
            ["Total GMV", "Success rate", "Match rate", "Chargeback ratio"],
            ["₹{:,.0f}", "{:.2%}", "{:.2%}", "{:.2%}"]):
            value = pd.to_numeric(values.get(key), errors="coerce")
            col.metric(label, fmt.format(value) if pd.notna(value) else "N/A")
    for name in ["02_trends.png", "03_payment_method.png", "03_category.png", "04_details.png"]:
        show_image(PAY / "dashboard" / name)
    st.subheader("Explore transactions")
    ledger = read_csv(PAY / "ledger.csv")
    if ledger is not None and {"payment_method", "status", "risk_score"}.issubset(ledger.columns):
        methods = st.multiselect("Payment method", sorted(ledger.payment_method.dropna().unique()))
        statuses = st.multiselect("Status", sorted(ledger.status.dropna().unique()))
        minimum = st.slider("Minimum recorded risk score", 0, 100, 0)
        filtered = ledger[pd.to_numeric(ledger.risk_score, errors="coerce") >= minimum]
        if methods:
            filtered = filtered[filtered.payment_method.isin(methods)]
        if statuses:
            filtered = filtered[filtered.status.isin(statuses)]
        st.caption(f"{len(filtered)} transactions")
        st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.subheader("Reconciliation")
    for name in ["missing_in_gateway", "extra_in_gateway", "amount_mismatches", "status_mismatches"]:
        with st.expander(name.replace("_", " ").title()):
            show_table(PAY / f"recon_{name}.csv")
    with st.expander("SQL analysis results"):
        show_report(PAY / "sql_query_outputs.md")

elif page == "Credit Risk":
    st.header("Credit Risk & Lending")
    st.subheader("Model comparison")
    show_table(CREDIT / "model_comparison.csv")
    show_image(CREDIT / "roc_comparison.png")
    for model in ["logistic_regression", "decision_tree"]:
        st.subheader(model.replace("_", " ").title() + " confusion matrix")
        show_table(CREDIT / f"{model}_confusion_matrix.csv")
    st.subheader("Risk pricing")
    show_table(CREDIT / "risk_pricing.csv")
    with st.expander("Anomaly detection results"):
        show_table(CREDIT / "anomaly_scored.csv")
    with st.expander("Model report"):
        show_report(CREDIT / "model_report.md")

else:
    st.header("AI Advisory & Blockchain Risk")
    st.info("Recorded deterministic advisory outputs, not live AI or investment advice.")
    reports = {"Portfolio advisory": "agent_run.md", "Disclosure extraction": "disclosure_run.md",
               "Bull / bear debate": "debate_run.md", "DCF valuation": "dcf_report.md",
               "Blockchain risk": "blockchain_risk_note.md"}
    selected = st.selectbox("Report", list(reports))
    show_report(AI / reports[selected])
    if selected == "DCF valuation":
        st.subheader("Valuation sensitivity")
        show_table(AI / "dcf_sensitivity.csv")
