import sqlite3
import json
import os

def main():
    db_path = "ingama.db"
    if not os.path.exists(db_path):
        print(f"Error: {db_path} does not exist.")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT module_name, length(json_payload), last_updated FROM dashboard_data")
    rows = cursor.fetchall()
    print("Database records in 'dashboard_data':")
    for row in rows:
        print(f"Module: {row[0]}, Size: {row[1]} bytes, Last Updated: {row[2]}")
        
        # If calidad, let's inspect the keys inside it
        if row[0] == "calidad":
            cursor.execute("SELECT json_payload FROM dashboard_data WHERE module_name = 'calidad'")
            payload = json.loads(cursor.fetchone()[0])
            print("Calidad payload keys:", list(payload.keys()))
            if "aggregates" in payload:
                aggs = payload["aggregates"]
                print(f"Number of lots in calidad aggregates: {len(aggs)}")
                print("First few lots:", list(aggs.keys())[:5])
                # Check for DA 03-CV
                if "DA 03-CV" in aggs:
                    print("DA 03-CV is present in quality aggregates! Records inside:")
                    print(list(aggs["DA 03-CV"].keys()))
                else:
                    print("DA 03-CV IS NOT PRESENT in quality aggregates!")
                
                # Check if RC.CC.2.1 and RC.CC.10 are present in any lot
                present_codes = set()
                for lot, data in aggs.items():
                    for code in data.keys():
                        present_codes.add(code)
                print("Codes found in quality aggregates:", sorted(list(present_codes)))
            if "meta" in payload:
                print("Calidad meta keys:", list(payload["meta"].keys()))
                print(f"Number of lots in audit: {len(payload['meta']['lotAudit'])}")
                
    conn.close()

if __name__ == "__main__":
    main()
