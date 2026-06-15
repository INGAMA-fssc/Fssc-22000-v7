import sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS
from PPRo.scrape_quality import get_tabs, get_table

def inspect_details(code):
    sheet_id = RC_CC_SHEETS[code]
    tabs = get_tabs(sheet_id)
    print(f"\n==================== {code} (Total tabs: {len(tabs)}) ====================")
    for idx, tab in enumerate(tabs):
        # Only print tabs from 65 onwards to keep output concise
        if idx < 64:
            continue
        rows = get_table(sheet_id, tab['gid'])
        if len(rows) < 4:
            print(f"Tab {idx+1} ({tab['name']}): Empty or too few rows")
            continue
            
        # Scan first 10 rows for date and lot
        lote = None
        fecha = None
        for row in rows[:10]:
            for col_idx, cell in enumerate(row):
                cell_s = str(cell).strip().upper()
                if 'LOTE' in cell_s:
                    # Look at next cells in the same row
                    for next_cell in row[col_idx+1:]:
                        if next_cell.strip():
                            lote = next_cell.strip()
                            break
                if 'FECHA' in cell_s:
                    for next_cell in row[col_idx+1:]:
                        if next_cell.strip():
                            fecha = next_cell.strip()
                            break
        print(f"Tab {idx+1} ({tab['name']}): Date={fecha}, Lot={lote}")

if __name__ == '__main__':
    inspect_details('RC.CC.02')
    inspect_details('RC.CC.04')
