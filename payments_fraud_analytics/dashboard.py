import os
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.table import table

os.makedirs("dashboard", exist_ok=True)
ledger = pd.read_csv("ledger.csv", parse_dates=["transaction_time"])
merchants = pd.read_csv("merchants.csv")
gateway = pd.read_csv("gateway_export.csv")
df = ledger.merge(merchants, on="merchant_id", how="left")

common = ledger.merge(gateway, on="transaction_id", how="inner", suffixes=("_ledger", "_gateway"))
matched = common[(common.amount_inr_ledger == common.amount_inr_gateway) & (common.status_ledger == common.status_gateway)]
match_rate = len(matched) / len(ledger)
chargeback_ratio = (ledger.status.eq("chargeback").sum() / len(ledger))
success_rate = (ledger.status.eq("captured").sum() / len(ledger))
total_gmv = ledger.amount_inr.sum()

with open("dashboard/interpretations.md", "w") as f:
    f.write(f"# Dashboard Interpretations\n\n")
    f.write(f"## Headline\nTotal GMV is INR {total_gmv:,.0f}; captured success rate is {success_rate:.2%}. The reconciliation match rate is {match_rate:.2%}, reflecting rows that exist in both exports with identical amount and status, while the chargeback ratio is {chargeback_ratio:.2%} on a count basis. The gap between operational success and reconciliation match quality highlights why payment operations need both transaction KPIs and control metrics.\n\n")
    f.write("## Trends\nDaily GMV shows the platform's payment volume across the 30-day synthetic window, while chargeback counts identify days where loss events concentrate. Spikes should be investigated alongside merchant, user, and risk-score context rather than interpreted as causal on their own.\n\n")
    f.write("## Breakdown\nUPI is expected to dominate transaction volume because the seed data assigns it the highest payment-method probability. Category GMV is more dependent on the seeded merchant mix and transaction amounts, making it useful for prioritising operational review by business vertical.\n\n")
    f.write("## Details\nThe detail table ranks merchants by transaction count and flags merchants above a 1% count-based chargeback ratio. This deliberately uses a low threshold so the dashboard surfaces operationally relevant merchants for review, while the small synthetic sample means flagged merchants should not be treated as proof of persistent real-world risk.\n")

# headline scorecards
fig, ax = plt.subplots(figsize=(12, 3.2)); ax.axis('off')
metrics = [("Total GMV", f"INR {total_gmv:,.0f}"), ("Success Rate", f"{success_rate:.2%}"), ("Match Rate", f"{match_rate:.2%}"), ("Chargeback Ratio", f"{chargeback_ratio:.2%}")]
for i,(label,val) in enumerate(metrics):
    ax.text(0.125+i*0.25,0.55,val,ha='center',va='center',fontsize=22,fontweight='bold')
    ax.text(0.125+i*0.25,0.25,label,ha='center',va='center',fontsize=11)
ax.set_title("Payments & Fraud — Headline Layer", fontsize=16, pad=14)
fig.tight_layout(); fig.savefig("dashboard/01_headline.png", dpi=180, bbox_inches='tight'); plt.close(fig)

# trends
daily = ledger.assign(day=ledger.transaction_time.dt.date).groupby('day').agg(gmv=('amount_inr','sum'), chargebacks=('status',lambda s:(s=='chargeback').sum()))
fig, ax1 = plt.subplots(figsize=(12,5)); ax1.plot(daily.index, daily.gmv, marker='o', linewidth=1.8); ax1.set_ylabel('Daily GMV (INR)'); ax1.tick_params(axis='x', rotation=45)
ax2=ax1.twinx(); ax2.plot(daily.index, daily.chargebacks, marker='s', linestyle='--'); ax2.set_ylabel('Chargeback count')
ax1.set_title('30-Day Payment Trends'); fig.tight_layout(); fig.savefig('dashboard/02_trends.png',dpi=180,bbox_inches='tight'); plt.close(fig)

# breakdown
method = df.groupby("payment_method").amount_inr.sum().sort_values(ascending=False)
cat = df.groupby("category").amount_inr.sum().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(9,5)); ax.bar(method.index, method.values); ax.set_ylabel("GMV (INR)"); ax.set_title("GMV by Payment Method"); fig.tight_layout(); fig.savefig("dashboard/03_payment_method.png", dpi=180, bbox_inches="tight"); plt.close(fig)
fig, ax = plt.subplots(figsize=(10,5)); ax.bar(cat.index, cat.values); ax.set_ylabel("GMV (INR)"); ax.set_title("GMV by Merchant Category"); ax.tick_params(axis="x", rotation=35); fig.tight_layout(); fig.savefig("dashboard/03_category.png", dpi=180, bbox_inches="tight"); plt.close(fig)

# details table
merchant_stats=df.groupby(['merchant_id','merchant_name']).agg(transaction_count=('transaction_id','count'), chargebacks=('status',lambda s:(s=='chargeback').sum()), gmv=('amount_inr','sum')).reset_index()
merchant_stats['chargeback_ratio']=merchant_stats.chargebacks/merchant_stats.transaction_count
merchant_stats['flag']=merchant_stats.chargeback_ratio>0.01
top=merchant_stats.sort_values(['transaction_count','gmv'],ascending=False).head(10).copy()
top['chargeback_ratio']=top.chargeback_ratio.map(lambda x:f'{x:.2%}')
top['gmv']=top.gmv.map(lambda x:f'INR {x:,.0f}')
top['flag']=top.flag.map({True:'REVIEW',False:'OK'})
fig,ax=plt.subplots(figsize=(12,4.8)); ax.axis('off'); tbl=ax.table(cellText=top[['merchant_id','merchant_name','transaction_count','chargebacks','chargeback_ratio','gmv','flag']].values, colLabels=['ID','Merchant','Txns','CB','CB Ratio','GMV','Flag'],loc='center',cellLoc='center'); tbl.auto_set_font_size(False); tbl.set_fontsize(9); tbl.scale(1,1.5)
# Conditional highlighting of merchants above the 1% count-based chargeback threshold.
for i, flag in enumerate(top['flag'], start=1):
    if flag == 'REVIEW':
        for j in range(len(top.columns)):
            tbl[(i, j)].set_facecolor('#FFF2CC')
ax.set_title('Top 10 Merchants — Details Layer',fontsize=15,pad=10); fig.tight_layout(); fig.savefig('dashboard/04_details.png',dpi=180,bbox_inches='tight'); plt.close(fig)

pd.DataFrame({'metric':['total_gmv_inr','success_rate','match_rate','chargeback_ratio'], 'value':[total_gmv,success_rate,match_rate,chargeback_ratio]}).to_csv('dashboard/headline_metrics.csv',index=False)
print('Dashboard created:', total_gmv, success_rate, match_rate, chargeback_ratio)
