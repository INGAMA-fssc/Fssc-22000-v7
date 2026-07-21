import sqlite3
import json
import datetime
import os

def main():
    root = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(root, "ingama.db")
    print(f"[SQLITE_SYNC] Conectando a {db_path}...")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. Calidad (RC.CC)
    cal_aggs_path = os.path.join(root, "PPRo", "aggregates_by_tab_generated.json")
    cal_meta_path = os.path.join(root, "PPRo", "dashboard_meta_generated.json")
    
    if os.path.exists(cal_aggs_path) and os.path.exists(cal_meta_path):
        print("  - Cargando datos de Calidad...")
        with open(cal_aggs_path, "r", encoding="utf-8") as f:
            aggs = json.load(f)
        with open(cal_meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
        
        calidad_payload = {
            "aggregates": aggs,
            "meta": meta
        }
        
        json_str = json.dumps(calidad_payload, ensure_ascii=False)
        now = datetime.datetime.utcnow().isoformat()
        
        # Check if exists
        cursor.execute("SELECT id FROM dashboard_data WHERE module_name = 'calidad'")
        row = cursor.fetchone()
        if row:
            cursor.execute(
                "UPDATE dashboard_data SET json_payload = ?, last_updated = ? WHERE module_name = 'calidad'",
                (json_str, now)
            )
            print("  [OK] Registro 'calidad' actualizado en SQLite.")
        else:
            cursor.execute(
                "INSERT INTO dashboard_data (module_name, json_payload, last_updated) VALUES (?, ?, ?)",
                ("calidad", json_str, now)
            )
            print("  [OK] Registro 'calidad' insertado en SQLite.")
    else:
        print("  [WARN] No se encontraron los archivos JSON de Calidad.")
        
    # 2. Produccion (RC.PD)
    prod_path = os.path.join(root, "Produccion", "produccion_aggregates_generated.json")
    if os.path.exists(prod_path):
        print("  - Cargando datos de Producción...")
        with open(prod_path, "r", encoding="utf-8") as f:
            prod_payload = json.load(f)
            
        json_str = json.dumps(prod_payload, ensure_ascii=False)
        now = datetime.datetime.utcnow().isoformat()
        
        # Check if exists
        cursor.execute("SELECT id FROM dashboard_data WHERE module_name = 'produccion'")
        row = cursor.fetchone()
        if row:
            cursor.execute(
                "UPDATE dashboard_data SET json_payload = ?, last_updated = ? WHERE module_name = 'produccion'",
                (json_str, now)
            )
            print("  [OK] Registro 'produccion' actualizado en SQLite.")
        else:
            cursor.execute(
                "INSERT INTO dashboard_data (module_name, json_payload, last_updated) VALUES (?, ?, ?)",
                ("produccion", json_str, now)
            )
            print("  [OK] Registro 'produccion' insertado en SQLite.")
    else:
        print("  [WARN] No se encontró el archivo JSON de Producción.")
        
    # 3. PPR (Programas de Prerrequisitos)
    ppr_path = os.path.join(root, "PPRo", "ppr_aggregates_generated.json")
    if os.path.exists(ppr_path):
        print("  - Cargando datos de PPR...")
        with open(ppr_path, "r", encoding="utf-8") as f:
            ppr_payload = json.load(f)
            
        json_str = json.dumps(ppr_payload, ensure_ascii=False)
        now = datetime.datetime.utcnow().isoformat()
        
        cursor.execute("SELECT id FROM dashboard_data WHERE module_name = 'ppr'")
        row = cursor.fetchone()
        if row:
            cursor.execute(
                "UPDATE dashboard_data SET json_payload = ?, last_updated = ? WHERE module_name = 'ppr'",
                (json_str, now)
            )
            print("  [OK] Registro 'ppr' actualizado en SQLite.")
        else:
            cursor.execute(
                "INSERT INTO dashboard_data (module_name, json_payload, last_updated) VALUES (?, ?, ?)",
                ("ppr", json_str, now)
            )
            print("  [OK] Registro 'ppr' insertado en SQLite.")
    else:
        print("  [WARN] No se encontró el archivo JSON de PPR.")
        
    # 4. Residuos
    residuos_path = os.path.join(root, "PPRo", "residuos_aggregates_generated.json")
    if os.path.exists(residuos_path):
        print("  - Cargando datos de Residuos...")
        with open(residuos_path, "r", encoding="utf-8") as f:
            res_payload = json.load(f)
            
        json_str = json.dumps(res_payload, ensure_ascii=False)
        now = datetime.datetime.utcnow().isoformat()
        
        cursor.execute("SELECT id FROM dashboard_data WHERE module_name = 'residuos'")
        row = cursor.fetchone()
        if row:
            cursor.execute(
                "UPDATE dashboard_data SET json_payload = ?, last_updated = ? WHERE module_name = 'residuos'",
                (json_str, now)
            )
            print("  [OK] Registro 'residuos' actualizado en SQLite.")
        else:
            cursor.execute(
                "INSERT INTO dashboard_data (module_name, json_payload, last_updated) VALUES (?, ?, ?)",
                ("residuos", json_str, now)
            )
            print("  [OK] Registro 'residuos' insertado en SQLite.")
    else:
        print("  [WARN] No se encontró el archivo JSON de Residuos.")
        
    conn.commit()
    conn.close()
    print("[SQLITE_SYNC] Sincronización con SQLite finalizada con éxito.")

if __name__ == "__main__":
    main()
