import sys
sys.stdout.reconfigure(encoding='utf-8')
with open(r'c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
    html = f.read()
lines = html.splitlines()
found = False
for i, line in enumerate(lines):
    if 'DASHBOARD_META_GENERATED' in line:
        found = True
        print(f'Line {i+1}: {line}')
if not found:
    print("DASHBOARD_META_GENERATED not found anywhere in HTML.")
