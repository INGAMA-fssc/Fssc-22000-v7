with open(r'c:\ANTIGRAVITY\INGAMA\PPRo\scrape_quality.py', 'r', encoding='utf-8') as f:
    code = f.read()

lines = code.splitlines()
found = False
for i, line in enumerate(lines):
    if '2.1' in line or '2_1' in line:
        found = True
        print(f"Line {i+1}: {line.strip()}")
if not found:
    print("No references to 2.1 in scrape_quality.py.")
