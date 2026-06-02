from pathlib import Path

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html")
lines = html_path.read_text(encoding="utf-8").splitlines()

start_line = None
end_line = None
for idx, line in enumerate(lines):
    if "chartProdMermasWaterfall = new Chart" in line:
        # Go up a few lines to find the destroyChart
        for u in range(idx, idx - 20, -1):
            if "destroyChart('chartProdMermasWaterfall')" in lines[u] or "chartProdMermasWaterfall" in lines[u]:
                start_line = u + 1
                break
        break

if start_line is not None:
    print(f"JS starts at line {start_line}")
    bracket_count = 0
    for idx in range(start_line - 1, len(lines)):
        line = lines[idx]
        bracket_count += line.count("{") - line.count("}")
        if bracket_count == 0 and "});" in line:
            end_line = idx + 1
            print(f"JS ends at line {end_line}")
            break

# Print the block
for i in range(start_line - 1, end_line + 2):
    if i < len(lines):
        print(f"{i+1}: {lines[i]}")
