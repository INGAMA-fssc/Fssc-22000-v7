import sys
sys.path.append('backend/src/integrations')
from extractor_registros_calidad_rc_cc import parse_rc_cc_10, get_tabs, get_table, SHEETS

sheet_id = SHEETS['RC.CC.10']
tabs = get_tabs(sheet_id)
if tabs:
    rows = get_table(sheet_id, tabs[0]['gid'])
    print(f"Testing on tab: {tabs[0]['name']}")
    for i, row in enumerate(rows[:5]):
        if len(row) > 0 and isinstance(row[0], str):
            print(f"Row {i} [0] upper: {str(row[0]).upper()}")
            print(f"Matches? {'LOTE DE EXPORTACI' in str(row[0]).upper()}")
    
    result = parse_rc_cc_10(rows)
    print(f"Result: {result}")
