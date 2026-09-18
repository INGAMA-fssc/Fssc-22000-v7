
import sys, os, codecs, re
sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))
from extractor_registros_calidad_rc_cc import SHEETS, get_tabs, get_table

tabs = get_tabs(SHEETS['RC.CC.04'])

# Scan PLLAs 29-40 (AA 01-26 and AA 02-26 range)
for idx in range(28, 46):
    tab = tabs[idx]
    tab_name = tab['name']
    rows = get_table(SHEETS['RC.CC.04'], tab['gid'])
    print(f"\n=== {tab_name} (tab {idx+1}) ===")
    # Print first 6 rows
    for r_idx, row in enumerate(rows[:6]):
        non_empty = [(c_idx, str(cell).strip()) for c_idx, cell in enumerate(row) if str(cell).strip()]
        if non_empty:
            print(f"  Row {r_idx+1}: {non_empty}")
