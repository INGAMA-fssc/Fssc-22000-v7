import sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
    html = f.read()

lines = html.splitlines()
for i, line in enumerate(lines):
    if 'function renderProdTabTrazabilidad' in line:
        print(f"Found function at line {i+1}:")
        for j in range(max(0, i-2), min(len(lines), i+80)):
            print(f"{j+1}: {lines[j]}")
        break
