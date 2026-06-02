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
        if 'RC.PD.10' in payload:
            pd10 = payload['RC.PD.10']
            if 'byTab' in pd10:
                tabs = list(pd10['byTab'].keys())
                for tab in ['RG 01-CV', 'RG 02-CV']:
                    if tab in pd10['byTab']:
                        print(f"\n=== METRICS FOR TAB '{tab}' ===")
                        metrics = pd10['byTab'][tab].get('metrics', {})
                        for k, v in sorted(metrics.items()):
                            if isinstance(v, dict):
                                print(f"  '{k}': value={v.get('valor')}, hist={v.get('hist', [])[:5]}")
    conn.close()

if __name__ == '__main__':
    main()
