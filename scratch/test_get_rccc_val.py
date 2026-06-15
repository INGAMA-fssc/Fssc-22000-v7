import json
import sqlite3
import os
import re

def test():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    db_path = os.path.join(root, "ingama.db")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT json_payload FROM dashboard_data WHERE module_name = 'calidad'")
    row = cursor.fetchone()
    if not row:
        print("No quality data found in database.")
        return
    calidad_data = json.loads(row[0])
    conn.close()
    
    aggregates = calidad_data.get("aggregates", {})
    
    # Let's inspect getRCCCValForLot logic from HTML:
    # function getRCCCValForLot(lotName, code, metricName)
    # cleanTarget = lotName.replace(/\s+/g, "").toUpperCase().replace('-26', '')
    
    def same_tab(a, b):
        return a.replace(" ", "").upper().replace("-26", "") == b.replace(" ", "").upper().replace("-26", "")
        
    def get_rccc_val_for_lot(lot_name, code, metric_name):
        clean_target = lot_name.replace(" ", "").upper().replace("-26", "")
        # Find lotData
        lot_data = None
        for k in aggregates.keys():
            if k.replace(" ", "").upper().replace("-26", "") == clean_target:
                lot_data = aggregates[k]
                break
        if not lot_data:
            for k in aggregates.keys():
                clean_k = k.replace(" ", "").upper().replace("-26", "")
                if clean_k == clean_target or clean_k in clean_target or clean_target in clean_k:
                    lot_data = aggregates[k]
                    break
        if not lot_data:
            return None
            
        record_data = lot_data.get(code)
        if not record_data or "controles" not in record_data:
            return None
            
        # match metric
        metric_keys = list(record_data["controles"].keys())
        matched_key = None
        for mk in metric_keys:
            if mk.replace(" ", "").upper() == metric_name.replace(" ", "").upper():
                matched_key = mk
                break
        if not matched_key:
            return None
        ctrl = record_data["controles"][matched_key]
        return ctrl.get("valor") if ctrl else None

    # Let's test for RC.CC.01 and all lots
    print("TESTING get_rccc_val_for_lot FOR RC.CC.01:")
    lots = ["RG 01-CV", "RG 02-CV", "BSI 01", "DA 01-CV", "AA 01-26", "AA 02-26", "RG 03-CV", "RG 04-CV", "FV 01-CV", "DA 02-CV", "RE 01-CV", "FV 02-CV", "BSI 02-26", "BSI 03-26", "BSI 04-26", "BSI 05-26", "RG 05-CV"]
    for lot in lots:
        val1 = get_rccc_val_for_lot(lot, "RC.CC.01", "% Ombligo (Lona)")
        val2 = get_rccc_val_for_lot(lot, "RC.CC.01", "% Podrida (Lona)")
        print(f"  Lot: {lot} -> % Ombligo: {val1}, % Podrida: {val2}")

if __name__ == "__main__":
    test()
