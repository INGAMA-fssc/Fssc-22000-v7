import sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(Path(__file__).parent.parent))
from sheets_config import RC_CC_SHEETS
from PPRo.scrape_quality import get_tabs, get_table

def inspect():
    for code in ['RC.CC.02', 'RC.CC.04']:
        sheet_id = RC_CC_SHEETS[code]
        tabs = get_tabs(sheet_id)
        print(f"\n=== {code} - Total tabs: {len(tabs)} ===")
        for i in range(70, len(tabs)):
            rows = get_table(sheet_id, tabs[i]['gid'])
            if len(rows) < 4:
                print(f"PLL {i+1} ({tabs[i]['name']}): Empty or too small rows")
                continue
            
            lote = None
            fecha = None
            for row in rows[:5]:
                for idx, cell in enumerate(row):
                    cell_s = str(cell).strip().upper()
                    if 'LOTE' in cell_s:
                        for next_cell in row[idx+1:]:
                            if next_cell.strip():
                                lote = next_cell.strip()
                                break
                    if 'FECHA' in cell_s:
                        for next_cell in row[idx+1:]:
                            if next_cell.strip():
                                fecha = next_cell.strip()
                                break
                                
            print(f"PLL {i+1} ({tabs[i]['name']}): Date={fecha}, Lote_Prov={lote}")

if __name__ == '__main__':
    inspect()
