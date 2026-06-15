import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS
from PPRo.scrape_quality import get_tabs, get_table

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def inspect():
    sheet_id = RC_CC_SHEETS['RC.CC.09']
    tabs = get_tabs(sheet_id)
    
    # RG 01-CV (has data)
    tab_rg01 = [t for t in tabs if 'RG 01-CV' in t['name']][0]
    rows_rg01 = get_table(sheet_id, tab_rg01['gid'])
    print(f"=== RG 01-CV rows (len={len(rows_rg01)}) ===")
    for i, r in enumerate(rows_rg01[:15]):
        print(f"Row {i}: {repr(r)}")
        
    # RG 02-CV (empty in audit)
    tab_rg02 = [t for t in tabs if 'RG 02-CV' in t['name']][0]
    rows_rg02 = get_table(sheet_id, tab_rg02['gid'])
    print(f"\n=== RG 02-CV rows (len={len(rows_rg02)}) ===")
    for i, r in enumerate(rows_rg02[:15]):
        print(f"Row {i}: {repr(r)}")

if __name__ == '__main__':
    inspect()
