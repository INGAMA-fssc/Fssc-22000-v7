import sqlite3
import json
import os

def analyze():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(root, "ingama.db")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT json_payload FROM dashboard_data WHERE module_name = 'calidad'")
    row = cursor.fetchone()
    if not row:
        print("No quality data found in database.")
        return
        
    payload = json.loads(row[0])
    aggregates = payload.get("aggregates", {})
    
    registers = set()
    for lot_name, lot_data in aggregates.items():
        for reg_name in lot_data.keys():
            if reg_name.startswith("RC.CC"):
                registers.add(reg_name)
                
    registers = sorted(list(registers))
    print("RESUMEN DE REGISTROS DE CALIDAD (INGAMA DATABASE):")
    for reg in registers:
        lots_with_data = []
        lots_with_zero_muestras = []
        for lot_name, lot_data in aggregates.items():
            if reg in lot_data:
                reg_data = lot_data[reg]
                if isinstance(reg_data, dict):
                    muestras = reg_data.get("muestras", 0)
                    if muestras > 0:
                        lots_with_data.append(f"{lot_name} ({muestras} muestras)")
                    else:
                        lots_with_zero_muestras.append(lot_name)
        print(f"\n{reg}:")
        print(f"  Lotes con muestras > 0: {len(lots_with_data)} -> {lots_with_data}")
        if lots_with_zero_muestras:
            print(f"  Lotes con muestras == 0: {len(lots_with_zero_muestras)} -> {lots_with_zero_muestras}")
        
    conn.close()

if __name__ == "__main__":
    analyze()
