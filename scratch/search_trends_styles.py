import sys
sys.stdout.reconfigure(encoding='utf-8')
with open(r'c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
    html = f.read()

lines = html.splitlines()
found = False
for i, line in enumerate(lines):
    if 'tendencias-layout' in line or 'selector-bar' in line:
        if '{' in line or ':' in line or 'css' in line.lower() or 'style' in line.lower():
            if len(line) < 300:
                print(f"Line {i+1}: {line.strip()}")
