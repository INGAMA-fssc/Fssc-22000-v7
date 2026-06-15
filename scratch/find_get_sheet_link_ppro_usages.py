import sys
sys.stdout.reconfigure(encoding='utf-8')
try:
    with open(r'c:\ANTIGRAVITY\INGAMA\PPRo\index.html', 'r', encoding='utf-8') as f:
        html = f.read()
    lines = html.splitlines()
    for i, line in enumerate(lines):
        if 'getSheetLink' in line:
            if 'function getSheetLink' not in line:
                print(f"PPRo/index.html Line {i+1}: {line}")
except FileNotFoundError:
    print("PPRo/index.html not found.")
