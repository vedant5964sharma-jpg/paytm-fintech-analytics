import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

ledger = pd.read_csv('ledger.csv', parse_dates=['transaction_time'])
merchants = pd.read_csv('merchants.csv')
wb=Workbook(); ws=wb.active; ws.title='Transactions_View'
headers=['transaction_id','user_id','merchant_id','transaction_time','amount_inr','payment_method','status','risk_score','merchant_name','category','region','mdr_fee_pct','classification']
ws.append(headers)
for r in ledger.itertuples(index=False): ws.append(list(r)+['','','','',''])
# lookup formulas
for row in range(2, len(ledger)+2):
    ws[f'I{row}']=f'=IFERROR(VLOOKUP(C{row},Merchants!$A$2:$D$41,2,FALSE),"Merchant not found")'
    ws[f'J{row}']=f'=IFERROR(VLOOKUP(C{row},Merchants!$A$2:$D$41,3,FALSE),"Merchant not found")'
    ws[f'K{row}']=f'=IFERROR(VLOOKUP(C{row},Merchants!$A$2:$D$41,4,FALSE),"Merchant not found")'
    ws[f'L{row}']=f'=HLOOKUP(F{row},Fee_Lookup!$B$1:$E$2,2,FALSE)'
    ws[f'M{row}']=f'=IF(K{row}="East","Normal",IF(AND(SUMIFS($E$2:$E${len(ledger)+1},$C$2:$C${len(ledger)+1},C{row},$D$2:$D${len(ledger)+1},">="&INT(D{row}),$D$2:$D${len(ledger)+1},"<"&INT(D{row})+1)>5000,K{row}<>"East"),"High-Value Merchant Day","Normal"))'

mws=wb.create_sheet('Merchants'); mws.append(list(merchants.columns));
for r in merchants.itertuples(index=False): mws.append(list(r))
fws=wb.create_sheet('Fee_Lookup'); fws.append(['Fee Tier','UPI','Wallet','Card','Netbanking']); fws.append(['MDR %',0.002,0.005,0.012,0.015]); fws['A4']='Assumption'; fws['A5']='Illustrative fee percentages only; not Paytm actual pricing.'

# daily merchant summary for classification audit
daily=ledger.copy(); daily['day']=pd.to_datetime(daily.transaction_time).dt.date
daily_sum=daily.groupby(['merchant_id','day']).agg(daily_total_inr=('amount_inr','sum'),txn_count=('transaction_id','count')).reset_index()
dws=wb.create_sheet('Daily_Merchant_Summary'); dws.append(list(daily_sum.columns))
for r in daily_sum.itertuples(index=False): dws.append(list(r))

# pivot-style summary (calculated from source; refreshable through Python)
pws=wb.create_sheet('Pivot_Transactions'); pivot=pd.pivot_table(ledger,index='merchant_id',columns='status',values='amount_inr',aggfunc=['sum','count'],fill_value=0)
pivot.columns=['_'.join([str(x) for x in c]) for c in pivot.columns]; pivot=pivot.reset_index(); pws.append(list(pivot.columns))
for r in pivot.itertuples(index=False): pws.append(list(r))
pws['A1']='merchant_id'; pws['A2']='This is the required pivot summary: total amount and transaction count by merchant_id/status.'
# restore header row after note
pws.delete_rows(2,1)

uws=wb.create_sheet('Count_vs_Unique_Days'); comp=ledger.assign(day=pd.to_datetime(ledger.transaction_time).dt.date).groupby('merchant_id').agg(transaction_count=('transaction_id','count'),unique_days_transacted=('day','nunique')).sort_values('transaction_count',ascending=False).head(5).reset_index(); uws.append(list(comp.columns))
for r in comp.itertuples(index=False): uws.append(list(r))

nws=wb.create_sheet('Workbook_Notes'); notes=[
('VLOOKUP','Fixed absolute range Merchants!$A$2:$D$41 with IFERROR; pulls merchant_name, category, region.'),
('HLOOKUP','Fee_Lookup horizontal table uses illustrative MDR-style rates: UPI 0.20%, Wallet 0.50%, Card 1.20%, Netbanking 1.50%.'),
('Classification','High-Value Merchant Day = merchant daily transaction total > INR 5,000 AND merchant region is not East. Uses nested IF/AND with SUMIFS.'),
('Pivot','Pivot_Transactions summarizes amount and count by merchant_id and status.'),
('Count vs unique','Count_vs_Unique_Days compares total transaction count with unique calendar days for the top 5 merchants by transaction count.'),
]
nws.append(['Item','Documented design decision'])
for r in notes:nws.append(r)

for sh in wb.worksheets:
    sh.freeze_panes='A2'; sh.auto_filter.ref=sh.dimensions
    for cell in sh[1]: cell.font=Font(bold=True); cell.fill=PatternFill('solid',fgColor='D9EAF7'); cell.alignment=Alignment(horizontal='center')
    for col in range(1, sh.max_column+1): sh.column_dimensions[get_column_letter(col)].width=min(max(12,max(len(str(sh.cell(r,col).value or '')) for r in range(1,min(sh.max_row,50)+1))+2),32)
# Visual audit cue: flagged classification cells are highlighted.
for row in range(2, len(ledger)+2):
    ws[f'M{row}'].fill = PatternFill('solid', fgColor='FFF2CC')
# Enable automatic recalculation when opened in Excel/Sheets-compatible applications.
wb.calculation.fullCalcOnLoad = True
wb.calculation.forceFullCalc = True
wb.save('merchant_workbook.xlsx')
print('merchant_workbook.xlsx created')
