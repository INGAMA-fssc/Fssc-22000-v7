import sys
sys.stdout.reconfigure(encoding='utf-8')

with open(r'c:\ANTIGRAVITY\INGAMA\Produccion\scrape_produccion.py', 'r', encoding='utf-8') as f:
    code = f.read()

lines = code.splitlines()
found_fns = []
for i, line in enumerate(lines):
    if line.startswith("def parse_rc_pd_"):
        found_fns.append((i+1, line))

print("Found parser functions in scrape_produccion.py:")
for line_num, name in found_fns:
    print(f"Line {line_num}: {name}")
