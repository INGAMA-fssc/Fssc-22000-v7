import sys
sys.stdout.reconfigure(encoding='utf-8')
with open(r'c:\ANTIGRAVITY\INGAMA\Produccion\scrape_produccion.py', 'r', encoding='utf-8') as f:
    code = f.read()

lines = code.splitlines()
found = False
for i, line in enumerate(lines):
    if 'build_all' in line or 'parse_' in line or 'PRODUCTION_SHEETS' in line:
        if i > 600 and i < 700:
            found = True
            print(f"Line {i+1}: {line.strip()}")
if not found:
    print("Could not locate block in range 600-700.")
