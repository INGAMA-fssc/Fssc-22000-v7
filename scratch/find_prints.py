with open(r'c:\ANTIGRAVITY\INGAMA\PPRo\scrape_quality.py', 'r', encoding='utf-8') as f:
    code = f.read()

lines = code.splitlines()
for i, line in enumerate(lines):
    if 'print(' in line:
        # print if it contains a string literal or is relevant
        if 'def ' not in line:
            print(f"Line {i+1}: {line}")
