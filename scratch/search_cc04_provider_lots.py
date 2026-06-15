import sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS
from PPRo.scrape_quality import get_tabs, get_table

def search_cc04():
    sheet_id = RC_CC_SHEETS['RC.CC.04']
    tabs = get_tabs(sheet_id)
    print(f"=== RC.CC.04 - Searching lot indicators (Total tabs: {len(tabs)}) ===")
    for idx, tab in enumerate(tabs):
        rows = get_table(sheet_id, tab['gid'])
        found = []
        for r_idx, row in enumerate(rows[:20]):
            for cell in row:
                s = str(cell).strip().upper()
                if 'ORG.' in s or 'CONV.' in s:
                    found.append(f"Row {r_idx}: {s}")
        if found:
            print(f"Tab {idx+1} ({tab['name']}): {found}")
        else:
            print(f"Tab {idx+1} ({tab['name']}): NONE")

if __name__ == '__main__':
    search_cc04()
