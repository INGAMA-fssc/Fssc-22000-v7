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
            print("RC.PD.10 keys:", list(pd10.keys()))
            if 'byTab' in pd10:
                tabs = list(pd10['byTab'].keys())
                print(f"Tabs in RC.PD.10 ({len(tabs)}):", tabs)
                for t in tabs[:5]:
                    tab_data = pd10['byTab'][t]
                    print(f"\nTab '{t}' metrics:")
                    metrics = tab_data.get('metrics', {})
                    for k, v in list(metrics.items()):
                        print(f"  Metric '{k}': type={type(v)}")
                        if isinstance(v, dict):
                            print(f"    value={v.get('valor')}, len_hist={len(v.get('hist', []))}")
    conn.close()

if __name__ == '__main__':
    main()
