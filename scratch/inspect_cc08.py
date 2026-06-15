import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS
from PPRo.scrape_quality import get_tabs, get_table

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def inspect():
    sheet_id = RC_CC_SHEETS['RC.CC.08']
    tabs = get_tabs(sheet_id)
    if tabs:
        print(f"=== RC.CC.08 Tab: {tabs[0]['name']} ===")
        rows = get_table(sheet_id, tabs[0]['gid'])
        print(f"Total rows: {len(rows)}")
        for i, r in enumerate(rows[:15]):
            print(f"Row {i}: {repr(r)}")

if __name__ == '__main__':
    inspect()
