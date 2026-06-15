import sqlite3
import json

def check_db():
    conn = sqlite3.connect('ingama.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT json_payload FROM dashboard_data WHERE module_name = 'calidad'")
    row = cursor.fetchone()
    if not row:
        print("ERROR: No quality data found in database!")
        conn.close()
        return
        
    payload = json.loads(row[0])
    aggregates = payload.get('aggregates', {})
    
    print("=== QUALITY DATA RECORDED IN ingama.db ===")
    print(f"Total lots in quality aggregates: {len(aggregates)}")
    
    for lot_name in sorted(aggregates.keys()):
        data = aggregates[lot_name]
        registers_with_data = []
        for reg_code, reg_payload in data.items():
            # Check if there is any valid control value
            controles = reg_payload.get('controles', {})
            has_val = False
            for k, v in controles.items():
                if isinstance(v, dict) and v.get('valor') is not None:
                    has_val = True
                    break
                elif v is not None and not isinstance(v, dict):
                    has_val = True
                    break
            if has_val:
                registers_with_data.append(reg_code)
                
        print(f"Lot: {lot_name:<12} -> Has real data in: {sorted(registers_with_data)}")
        
    conn.close()

if __name__ == '__main__':
    check_db()
