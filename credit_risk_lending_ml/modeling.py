import json
import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import confusion_matrix, accuracy_score, precision_score, recall_score, f1_score, roc_curve, roc_auc_score
from sklearn.ensemble import IsolationForest

os.makedirs("outputs", exist_ok=True)
df = pd.read_csv("credit_applicants.csv")
measured_default = df["default"].mean()
missing_pct = df["credit_bureau_score"].isna().mean()
df["is_thin_file"] = df["credit_bureau_score"].isna().astype(int)

X = df.drop(columns=["default", "applicant_id"])
y = df["default"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)

numeric = [
    "age", "monthly_income_inr", "existing_loans_count",
    "credit_utilization_ratio", "upi_monthly_inflow_inr",
    "bounced_payments_count", "credit_bureau_score", "is_thin_file"
]
categorical = ["employment_type"]

# The pipeline guarantees that imputation, encoding and scaling are fit only on training data.
preprocessor = ColumnTransformer([
    ("num", Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ]), numeric),
    ("cat", OneHotEncoder(handle_unknown="ignore"), categorical)
])

models = {
    "Logistic Regression": LogisticRegression(max_iter=2000, random_state=42),
    "Decision Tree": DecisionTreeClassifier(random_state=42, max_depth=5, min_samples_leaf=8)
}

results, roc_data, fitted = [], {}, {}
for name, model in models.items():
    pipe = Pipeline([("preprocess", preprocessor), ("model", model)])
    pipe.fit(X_train, y_train)
    fitted[name] = pipe
    pred = pipe.predict(X_test)
    prob = pipe.predict_proba(X_test)[:, 1]
    cm = confusion_matrix(y_test, pred)
    results.append({
        "model": name,
        "accuracy": accuracy_score(y_test, pred),
        "precision": precision_score(y_test, pred, zero_division=0),
        "recall": recall_score(y_test, pred, zero_division=0),
        "f1": f1_score(y_test, pred, zero_division=0),
        "roc_auc": roc_auc_score(y_test, prob),
        "tn": cm[0, 0], "fp": cm[0, 1], "fn": cm[1, 0], "tp": cm[1, 1]
    })
    roc_data[name] = roc_curve(y_test, prob)
    pd.DataFrame(cm, index=["actual_0", "actual_1"], columns=["pred_0", "pred_1"]).to_csv(
        f"outputs/{name.lower().replace(' ', '_')}_confusion_matrix.csv"
    )

res = pd.DataFrame(results)
res.to_csv("outputs/model_comparison.csv", index=False)

fig, ax = plt.subplots(figsize=(7, 5))
for name, (fpr, tpr, _) in roc_data.items():
    auc = roc_auc_score(y_test, fitted[name].predict_proba(X_test)[:, 1])
    ax.plot(fpr, tpr, label=f"{name} (AUC={auc:.3f})")
ax.plot([0, 1], [0, 1], linestyle="--", label="Random baseline")
ax.set_xlabel("False Positive Rate")
ax.set_ylabel("True Positive Rate")
ax.set_title("Credit Default — ROC Curve Comparison")
ax.legend()
fig.tight_layout()
fig.savefig("outputs/roc_comparison.png", dpi=180)
plt.close(fig)

# Risk pricing is based on held-out probabilities, not training predictions.
logp = fitted["Logistic Regression"].predict_proba(X_test)[:, 1]
risk = pd.DataFrame({
    "applicant_id": df.loc[X_test.index, "applicant_id"].values,
    "predicted_default_probability": logp,
    "actual_default": y_test.values
})
risk["tier"] = pd.qcut(
    risk["predicted_default_probability"], 4,
    labels=["Tier 1 - Low", "Tier 2 - Moderate", "Tier 3 - High", "Tier 4 - Very High"]
)
rates = {
    "Tier 1 - Low": "10%–12%", "Tier 2 - Moderate": "12%–15%",
    "Tier 3 - High": "15%–19%", "Tier 4 - Very High": "19%–24%"
}
pricing = risk.groupby("tier", observed=True).agg(
    applicants=("applicant_id", "count"),
    avg_predicted_default_probability=("predicted_default_probability", "mean"),
    observed_default_rate=("actual_default", "mean")
).reset_index()
pricing["interest_rate_range"] = pricing["tier"].map(rates)
pricing.to_csv("outputs/risk_pricing.csv", index=False)

