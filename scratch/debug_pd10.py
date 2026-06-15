with open("C:/ANTIGRAVITY/INGAMA/INGAMA_Dashboar Oficial.html", "r", encoding="utf-8") as f:
    lines = f.readlines()

print("Searching for CAJAS EXPORTADAS or 1600:")
for idx, line in enumerate(lines):
    if "CAJAS EXPORTADAS" in line.upper() or "kpiConversionExportadas" in line:
        print(f"Line {idx+1}: {line.strip()}")
    # Let's search for other cards in the HTML with similar styling
    if "cajas exportadas" in line.lower() and "kpi" in line.lower():
        print(f"Line {idx+1} (cajas exp KPI): {line.strip()}")
