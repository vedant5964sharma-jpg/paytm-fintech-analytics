"""Run the full capstone from the repository root."""
import subprocess, sys
steps = [
    ['payments_fraud_analytics', 'generate_data.py'],
    ['payments_fraud_analytics', 'reconcile.py'],
    ['payments_fraud_analytics', 'sql_analysis.py'],
    ['payments_fraud_analytics', 'dashboard.py'],
    ['payments_fraud_analytics', 'build_workbook.py'],
    ['credit_risk_lending_ml', 'generate_data.py'],
    ['credit_risk_lending_ml', 'modeling.py'],
    ['ai_advisory_blockchain', 'advisory_agent.py'],
    ['ai_advisory_blockchain', 'extract_disclosure.py'],
    ['ai_advisory_blockchain', 'debate.py'],
    ['ai_advisory_blockchain', 'dcf_calculator.py'],
]
for cwd, script in steps:
    print(f'\n>>> {cwd}/{script}')
    subprocess.run([sys.executable, script], cwd=cwd, check=True)

# The workbook is first generated with formulas via openpyxl. If LibreOffice is available,
# add a native DataPilot/Excel-compatible pivot table without changing the required formulas.
pivot_script = 'payments_fraud_analytics/add_pivot.py'
try:
    subprocess.run(['soffice', '--headless', '--version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    listener = subprocess.Popen(['soffice', '--headless', '--accept=socket,host=localhost,port=2002;urp;StarOffice.ServiceManager', '--norestore', '--nodefault'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    import time; time.sleep(2)
    try:
        subprocess.run(['/usr/bin/python3', pivot_script], check=True)
    finally:
        listener.terminate()
except (FileNotFoundError, subprocess.CalledProcessError):
    print('LibreOffice not available; retaining the formula-based workbook summary.')

print('\nALL PARTS COMPLETED')
