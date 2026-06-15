with open(r'c:\ANTIGRAVITY\INGAMA\Produccion\scrape_produccion.py', 'r', encoding='utf-8') as f:
    code = f.read()

lines = code.splitlines()
for i, line in enumerate(lines):
    if 'print(' in line:
        if 'def ' not in line:
            print(f"Line {i+1}: {line}")
