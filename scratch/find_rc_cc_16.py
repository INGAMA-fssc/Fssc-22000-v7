with open(r'c:\ANTIGRAVITY\INGAMA\PPRo\scrape_quality.py', 'r', encoding='utf-8') as f:
    code = f.read()

lines = code.splitlines()
found = False
for i, line in enumerate(lines):
    if 'RC.CC.16' in line:
        found = True
        print(f"Line {i+1}: {line.strip()}")
if not found:
    print("No references to RC.CC.16 in scrape_quality.py.")
