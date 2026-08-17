import sys
sys.path.append('backend/src/integrations')
from extractor_registros_calidad_rc_cc import parse_rc_cc_10, get_tabs, get_table, SHEETS

sheet_id = SHEETS['RC.CC.10']
tabs = get_tabs(sheet_id)
if tabs:
    # Just grab the first tab with data
    for tab in tabs:
        rows = get_table(sheet_id, tab['gid'])
        if len(rows) > 10:
            print(f"Testing on tab: {tab['name']}")
            for i, row in enumerate(rows[:20]):
                if len(row) > 0:
                    print(f"Row {i}: {row}")
            break
