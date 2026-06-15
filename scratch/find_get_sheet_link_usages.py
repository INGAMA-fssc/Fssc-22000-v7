import sys
sys.stdout.reconfigure(encoding='utf-8')
with open(r'c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
    html = f.read()

lines = html.splitlines()
for i, line in enumerate(lines):
    if 'getSheetLink' in line:
        if 'function getSheetLink' not in line:
            print(f"Line {i+1}: {line}")
