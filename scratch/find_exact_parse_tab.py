import sys
sys.stdout.reconfigure(encoding='utf-8')
with open(r'c:\ANTIGRAVITY\INGAMA\Produccion\scrape_produccion.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
for j in range(649, min(len(lines), 730)):
    print(f"Line {j+1}: {repr(lines[j])}")
