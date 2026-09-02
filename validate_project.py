from pathlib import Path
import pandas as pd
import sqlite3, json
root=Path(__file__).parent
assert len(pd.read_csv(root/'payments_fraud_analytics/ledger.csv'))==547
assert len(pd.read_csv(root/'credit_risk_lending_ml/credit_applicants.csv'))==400
assert pd.read_csv(root/'credit_risk_lending_ml/credit_applicants.csv').credit_bureau_score.isna().sum()==80
assert len(pd.read_csv(root/'credit_risk_lending_ml/txn_behaviour.csv'))==265
conn=sqlite3.connect(root/'payments_fraud_analytics/paytm_payments.db')
assert pd.read_sql_query("select count(*) n from transactions",conn).iloc[0,0]==547
burner=pd.read_sql_query("""SELECT count(*) n FROM transactions t JOIN users u ON t.user_id=u.user_id WHERE t.status='chargeback' AND julianday(t.transaction_time)>=julianday(u.signup_date) AND julianday(t.transaction_time)-julianday(u.signup_date)<30""",conn).iloc[0,0]
assert burner==15
velocity=pd.read_sql_query("""WITH b AS (SELECT user_id,datetime((strftime('%s',transaction_time)/600)*600,'unixepoch') bucket FROM transactions) SELECT count(*) n FROM (SELECT user_id,bucket FROM b GROUP BY user_id,bucket HAVING count(*)>=3)""",conn).iloc[0,0]
assert velocity>=8
conn.close()
summary=json.load(open(root/'credit_risk_lending_ml/outputs/summary.json'))
assert summary['default_rate']==0.2025
assert summary['seeded_anomaly_recall']>0
print('VALIDATION PASSED')
