import sys
sys.stdout.reconfigure(encoding='utf-8')

keywords = ['reproceso', 'desviac', 'capacita', 'no conform', 'ncs', 'conformidad']

with open(r'c:\ANTIGRAVITY\INGAMA\sheets_config.py', 'r', encoding='utf-8') as f:
    config_code = f.read()

print("=== Keywords found in sheets_config.py ===")
for i, line in enumerate(config_code.splitlines()):
    for kw in keywords:
        if kw in line.lower():
            print(f"Line {i+1}: {line.strip()}")
            break
            
print("\n=== Search in python files for reproceso ===")
import os
for root, dirs, files in os.walk(r'c:\ANTIGRAVITY\INGAMA'):
    if '.git' in root or '.venv' in root:
        continue
    for file in files:
        if file.endswith('.py') or file.endswith('.js') or file.endswith('.json'):
            path = os.path.join(root, file)
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
                if 'reproceso' in content.lower():
                    print(f"Found 'reproceso' in: {path}")
            except Exception:
                pass
