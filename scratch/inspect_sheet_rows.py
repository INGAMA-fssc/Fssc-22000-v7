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
                print(f"Tabs in RC.PD.10: {tabs}")
                if len(tabs) > 0:
                    tab_data = pd10['byTab'][tabs[0]]
                    print("tab_data keys and types:")
                    for k, v in tab_data.items():
                        print(f"  {k}: {type(v)}")
                        if isinstance(v, (int, float, str)):
                            print(f"    value: {v}")
                        elif isinstance(v, dict):
                            print(f"    keys: {list(v.keys())[:10]}")
    conn.close()

if __name__ == '__main__':
    main()
