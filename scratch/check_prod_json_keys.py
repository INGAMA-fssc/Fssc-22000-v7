import json
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

path = r"c:\ANTIGRAVITY\INGAMA\Produccion\produccion_aggregates_generated.json"
if os.path.exists(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    print("Keys in produccion_aggregates_generated.json:")
    print(list(data.keys()))
    
    # Detail for one of them
    for k in ['RC.PD.03', 'RC.PD.04', 'RC.PD.05', 'RC.PD.06', 'RC.PD.07']:
        if k in data:
            print(f"\nDetail for {k}:")
            # print a bit of byTab
            by_tab = data[k].get("byTab", {})
            print(f"  Number of tabs: {len(by_tab)}")
            print(f"  First 3 tabs: {list(by_tab.keys())[:3]}")
        else:
            print(f"\n{k} is NOT in JSON file.")
else:
    print("JSON file does not exist.")
