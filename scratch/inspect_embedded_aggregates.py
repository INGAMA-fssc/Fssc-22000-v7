import re
import json
import sys

html_path = "C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

# Let's extract window.AGGREGATES_BY_TAB_GENERATED = { ... }
# It starts at: window.AGGREGATES_BY_TAB_GENERATED = {
# and ends with: }; or similar. Let's find it.
m = re.search(r"window\.AGGREGATES_BY_TAB_GENERATED\s*=\s*(\{.*?\});", content, re.DOTALL)
if m:
    json_str = m.group(1)
    try:
        data = json.loads(json_str)
        print("Successfully parsed embedded AGGREGATES_BY_TAB_GENERATED!")
        print("Keys:", list(data.keys()))
        for lot_name, lot_data in data.items():
            print(f"  {lot_name}: {list(lot_data.keys())}")
            # check what registers have samples
            for reg, rdata in lot_data.items():
                if isinstance(rdata, dict):
                    muestras = rdata.get("muestras", 0)
                    print(f"    {reg}: muestras={muestras}")
    except Exception as e:
        print("Failed to parse JSON directly:", e)
        # print first 500 chars of match
        print(m.group(1)[:500])
else:
    print("window.AGGREGATES_BY_TAB_GENERATED match not found")
