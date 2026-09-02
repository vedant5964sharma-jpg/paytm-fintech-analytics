import pandas as pd


def reconcile_payments(ledger_df, gateway_df):
    ledger_ids = set(ledger_df["transaction_id"])
    gateway_ids = set(gateway_df["transaction_id"])
    missing_in_gateway_ids = ledger_ids - gateway_ids
    extra_in_gateway_ids = gateway_ids - ledger_ids

    missing_in_gateway = ledger_df[ledger_df["transaction_id"].isin(missing_in_gateway_ids)].copy()
    extra_in_gateway = gateway_df[gateway_df["transaction_id"].isin(extra_in_gateway_ids)].copy()

    common = pd.merge(
        ledger_df, gateway_df, on="transaction_id", how="inner", suffixes=("_ledger", "_gateway")
    )
    amount_mismatches = common[common["amount_inr_ledger"] != common["amount_inr_gateway"]].copy()
    amount_mismatches["difference_inr"] = amount_mismatches["amount_inr_gateway"] - amount_mismatches["amount_inr_ledger"]
    status_mismatches = common[common["status_ledger"] != common["status_gateway"]].copy()
    return missing_in_gateway, extra_in_gateway, amount_mismatches, status_mismatches


if __name__ == "__main__":
    ledger = pd.read_csv("ledger.csv", parse_dates=["transaction_time"])
    gateway = pd.read_csv("gateway_export.csv", parse_dates=["transaction_time"])
    results = reconcile_payments(ledger, gateway)
    names = ["missing_in_gateway", "extra_in_gateway", "amount_mismatches", "status_mismatches"]
    for name, df in zip(names, results):
        print(f"{name}: {len(df)}")
    results[0].to_csv("recon_missing_in_gateway.csv", index=False)
    results[1].to_csv("recon_extra_in_gateway.csv", index=False)
    results[2].to_csv("recon_amount_mismatches.csv", index=False)
    results[3].to_csv("recon_status_mismatches.csv", index=False)
