import sys
sys.path.append('backend/src/integrations')
from extractor_registros_calidad_rc_cc import SHEETS, get_tabs, get_table, group_name

sheet_id = SHEETS['RC.CC.04']
for idx, tab in enumerate(get_tabs(sheet_id), start=1):
    rows = get_table(sheet_id, tab['gid'])
    bucket = group_name('RC.CC.04', tab['name'], idx, rows=rows)
    if bucket == 'DA 02-CV':
        print(f"Found DA 02-CV in tab {tab['name']}")
        for r in rows[:15]:
            print(r)
        break
