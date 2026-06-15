import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS
from PPRo.scrape_quality import get_tabs, get_table

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Canonical lot prefixes
LOT_PREFIXES = ['RG 05-CV', 'BSI 04-26', 'BSI 05-26', 'AA 03-26', 'FV 02-CV', 'RG 05', 'BSI 04', 'BSI 05', 'AA 03', 'FV 02']

def inspect_higher_plls():
    for code in ['RC.CC.02', 'RC.CC.04']:
        sheet_id = RC_CC_SHEETS[code]
        tabs = get_tabs(sheet_id)
        print(f"\n=== Inspecting tabs >= 83 in {code} ===")
        for idx in range(82, len(tabs)):
            tab = tabs[idx]
            rows = get_table(sheet_id, tab['gid'])
            
            # Search all cells in first 15 rows for any match of our prefixes
            found_info = None
            for r_idx, r in enumerate(rows[:15]):
                row_str = " ".join(str(c) for c in r).upper()
                for pref in LOT_PREFIXES:
                    if pref in row_str:
                        found_info = f"Row {r_idx}: {r}"
                        break
                if found_info:
                    break
            
            # Print search result
            print(f"  Tab {idx+1} ({tab['name']}): Match={found_info if found_info else 'NONE'}")

if __name__ == '__main__':
    inspect_higher_plls()
