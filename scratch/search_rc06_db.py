import json
import sqlite3
import os

def check():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(root, "ingama.db")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT json_payload FROM dashboard_data WHERE module_name = 'calidad'")
    row = cursor.fetchone()
    if row:
        cal = json.loads(row[0])
        aggs = cal.get("aggregates", {})
        rc06_data = aggs.get("RG 01-CV", {}).get("RC.CC.06", {})
        print("RG 01-CV, RC.CC.06 controls keys:")
        print(list(rc06_data.get("controles", {}).keys()))
        print("Details:")
        print(rc06_data.get("controles", {}))
    conn.close()

if __name__ == "__main__":
    check()
