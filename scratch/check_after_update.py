import json

try:
    with open("C:/ANTIGRAVITY/INGAMA/Produccion/produccion_aggregates_generated.json", "r", encoding="utf-8") as f:
        data = json.load(f)
except Exception as e:
    print("Error loading JSON:", e)
    exit(1)

for code in ["RC.PD.05"]:
    pd = data.get(code, {})
    print(f"\n===== {code} =====")
    print("Status:", pd.get("status"))
    print("Error:", pd.get("error"))
    
    by_tab = pd.get("byTab", {})
    print("Number of tabs:", len(by_tab))
    
    populated_tabs = 0
    empty_tabs = 0
    for tab_name, tab_data in by_tab.items():
        metrics = tab_data.get("metrics", {})
        if metrics:
            populated_tabs += 1
        else:
            empty_tabs += 1
            
    print(f"Tabs with metrics: {populated_tabs}")
    print(f"Tabs with NO metrics: {empty_tabs}")
    
    if by_tab:
        first_tab = list(by_tab.keys())[0]
        print(f"Sample tab '{first_tab}' metrics:")
        for k, v in by_tab[first_tab].get("metrics", {}).items():
            print(f"  {k}: valor={v.get('valor')}, hist={v.get('hist')[:5]}")
