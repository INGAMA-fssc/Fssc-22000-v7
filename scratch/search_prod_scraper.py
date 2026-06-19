import sys
sys.stdout.reconfigure(encoding='utf-8')
with open(r'c:\ANTIGRAVITY\INGAMA\Produccion\scrape_produccion.py', 'r', encoding='utf-8') as f:
    code = f.read()

lines = code.splitlines()
for i, line in enumerate(lines):
    if 'RC.PD' in line:
        if len(line) < 300:
            print(f"Line {i+1}: {line.strip()}")
