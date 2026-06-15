import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS
from PPRo.scrape_quality import get_tabs, get_table

# Reconfigure stdout to support UTF-8 printing in Windows terminals
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def inspect_rows():
    # Inspect RC.CC.01 tab 1
    sheet_id = RC_CC_SHEETS['RC.CC.01']
    tabs = get_tabs(sheet_id)
    if tabs:
        print(f"RC.CC.01 tab name: {tabs[0]['name']}")
        rows = get_table(sheet_id, tabs[0]['gid'])
        print(f"Total rows: {len(rows)}")
        print("First 15 rows of RC.CC.01 (RG 01-CV):")
        for i, row in enumerate(rows[:15]):
            print(f"Row {i}: {repr(row)}")
            
    # Inspect RC.CC.02 tab 1
    sheet_id_cc02 = RC_CC_SHEETS['RC.CC.02']
    tabs_cc02 = get_tabs(sheet_id_cc02)
    if tabs_cc02:
        print(f"\nRC.CC.02 tab name: {tabs_cc02[0]['name']}")
        rows_cc02 = get_table(sheet_id_cc02, tabs_cc02[0]['gid'])
        print(f"Total rows: {len(rows_cc02)}")
        print("First 15 rows of RC.CC.02 (PLL 1):")
        for i, row in enumerate(rows_cc02[:15]):
            print(f"Row {i}: {repr(row)}")

if __name__ == '__main__':
    inspect_rows()
