import sys
import os
sys.path.append(os.path.join(os.getcwd(), 'backend', 'src', 'integrations'))

from extractor_registros_produccion_rc_pd import get_tabs, get_table, PRODUCTION_SHEETS

tabs = get_tabs(PRODUCTION_SHEETS['RC.PD.11'])
for t in tabs:
    if t['name'] == 'RG 02-CV':
        rows = get_table(PRODUCTION_SHEETS['RC.PD.11'], t['gid'])
        print(f"Total rows fetched for RG 02-CV: {len(rows)}")
        for i, row in enumerate(rows):
            if 5 <= i <= 25:
                print(f"Row {i}: {row[:16]}")
