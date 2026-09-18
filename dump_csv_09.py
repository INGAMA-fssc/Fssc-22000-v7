import sys
sys.path.append('backend/src/integrations')
from extractor_registros_calidad_rc_cc import SHEETS, get_tabs, get_table

sheet_id = SHEETS['RC.CC.09']
for tab in get_tabs(sheet_id):
    if 'DA 02' in tab['name']:
        print(f"Testing tab {tab['name']}")
        rows = get_table(sheet_id, tab['gid'])
        for r in rows[:15]:
            print(r)
        
        from extractor_registros_calidad_rc_cc import parse_rc_cc_09
        print("Parsing result:")
        print(parse_rc_cc_09(rows))
        break
