import sqlite3
import json
import sys

def main():
    sys.stdout.reconfigure(encoding='utf-8')
    conn = sqlite3.connect('ingama.db')
    cursor = conn.cursor()
    cursor.execute("SELECT json_payload FROM dashboard_data WHERE module_name='produccion';")
    row = cursor.fetchone()
    if row:
        payload = json.loads(row[0])
        # Look for Lotes or TAB_REFERENCE
        # Let's inspect the sheets and see where the tab names and lot weights are
        print("Keys in produccion payload:", list(payload.keys()))
        # Let's check RC.PD.02 or Anexo_26_Libro_Balance_Flujo_Cantidades
        for sheet_code in ['RC.PD.02', 'Anexo_26_Libro_Balance_Flujo_Cantidades']:
            if sheet_code in payload:
                sheet = payload[sheet_code]
                print(f"\nSheet {sheet_code} keys:", list(sheet.keys()))
                if 'byTab' in sheet:
                    tabs = list(sheet['byTab'].keys())
                    print(f"Tabs in {sheet_code} ({len(tabs)}):", tabs[:10])
                    for t in tabs[:5]:
                        tab_data = sheet['byTab'][t]
                        print(f"  Tab '{t}' keys:", list(tab_data.keys())[:5])
                        if 'metrics' in tab_data:
                            print(f"    Metrics keys:", list(tab_data['metrics'].keys())[:10])
    conn.close()

if __name__ == '__main__':
    main()
