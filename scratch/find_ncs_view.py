import sys
sys.stdout.reconfigure(encoding='utf-8')
with open(r'c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
    html = f.read()

lines = html.splitlines()
found = False
for i, line in enumerate(lines):
    if 'id="view-ncs"' in line or 'renderncs' in line.lower() or 'function renderncs' in line.lower():
        found = True
        start = max(0, i - 2)
        end = min(len(lines), i + 45)
        print("=== view-ncs definition ===")
        for j in range(start, end):
            print(f"{j+1}: {lines[j]}")
        break
if not found:
    print("Could not find view-ncs rendering.")
