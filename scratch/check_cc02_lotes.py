import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS
from PPRo.scrape_quality import get_tabs, get_table

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def check_lotes():
    for code in ['RC.CC.02', 'RC.CC.04']:
        sheet_id = RC_CC_SHEETS[code]
        tabs = get_tabs(sheet_id)
        print(f"\n=== Mapped lot names in {code} ===")
        # check tabs 74, 75, 76, 77 (which correspond to index 74, 75, 76, 77)
        for idx in [73, 74, 75, 76]:
            if idx < len(tabs):
                tab = tabs[idx]
                rows = get_table(sheet_id, tab['gid'])
                # Look at first 10 rows for any lot name
                lot_info = None
                for row in rows[:10]:
                    row_s = " ".join(str(c) for c in row)
                    if 'LOTE' in row_s.upper() or 'RG' in row_s.upper() or 'BSI' in row_s.upper() or 'AA' in row_s.upper() or 'DA' in row_s.upper() or 'FV' in row_s.upper() or 'RE' in row_s.upper():
                        lot_info = row
                        break
                print(f"  Tab {idx+1} ({tab['name']}): Found Lot cell: {lot_info}")

if __name__ == '__main__':
    check_lotes()
