import sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS
from PPRo.scrape_quality import get_tabs, get_table, group_name, _lot_from_rows

def test():
    sheet_id = RC_CC_SHEETS['RC.CC.02']
    tabs = get_tabs(sheet_id)
    # PLL 96 is index 95 (1-based index 96)
    tab = tabs[95]
    print(f"Tab Name: {tab['name']}, GID: {tab['gid']}")
    rows = get_table(sheet_id, tab['gid'])
    print(f"First 5 rows:")
    for i, r in enumerate(rows[:5]):
        print(f"Row {i}: {r}")
        
    lot_from_rows = _lot_from_rows(rows)
    print(f"_lot_from_rows output: {lot_from_rows}")
    
    g_name = group_name('RC.CC.02', tab['name'], 96, rows=rows)
    print(f"group_name output: {g_name}")

if __name__ == '__main__':
    test()
