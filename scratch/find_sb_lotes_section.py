import sys
sys.stdout.reconfigure(encoding='utf-8')
with open(r'c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
    html = f.read()

lines = html.splitlines()
found_lotes = False
for i, line in enumerate(lines):
    if 'sbLotesSection' in line or 'sbPPRSection' in line:
        if 'id=' in line:
            found_lotes = True
            start = max(0, i - 2)
            end = min(len(lines), i + 25)
            print(f"=== Definition of {line.strip()[:40]} ===")
            for j in range(start, end):
                print(f"{j+1}: {lines[j]}")
if not found_lotes:
    print("Could not find definitions.")
