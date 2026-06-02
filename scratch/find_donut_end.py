from pathlib import Path

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html")
lines = html_path.read_text(encoding="utf-8").splitlines()

start_idx = None
for idx, line in enumerate(lines):
    if "charts.chartProdMermasArea = new Chart" in line:
        start_idx = idx
        break

if start_idx is not None:
    print(f"Starts at line {start_idx+1}")
    bracket_count = 0
    end_idx = None
    for idx in range(start_idx, len(lines)):
        line = lines[idx]
        bracket_count += line.count("{") - line.count("}")
        if "charts." in line and idx > start_idx:
            # We hit another chart or function
            pass
        if bracket_count == 0 and "});" in line:
            end_idx = idx
            print(f"Ends at line {end_idx+1}: {line.strip()}")
            break
else:
    print("Not found")
