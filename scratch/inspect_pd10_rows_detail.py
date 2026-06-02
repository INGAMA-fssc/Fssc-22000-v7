import sqlite3
import json

def main():
    conn = sqlite3.connect('ingama.db')
    cursor = conn.cursor()
    cursor.execute("SELECT json_payload FROM dashboard_data WHERE module_name='produccion';")
    row = cursor.fetchone()
    if row:
        payload = json.loads(row[0])
        if 'RC.PD.10' in payload:
            pd10 = payload['RC.PD.10']
            if 'byTab' in pd10 and 'RG 01-CV' in pd10['byTab']:
                tab_data = pd10['byTab']['RG 01-CV']
                with open('scratch/pd10_rg01.json', 'w', encoding='utf-8') as f_out:
                    json.dump(tab_data, f_out, ensure_ascii=False, indent=2)
                print("Successfully wrote scratch/pd10_rg01.json!")
    conn.close()

if __name__ == '__main__':
    main()
