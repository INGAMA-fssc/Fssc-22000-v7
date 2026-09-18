import sys
import os
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))

from extractor_registros_produccion_rc_pd import SHEETS, get_tabs, get_table

tabs_11 = get_tabs(SHEETS['RC.PD.11'])
for i, tab in enumerate(tabs_11):
    if tab['name'] == 'RG 01-CV':
        print(f"Tab {i+1}: {tab['name']}")
        rows = get_table(SHEETS['RC.PD.11'], tab['gid'])
        for r_idx, r in enumerate(rows):
            if r_idx < 10 or r_idx > 40: continue # Focus on main data rows
            col_b = r[1] if len(r) > 1 else ""
            col_c = r[2] if len(r) > 2 else ""
            col_g = r[6] if len(r) > 6 else ""
            col_j = r[9] if len(r) > 9 else ""
            print(f"Row {r_idx}: Fecha(B)={col_b}, PLLA(C)={col_c}, G={col_g}, J={col_j}")
