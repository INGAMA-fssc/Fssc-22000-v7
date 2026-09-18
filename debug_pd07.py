import sys
import os
sys.path.insert(0, os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))
from configuracion_ids_google_sheets import RC_PD_SHEETS
from extractor_registros_produccion_rc_pd import get_tabs, get_table

# RG 01-CV
sheet_id = RC_PD_SHEETS['RG 01-CV']
tabs = get_tabs(sheet_id)
pd07_gid = next(t['gid'] for t in tabs if 'RC.PD.07' in t['name'])

rows = get_table(sheet_id, pd07_gid)

for i, r in enumerate(rows):
    if 'FECHA SANCOCHADO' in str(r).upper() or 'PLLA' in str(r).upper() or len(r) > 10:
        print(f"Row {i}:")
        for j, c in enumerate(r):
            if str(c).strip():
                print(f"  Col {j}: {c}")
        if i > 15:
            break
