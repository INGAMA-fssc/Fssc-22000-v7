with open(r'c:\ANTIGRAVITY\INGAMA\PPRo\scrape_quality.py', 'r', encoding='utf-8') as f:
    code = f.read()

lines = code.splitlines()
for i, line in enumerate(lines):
    if 'input(' in line or 'getpass(' in line:
        print(f"Line {i+1}: {line}")
