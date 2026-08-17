import sys
sys.path.append('backend/src/integrations')
from extractor_registros_calidad_rc_cc import get_tabs, get_table, SHEETS

sheet_id = SHEETS['RC.CC.10']
tabs = get_tabs(sheet_id)
if tabs:
    rows = get_table(sheet_id, tabs[0]['gid'])
    print(f"Tab: {tabs[0]['name']}")
    for i, row in enumerate(rows[:20]):
        print(f"{i}: {row}")
