import sqlite3
import json
import os

def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(root, "ingama.db")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT module_name, length(json_payload), last_updated FROM dashboard_data")
    rows = cursor.fetchall()
    for name, length, updated in rows:
        print(f"Module: {name}, Payload Length: {length}, Last Updated: {updated}")
        
    # Let's pull the 'calidad' payload
    cursor.execute("SELECT json_payload FROM dashboard_data WHERE module_name = 'calidad'")
    calidad_row = cursor.fetchone()
    if calidad_row:
        calidad_data = json.loads(calidad_row[0])
        print("\n--- QUALITY DATA INFO ---")
        if "meta" in calidad_data:
            meta = calidad_data["meta"]
            print("Meta keys:", list(meta.keys()))
            if "lots" in meta:
                print(f"Total quality lots in meta['lots']: {len(meta['lots'])}")
                print("Lots listed:", meta["lots"])
        if "aggregates" in calidad_data:
            aggs = calidad_data["aggregates"]
            print("Aggregates keys (sheets):", list(aggs.keys()))
            for sheet_name, sheet_data in aggs.items():
                print(f"\nSheet: {sheet_name}")
                if "lots" in sheet_data:
                    print(f"  Lots in sheet: {list(sheet_data['lots'].keys())}")
                    # Let's see if there are actual rows
                    for lot_name, lot_metrics in sheet_data['lots'].items():
                        # check if there's any non-null metric
                        has_data = any(v is not None for v in lot_metrics.values())
                        print(f"    Lot: {lot_name} -> Has real data: {has_data} -> Metrics: {lot_metrics}")
                else:
                    print(f"  No 'lots' key in sheet data. Keys: {list(sheet_data.keys())}")
                    
    # Let's pull the 'produccion' payload
    cursor.execute("SELECT json_payload FROM dashboard_data WHERE module_name = 'produccion'")
    prod_row = cursor.fetchone()
    if prod_row:
        prod_data = json.loads(prod_row[0])
        print("\n--- PRODUCTION DATA INFO ---")
        print("Keys:", list(prod_data.keys()))
        for key, val in prod_data.items():
            if isinstance(val, dict):
                print(f"  Key: {key}")
                if "lots" in val:
                    print(f"    Lots in {key}: {list(val['lots'].keys())}")
                    for lot_name, lot_metrics in val['lots'].items():
                        has_data = any(v is not None for v in lot_metrics.values())
                        print(f"      Lot: {lot_name} -> Has real data: {has_data} -> Metrics: {lot_metrics}")
                else:
                    print(f"    Sub-keys: {list(val.keys())}")
            else:
                print(f"  Key: {key} (type: {type(val)})")
                
    conn.close()

if __name__ == "__main__":
    main()
