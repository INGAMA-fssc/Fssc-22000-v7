import sys
sys.stdout.reconfigure(encoding='utf-8')
sys.path.append('backend/src/integrations')
from configuracion_ids_google_sheets import RC_PD_SHEETS
from extractor_registros_produccion_rc_pd import get_tabs, get_table
import json

def analyze(code):
    sheet_id = RC_PD_SHEETS.get(code)
    if not sheet_id:
        print(f"No sheet id for {code}")
        return
    
    tabs = get_tabs(sheet_id)
    if not tabs:
        print(f"No tabs for {code}")
        return
        
    print(f"\n=== {code} ===")
    print(f"Tabs: {len(tabs)}")
    
    # Just look at the first tab
    tab_info = tabs[0]
    if isinstance(tab_info, dict):
        tab_name, gid = tab_info.get('title', ''), tab_info.get('id', '')
    else:
        tab_name, gid = tab_info[0], tab_info[1]
    print(f"Fetching Tab 0: {tab_name} (gid={gid})")
    
    rows = get_table(sheet_id, gid)
    print(f"Rows: {len(rows)}")
    
    for i, row in enumerate(rows[:20]):
        # Pad row to a consistent length for printing
        row_padded = row + [""] * (40 - len(row))
        # Find any non-empty cells and print them with index
        cells = []
        for j, val in enumerate(row_padded):
            if val and str(val).strip():
                cells.append(f"[{j}]:{val}")
        if cells:
            print(f"Row {i}: {' | '.join(cells)}")

analyze("RC.PD.09")