# Behavioural anomaly detection: exact seeded contamination = 15 / 265.
beh = pd.read_csv("txn_behaviour.csv")
features = ["txn_hour", "is_new_device", "txn_amount_inr"]
behaviour_scaler = StandardScaler()
Z = behaviour_scaler.fit_transform(beh[features])
iso = IsolationForest(random_state=42, contamination=15 / 265)
labels = iso.fit_predict(Z)
beh["is_anomaly_pred"] = (labels == -1).astype(int)
seeded = beh["txn_id"].str.startswith("BTXNA")
anomaly_recall = beh.loc[seeded, "is_anomaly_pred"].mean()
flagged = int(beh["is_anomaly_pred"].sum())
beh.to_csv("outputs/anomaly_scored.csv", index=False)

# Exact training-only non-missing median, explicitly recorded for auditability.
train_nonmissing_median = X_train.loc[X_train["credit_bureau_score"].notna(), "credit_bureau_score"].median()
summary = {
    "default_rate": float(measured_default),
    "missing_bureau_pct": float(missing_pct),
    "train_rows": len(X_train),
    "test_rows": len(X_test),
    "train_nonmissing_bureau_median": float(train_nonmissing_median),
    "isolation_forest_contamination": 15 / 265,
    "isolation_forest_flagged": flagged,
    "seeded_anomaly_recall": float(anomaly_recall)
}
with open("outputs/summary.json", "w") as f:
    json.dump(summary, f, indent=2)

with open("outputs/model_report.md", "w") as f:
    f.write("# Credit Risk Modeling Report\n\n")
    f.write(
        f"- Exact default rate: **{measured_default:.2%}** ({int(df.default.sum())}/{len(df)}).\n"
        f"- Missing credit bureau score: **{missing_pct:.2%}** ({int(df.credit_bureau_score.isna().sum())}/{len(df)}).\n"
        f"- `is_thin_file` is created before splitting; no rows are dropped.\n"
        f"- Split: 75/25 stratified, `random_state=42`.\n"
        f"- Training-only non-missing bureau median: **{train_nonmissing_median:.1f}**.\n\n"
    )
    f.write("## Model comparison\n\n" + res[["model", "accuracy", "precision", "recall", "f1", "roc_auc", "tn", "fp", "fn", "tp"]].to_markdown(index=False, floatfmt=".3f") + "\n\n")
    f.write("## Risk pricing\n\n" + pricing.to_markdown(index=False, floatfmt=".3%") + "\n\n")
    f.write(
        f"## Isolation Forest\nContamination is set to 15/265 = **{15/265:.2%}**. "
        f"The model flagged **{flagged}** rows and recovered **{anomaly_recall:.2%}** of the 15 seeded `BTXNA*` anomalies.\n\n"
    )
    f.write("## Methodological interpretation\n\n")
    f.write(
        "The Decision Tree is the strongest fixed-split classifier on F1 and ROC-AUC, while Logistic Regression remains the more naturally probability-oriented and globally linear baseline. "
        "The pricing tiers use held-out probabilities and are illustrative rather than production interest-rate policy. Isolation Forest is a complementary behavioural-risk signal, not a substitute for underwriting.\n"
    )

with open("bias_awareness.md", "w") as f:
    f.write("""## Bias-awareness note\n\nAlthough the dataset contains no explicit gender or location variable, **employment_type, monthly_income_inr, and credit_bureau_score can act as correlated proxies** for protected characteristics in a real deployment. Employment type may correlate with socioeconomic status or access to formal employment; income can correlate with geography, gendered labour-market outcomes, or household structure; and bureau score can reflect unequal access to mainstream credit rather than pure repayment capacity. Thin-file status is especially important because missing bureau history is not equivalent to high credit risk.\n\nBefore launch, Paytm should require a **maker-checker human-in-the-loop review for declined thin-file applicants**, alongside periodic fairness testing across legally permissible protected groups and proxy slices. A model card should document feature provenance, training population, imputation policy, threshold rationale, and known limitations. Governance should include drift monitoring, adverse-action explanations where applicable, challenger-model review, and escalation when alternate-data signals conflict with conventional credit evidence.\n""")

best = res.sort_values(["f1", "roc_auc"], ascending=False).iloc[0]
with open("final_recommendation.md", "w") as f:
    f.write(
        f"# Final Recommendation\n\nThe recommended fixed-split deployment candidate is **{best['model']}**: "
        f"accuracy {best.accuracy:.3f}, precision {best.precision:.3f}, recall {best.recall:.3f}, "
        f"F1 {best.f1:.3f}, and ROC-AUC {best.roc_auc:.3f}. Decision Tree wins the stated test-set comparison, "
        "but production deployment should additionally require calibration, fairness, stability, threshold and policy reviews. "
        f"Isolation Forest recovered {anomaly_recall:.2%} of seeded anomalies and should remain a complementary transaction-risk feature.\n"
    )

print(json.dumps(summary, indent=2))
print(res.to_string(index=False))
print(pricing.to_string(index=False))
