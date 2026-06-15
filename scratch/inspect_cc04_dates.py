import sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS
from PPRo.scrape_quality import get_tabs, get_table, find_latest_date_in_rows

def inspect_cc04_dates():
    sheet_id = RC_CC_SHEETS['RC.CC.04']
    tabs = get_tabs(sheet_id)
    print(f"=== RC.CC.04 Dates Inspection ===")
    for idx, tab in enumerate(tabs):
        if idx < 60:
            continue
        rows = get_table(sheet_id, tab['gid'])
        latest = find_latest_date_in_rows(rows)
        # Search also for any lot code inside row 1 cell 13 or similar
        label_lote = ""
        if len(rows) > 1 and len(rows[1]) > 13:
            label_lote = rows[1][13].strip()
        print(f"Tab {idx+1} ({tab['name']}): Date={latest['display'] if latest else 'None'}, Label_Lote={label_lote}")

if __name__ == '__main__':
    inspect_cc04_dates()
