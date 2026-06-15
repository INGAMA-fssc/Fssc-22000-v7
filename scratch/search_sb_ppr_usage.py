import sys
sys.stdout.reconfigure(encoding='utf-8')
with open(r'c:\ANTIGRAVITY\INGAMA\INGAMA_Dashboar Oficial.html', 'r', encoding='utf-8') as f:
    html = f.read()

lines = html.splitlines()
for i, line in enumerate(lines):
    if 'sbPPRSection' in line or 'sbPPRModules' in line or 'sbPPRList' in line:
        if '=' in line or 'innerHTML' in line or '.display =' in line:
            if len(line) < 300:
                print(f"Line {i+1}: {line.strip()}")
