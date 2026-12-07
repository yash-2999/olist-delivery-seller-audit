"""One-command build. Default requires official files; --demo is synthetic."""
from pathlib import Path
import argparse, subprocess, sys, importlib.util, os
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--demo',action='store_true');p.add_argument('--skip-excel',action='store_true');a=p.parse_args();mode='demo' if a.demo else 'real'
def run(script,*args): subprocess.run([sys.executable,str(ROOT/script),*args],cwd=ROOT,check=True)
# Notebook 01 runs the pipeline and performs validations. Notebook 02 consumes its outputs.
run('src/execute_notebooks.py','--mode',mode)
run('src/report.py','--mode',mode);run('src/powerbi_project.py','--mode',mode)
if not a.skip_excel:
    if importlib.util.find_spec('artifact_tool'):run('src/workbook.py','--mode',mode)
    elif os.name=='nt' and importlib.util.find_spec('win32com'):
        try: run('src/excel_windows.py','--mode',mode)
        except subprocess.CalledProcessError: print('Excel automation failed; see excel/README.md for manual method.')
    else:print('Excel builder unavailable; see excel/README.md. Existing demo workbook remains unchanged.')
print(f'Finished {mode} outputs. Power BI Desktop validation / PBIX save remains manual.')
