import sys
sys.stdout.reconfigure(encoding='utf-8')
with open(r'c:\ANTIGRAVITY\INGAMA\sheets_config.py', 'r', encoding='utf-8') as f:
    code = f.read()

lines = code.splitlines()
for i, line in enumerate(lines[:100]): # print the first 100 lines
    print(f"{i+1}: {line}")
