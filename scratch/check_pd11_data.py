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
        if 'RC.PD.11' in payload:
            pd11 = payload['RC.PD.11']
            print("RC.PD.11 keys:", list(pd11.keys()))
            if 'byTab' in pd11:
                tabs = list(pd11['byTab'].keys())
                print(f"Tabs in RC.PD.11 ({len(tabs)}):", tabs)
                for t in tabs[:5]:
                    tab_data = pd11['byTab'][t]
                    print(f"  Tab '{t}' metrics:", tab_data.get('metrics', {}))
    conn.close()

if __name__ == '__main__':
    main()
