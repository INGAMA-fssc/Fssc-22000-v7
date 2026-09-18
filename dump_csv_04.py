import sys
sys.path.append('backend/src/integrations')
from extractor_registros_calidad_rc_cc import SHEETS, get_tabs, get_table, get_csv_head

sheet_id = SHEETS['RC.CC.04']
for tab in get_tabs(sheet_id):
    if '20' in tab['name'] or '21' in tab['name'] or 'DA 02' in tab['name']:
        print(f"Testing tab {tab['name']}")
        from extractor_registros_calidad_rc_cc import parse_rc_cc_04
        rows = get_table(sheet_id, tab['gid'])
        rows.append(['__sheet_id__', sheet_id])
        rows.append(['__gid__', tab['gid']])
        rows.append(['__tab_name__', tab['name']])
        print(parse_rc_cc_04(rows))
        break
