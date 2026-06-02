from pathlib import Path

html_path = Path(r"c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html")
lines = html_path.read_text(encoding="utf-8").splitlines()

# Let's inspect the quality view block starting at 1398
in_calidad = False
canvas_found = []
for idx, line in enumerate(lines):
    if 'id="view-calidad"' in line:
        in_calidad = True
        print(f"Quality view starts at line {idx+1}")
        continue
    if in_calidad:
        if 'id="view-produccion"' in line: # Quality view ends where Production starts
            print(f"Quality view ends at line {idx+1}")
            break
        if "<canvas" in line:
            canvas_found.append((idx + 1, line.strip()))

for line_num, tag in canvas_found:
    print(f"Line {line_num}: {tag}")
