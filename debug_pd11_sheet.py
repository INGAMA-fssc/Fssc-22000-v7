import json
import os

cache_file = "backend/src/core/memoria_calculos/cache_raw_rc_pd.json"

if os.path.exists(cache_file):
    with open(cache_file, "r", encoding="utf-8") as f:
        cache = json.load(f)
        
    for tab_name, rows in cache.get("RC.PD.11", {}).items():
        if tab_name == "RG 01-CV":
            print(f"--- TAB: {tab_name} ---")
            for i, r in enumerate(rows):
                # Print row index and columns A, B, C, D, E, F, G, H, I, J
                col_g = r[6] if len(r) > 6 else None
                col_j = r[9] if len(r) > 9 else None
                plla = r[2] if len(r) > 2 else None
                if plla:
                    print(f"Row {i}: PLLA={plla}, Col_G={col_g}, Col_J={col_j}")
