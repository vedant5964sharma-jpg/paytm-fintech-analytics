import uno, time, os
from com.sun.star.table import CellRangeAddress, CellAddress
from com.sun.star.beans import PropertyValue
DataPilotFieldOrientation=type("E",(),{"ROW":uno.Enum("com.sun.star.sheet.DataPilotFieldOrientation","ROW"),"COLUMN":uno.Enum("com.sun.star.sheet.DataPilotFieldOrientation","COLUMN"),"DATA":uno.Enum("com.sun.star.sheet.DataPilotFieldOrientation","DATA")})
GeneralFunction=type("E",(),{"SUM":uno.Enum("com.sun.star.sheet.GeneralFunction","SUM"),"COUNT":uno.Enum("com.sun.star.sheet.GeneralFunction","COUNT")})

path='/mnt/data/paytm_fintech_capstone/payments_fraud_analytics/merchant_workbook.xlsx'
local_ctx=uno.getComponentContext(); resolver=local_ctx.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', local_ctx)
ctx=resolver.resolve('uno:socket,host=localhost,port=2002;urp;StarOffice.ComponentContext')
smgr=ctx.ServiceManager
desktop=smgr.createInstanceWithContext('com.sun.star.frame.Desktop',ctx)

def prop(n,v):
 p=PropertyValue(); p.Name=n; p.Value=v; return p
url=uno.systemPathToFileUrl(path)
doc=desktop.loadComponentFromURL(url,'_blank',0,(prop('Hidden',True),))
sheets=doc.getSheets(); src=sheets.getByName('Transactions_View')
# add pivot sheet
if sheets.hasByName('Actual_Pivot_Table'): sheets.removeByName('Actual_Pivot_Table')
sheets.insertNewByName('Actual_Pivot_Table',sheets.getCount())
dest=sheets.getByName('Actual_Pivot_Table')
# source range A1:M548
source=CellRangeAddress(); source.Sheet=sheets.getElementNames().index('Transactions_View'); source.StartColumn=0; source.StartRow=0; source.EndColumn=12; source.EndRow=547
# create datapilot
pivots=dest.getDataPilotTables(); desc=pivots.createDataPilotDescriptor(); desc.setSourceRange(source)
fields=desc.getDataPilotFields()
# helper
fields.getByName('merchant_id').Orientation=DataPilotFieldOrientation.ROW
fields.getByName('status').Orientation=DataPilotFieldOrientation.COLUMN
f=fields.getByName('amount_inr'); f.Orientation=DataPilotFieldOrientation.DATA; f.Function=GeneralFunction.SUM
# Need count of transaction_id as second data field
f2=fields.getByName('transaction_id'); f2.Orientation=DataPilotFieldOrientation.DATA; f2.Function=GeneralFunction.COUNT
# destination B2 equivalent A1
out=CellAddress(); out.Sheet=sheets.getElementNames().index('Actual_Pivot_Table'); out.Column=0; out.Row=0
pivots.insertNewByName('PaymentsPivot',out,desc)
doc.store(); doc.close(True)
print('pivot added')
